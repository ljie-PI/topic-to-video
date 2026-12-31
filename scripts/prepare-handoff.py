#!/usr/bin/env python3
"""准备一个委派步骤的交接：落地其包，并填好 handoff。

主 agent 把 catalog（Phase 5）、script（Phase 6）、composition（Phase 8）和 cover（Phase 11）
四个步骤委派给 coding agent，由后者读取一份 handoff 文件。handoff 是确定性的，因此由
本脚本生成，而不是让主 agent 手填散文模板。每次调用做三件事：

  0. 校验（在写任何东西之前）：不要求预选 design、template 或 layout——
     它们由 composition agent 在 Phase 8 根据内容决定，design.json / scene-config.json
     由该 agent 在本阶段产出，准备时还不存在。
     校验的就是 handoff 之后会引用的那份文件（不 --refresh 时是工作区副本）。
     非法时就地失败，workspace 完全未被改动。
  1. 落地：把 references/delegation/conventions.md 和
     references/delegation/<step>/ 复制到 <ws>/references/delegation/；
     composition 步骤还复制 modules/ 到 <ws>/modules/。workspace
     中已存在的文件会被保留（该副本可能被编辑过）；--refresh 会覆盖它。
  2. Handoff：读取 references/delegation/<step>/handoff-template.md 中的 markdown
     代码块，给模板自己声明的 {{name}} 占位符填值（一次替换，不扫描写入的值），
     写出 <ws>/<step>-handoff.md。其中所有路径都是绝对路径；命令从 skill 根目录
     运行本 skill 的脚本。缺值或不存在的输入 / 引用文件，都算错误。

用法：
  python3 scripts/prepare-handoff.py <workspace_dir> <catalog|script|composition|cover>
      [--refresh] [--resolved-model <实际原生标识>]

输出：stdout 上的一份 JSON 文档，
  {"success": true, "coding_agent": "...", "coding_model": null | "<实际原生标识>",
   "requested_model": null | "<原始请求>", "handoff_path": "...",
   "materialized": [...],
   "fonts": null,
   "dispatch_prompt": "读取 <handoff> 并按它执行；完成后报告产物路径。"}
materialized 列出本次调用写入了文件的那些包路径。fonts 保留 null 兼容形状；
composition agent 从库内 preset 选定主题（或按用户要求生成 custom design）后才按 handoff 安装字体。
主 agent 原样派发 dispatch_prompt。
退出码：0 = 成功，1 = 运行时错误（含请求了模型但未传 --resolved-model），
2 = 参数非法。

模型请求与解析：inputs.json 里的 model 请求是原始请求，留在输入中。用户请求了
模型时，主 agent 先按 references/delegation/conventions.md 经目标 coding agent 的
CLI 查询、选出真实原生标识，再带 --resolved-model 调用本脚本；没有请求时不要传。
handoff 的 Coding Agent 小节同时展示请求与实际值，JSON 的 coding_model 是实际值，
requested_model 是原始请求；无请求时二者都是 null。
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import cli
import harvest_manifest
import video_contract
from delegation_config import STEPS, resolve_delegation, resolve_models, validate_delegation

TOOL_NAME = 'prepare-handoff'

SKILL_ROOT = Path(__file__).resolve().parent.parent

DELEGATION = Path('references') / 'delegation'

PLACEHOLDER = re.compile(r'\{\{\s*([a-zA-Z0-9_-]+)\s*\}\}')
TEMPLATE_BLOCK = re.compile(r'^```markdown\n(.*?)^```$', re.MULTILINE | re.DOTALL)
# 每个步骤只校验和读取自己声明的字段，不附加整份 Phase 1 输入表。
STEP_INPUTS_FIELDS = video_contract.STEP_INPUTS_FIELDS

log = cli.make_logger(TOOL_NAME)


def parse_args() -> argparse.Namespace:
    parser = cli.JsonArgumentParser(
        TOOL_NAME,
        description='Materialize the delegation package of a step and generate its handoff.',
    )
    parser.add_argument('workspace', help='Project workspace directory ({work_dir}/{topic_name}).')
    parser.add_argument('step', choices=STEPS, help='Delegated step to prepare.')
    parser.add_argument(
        '--refresh',
        action='store_true',
        help='Overwrite package files that already exist in the workspace.',
    )
    parser.add_argument(
        '--resolved-model',
        help='实际派发的原生模型标识：主 agent 按统一约定经目标 CLI 查询得到。'
        '仅当本阶段在 inputs.json 里有 model 请求时才能传；未请求时省略。',
    )
    parser.add_argument('--batch', choices=['global', 'scene', 'assemble'], default='global')
    parser.add_argument('--scene-id')
    parser.add_argument('--original', action='store_true')
    parser.add_argument('--expand-design')
    parser.add_argument('--expand-layout')
    parser.add_argument('--copy-assets', action='store_true')
    return parser.parse_args()


# --- 输入 --------------------------------------------------------------------


def load_inputs(ws: Path, step: str) -> dict[str, Any]:
    path = ws / 'inputs.json'
    if not path.is_file():
        raise FileNotFoundError(f'inputs.json not found in {ws}')
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f'inputs.json is not valid JSON: {exc}') from exc
    if not isinstance(data, dict):
        raise ValueError('inputs.json root is not an object')
    required = STEP_INPUTS_FIELDS[step]
    missing = [name for name in required if name not in data]
    if missing:
        raise ValueError(f'inputs.json is missing fields: {", ".join(missing)}')
    optional = [video_contract.STEP_REQUESTS_FIELD[step]]
    selected = {name: data[name] for name in (*required, *optional) if name in data}
    for name, value in selected.items():
        problem = video_contract.input_field_problem(name, value)
        if problem:
            raise ValueError(f'inputs.json {problem}')
    validate_delegation(data)
    if 'delegation' in data:
        selected['delegation'] = data['delegation']
    return selected


def duration_text(duration: Any) -> str:
    return f'{duration} 分钟' if isinstance(duration, (int, float)) else str(duration)


# --- 落地包 -------------------------------------------------------------------


def copy_missing(source: Path, target: Path, refresh: bool) -> bool:
    """复制一个文件或目录树；已存在的文件除非 refresh 否则保留。

    返回是否写了任何文件。
    """
    if source.is_file():
        pairs = [(source, target)]
    else:
        pairs = [
            (file, target / file.relative_to(source))
            for file in sorted(source.rglob('*'))
            if file.is_file()
        ]
    wrote = False
    for file, destination in pairs:
        if destination.exists() and not refresh:
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        # 用 copyfile 而不是 copy2：源文件的权限位（只读安装）不能把 workspace
        # 里的副本也变成只读，从而让 --refresh 失效。
        shutil.copyfile(file, destination)
        wrote = True
    return wrote


def materialize(ws: Path, step: str, refresh: bool) -> list[str]:
    """把该步骤的包复制进 workspace；返回写入了文件的那些路径。"""
    units: list[tuple[Path, Path]] = [
        (SKILL_ROOT / DELEGATION / 'conventions.md', ws / DELEGATION / 'conventions.md'),
        (SKILL_ROOT / DELEGATION / step, ws / DELEGATION / step),
    ]
    if step == 'composition':
        units.append((SKILL_ROOT / 'modules', ws / 'modules'))
    written = []
    for source, target in units:
        if copy_missing(source, target, refresh):
            written.append(str(target))
            log(f'materialized {target}')
    return written


# --- handoff -------------------------------------------------------------------


@dataclass
class Plan:
    """一个步骤对其 handoff 的贡献。

    values 填该步骤的占位符；inputs 是 handoff 会读取的 workspace 文件（它们必须
    在任何东西被写出之前就存在）；references 是 handoff 指向的包与模块文件（包落地
    之后它们必须存在）；sources 是包复制自的 skill 侧文件——在任何写入之前就校验，
    因此非法的 layout 或 template 名会让 workspace 完全未被改动时就失败。
    """

    values: dict[str, str]
    inputs: list[Path] = field(default_factory=list)
    references: list[Path] = field(default_factory=list)
    sources: list[Path] = field(default_factory=list)


Reference = tuple[str, list[Path]]


def numbered(items: list[str]) -> str:
    return '\n'.join(f'{number}. {item}' for number, item in enumerate(items, 1))


def request_list(data: dict[str, Any], step: str) -> str:
    """该步骤要看的用户要求，逐条写成列表；没有要求写 None。

    多行要求整体缩进成同一个列表项，因此用户文字里的换行不会变成新的 handoff
    顶级小节。
    """
    requests = video_contract.request_items(data, video_contract.STEP_REQUESTS_FIELD[step])
    if not requests:
        return 'None'
    lines: list[str] = []
    for request in requests:
        first, *rest = request.splitlines() or ['']
        lines.append(f'- {first.strip()}')
        lines.extend(f'  {line.strip()}' for line in rest if line.strip())
    return '\n'.join(lines)


def catalog_instruction_list(ws: Path) -> str:
    path = ws / 'catalog-instructions.md'
    return f'- {path}' if path.is_file() else 'None'


def catalog_plan(ws: Path, inputs: dict[str, Any], *, refresh: bool = False) -> Plan:
    delegation = ws / DELEGATION
    base = delegation / 'catalog' / 'base-instructions.md'
    return Plan(
        values={
            'required_references': numbered([f'{base}（基础指令：素材处理、catalog schema、仅论文素材路径、切片段）']),
            'additional_instructions': catalog_instruction_list(ws),
        },
        inputs=[
            ws / 'harvest_page' / 'manifest.json',
            ws / 'research-brief.md',
            ws / 'vision_analyze' / 'topic-context.txt',
            ws / 'inputs.json',
        ],
        references=[delegation / 'conventions.md', base],
        sources=[SKILL_ROOT / DELEGATION / 'conventions.md', SKILL_ROOT / DELEGATION / 'catalog'],
    )


def script_plan(ws: Path, inputs: dict[str, Any], *, refresh: bool = False) -> Plan:
    """旁白与场景规划：只依赖基础输入，不读模板（模板是 Phase 8 的画面选择）。"""
    delegation = ws / DELEGATION
    base = delegation / 'script' / 'base-instructions.md'
    references: list[Reference] = [(f'{base}（基础指令：叙事结构、写法要求、产物 schema）', [base])]
    plan = Plan(
        values={
            'required_references': numbered([text for text, _ in references]),
            'additional_instructions': request_list(inputs, 'script'),
        },
        inputs=[ws / 'inputs.json', ws / 'research-brief.md'],
        references=[delegation / 'conventions.md', *(path for _, paths in references for path in paths)],
        sources=[SKILL_ROOT / DELEGATION / 'conventions.md', SKILL_ROOT / DELEGATION / 'script'],
    )
    if video_contract.catalog_applies(inputs):
        plan.values['material_catalog'] = str(ws / 'material-catalog.json')
        plan.inputs.append(ws / 'material-catalog.json')
    else:
        plan.values['material_catalog'] = '无（fetch_materials = false，没有素材）'
    return plan


# inputs.json 的 orientation -> 画布应当满足的宽高关系在 video_contract：
# “哪个朝向对应哪个画布”只定义一份，字幕规格、handoff 与渲染检查都读它。


def composition_plan(ws: Path, inputs: dict[str, Any], *, refresh: bool) -> Plan:
    delegation = ws / DELEGATION
    modules = ws / 'modules'
    base = delegation / 'composition' / 'base-instructions.md'
    scene_config_doc = delegation / 'composition' / 'scene-config.md'
    modules_doc = modules / 'modules.md'

    sources: list[Path] = [
        SKILL_ROOT / DELEGATION / 'conventions.md',
        SKILL_ROOT / DELEGATION / 'composition',
        SKILL_ROOT / 'modules',
    ]
    references: list[Reference] = [
        (f'{base}（基础指令：输入契约、design、逐场景选择顺序与工作顺序）', [base]),
        (f'{scene_config_doc}（scene-config 数据契约：机器配置的唯一 schema 与可验证示例）', [scene_config_doc]),
        (f'{modules_doc}（模块库入口与组装约定）', [modules_doc]),
    ]
    plan = Plan(
        values={
            'required_references': numbered([text for text, _ in references]),
            'additional_instructions': request_list(inputs, 'composition'),
            'orientation': str(inputs['orientation']),
        },
        inputs=[
            ws / 'inputs.json',
            ws / 'voice_clone' / 'narration.mp3',
            # 确定性字幕生成用的上游：agent 先写 scene-config，再按各 scene 现算。
            ws / 'transcribe' / 'transcript.json',
            ws / 'transcribe' / 'timeline.json',
            ws / 'narration.txt',
            ws / 'narration-offsets.json',
            ws / 'scene-plan.json',
            ws / 'script.txt',
        ],
        references=[
            delegation / 'conventions.md',
            *(path for _, paths in references for path in paths),
        ],
        sources=sources,
    )
    if video_contract.catalog_applies(inputs):
        plan.values['material_catalog'] = str(ws / 'material-catalog.json')
        plan.inputs.append(ws / 'material-catalog.json')
    else:
        plan.values['material_catalog'] = '无（无可用素材）'
    return plan


def read_json(path: Path, default=None):
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else default


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def rows(data, key):
    return data if isinstance(data, list) else (data or {}).get(key, [])


def theme_summary(design):
    t = design.get('tokens', {})
    return [f"主题：{design.get('preset', 'custom')}",
            f"底/墨：{t.get('--c-canvas', '')}/{t.get('--c-ink', '')}",
            f"焦点：{t.get('--c-focus', '')}",
            f"造型：实心无边框；圆角 {t.get('--el-radius', '')}",
            f"字号下限：{design.get('min_font_px', {})}"]


def expand_design(ws, preset):
    if preset not in video_contract.available_designs(SKILL_ROOT):
        raise ValueError(f'unknown design: {preset}')
    data = video_contract.load_design_preset(SKILL_ROOT, preset)
    design = dict(version=1, source='preset', preset=preset,
                  tokens=data['tokens'], min_font_px=data['min_font_px'])
    write_json(ws / 'composition/design.json', design)
    summary = theme_summary(design)
    write_json(ws / 'composition/.bundles/theme-summary.json', summary)
    return summary


def expand_layout(preset):
    if preset not in video_contract.available_layouts(SKILL_ROOT):
        raise ValueError(f'unknown layout: {preset}')
    data = read_json(SKILL_ROOT / 'modules/layouts' / f'{preset}.json')
    return dict(preset=preset, regions=data['regions'], caption=data['caption'])


def copy_assets(ws):
    root = (SKILL_ROOT / 'modules').resolve()
    copied = []
    for relative in read_json(ws / 'composition/asset-manifest.json', {}).get('files', []):
        source = (root / relative).resolve()
        if (not source.is_relative_to(root) or not relative.startswith(
                ('widgets/', 'transitions/', 'effects/shared/', 'designs/', 'textures/'))
                or source.suffix == '.md' or not source.is_file()):
            raise ValueError(f'not an allowed runtime asset: {relative}')
        target = ws / 'composition/modules' / relative
        copy_missing(source, target, True)
        copied.append(str(target))
    return copied


def composition_batch(ws, inputs, batch, scene_id, original):
    """Derive bounded context; no module Markdown is read here."""
    comp = ws / 'composition'
    config = read_json(comp / 'scene-config.json', read_json(ws / 'scene-config.json', {}))
    scenes = config.get('scenes', [])
    cmd = f'python3 {shlex.quote(str(SKILL_ROOT / "scripts/module-catalog.py"))}'
    catalog = f' --modules-dir {shlex.quote(str(ws / "modules"))}'
    if batch == 'assemble':
        return (json.dumps([{'scene_id': s['scene_id'], 'mount': f"compositions/{s['scene_id']}.mjs"}
                            for s in scenes], ensure_ascii=False),
                '阶段 C：只按清单挂载，不读模块或场景创意正文。按 asset-manifest.json 复制资源：\n'
                f'python3 {shlex.quote(str(SKILL_ROOT / "scripts/prepare-handoff.py"))} '
                f'{shlex.quote(str(ws))} composition --batch assemble --copy-assets')
    plans = rows(read_json(ws / 'scene-plan.json', []), 'scenes')
    timeline = read_json(ws / 'transcribe/timeline.json', {})
    if batch == 'global':
        summary = [{'scene_id': p['scene_id'], 'content_plan': p.get('content_plan', '')} for p in plans]
        entries = read_json(ws / 'material-catalog.json', {}).get('entries', [])
        return (json.dumps(dict(content_plan=summary, orientation=inputs['orientation'],
                    total_s=config.get('total_s', max((p.get('end_s', 0) for p in timeline.get('paragraphs', [])), default=0)),
                    required_material_refs=read_json(ws / 'material-catalog.json', {}).get('required_material_refs', []),
                    materials=[dict(slug=e.get('slug'), summary=e.get('summary', ''),
                                    refs=[dict(ref=f"{e.get('slug', '')}/{m.get('id', '')}",
                                               summary=m.get('semantic_description', m.get('summary', m.get('description', ''))))
                                          for kind in ('images', 'videos') for m in e.get(kind, [])])
                               for e in entries]), ensure_ascii=False),
                '阶段 A：只定主题、布局、常驻组件、注册 pack 和交接，不选单场 effects、不读模块正文。\n'
                f'{cmd} shortlist{catalog} --kind designs\n{cmd} search{catalog} --layer layouts --query <kw>\n'
                '写 design.json、scene-config.json、字幕与 storyboard.md 全局总览。按注册 ID '
                '用 --expand-design / --expand-layout 确定性展开主题与区域，无需阅读主题正文。')
    if not scene_id or not re.fullmatch(r'[A-Za-z0-9_-]+', scene_id):
        raise ValueError('scene batch requires one safe --scene-id')
    index = next((i for i, s in enumerate(scenes) if s['scene_id'] == scene_id), None)
    if index is None:
        raise ValueError(f'unknown scene: {scene_id}')
    scene = scenes[index]
    begin, end = scene['begin_s'], scene['end_s']
    selected = [p for p in plans if p['scene_id'] in scene['source_scene_ids']]
    def within(items):
        return [r for r in items if begin <= r.get('begin_s', r.get('time_s', -1)) < end]
    paragraphs = within(timeline.get('paragraphs', []))
    indices = {p.get('index') for p in paragraphs}
    script = (ws / 'script.txt').read_text(encoding='utf-8').strip().split('\n\n')
    board = (comp / 'storyboard.md').read_text(encoding='utf-8') if (comp / 'storyboard.md').exists() else ''
    sections = {m[1].strip(): m[2] for m in re.finditer(r'^#{2,3} ([^\n]+)\n(.*?)(?=^#{2,3} |\Z)', board, re.M | re.S)}
    def state(s, key):
        match = re.search(rf'^{key}[:：]\s*(.+)$', sections.get(s['scene_id'], ''), re.M)
        return match[1][:300] if match else ''
    assignment = state(scene, 'material_refs')
    refs = ([r.strip() for r in assignment.split(',') if r.strip()] if assignment else
            [r for p in selected for r in p.get('material_candidates', [])])
    refs = [r if isinstance(r, str) else r.get('material_ref', r.get('ref', '')) for r in refs]
    metadata = []
    for entry in read_json(ws / 'material-catalog.json', {}).get('entries', []):
        for kind in ('images', 'videos', 'selected_clips'):
            for item in entry.get(kind, []):
                ref = item.get('ref', f"{entry.get('slug', '')}/{item.get('id', '')}")
                if ref in refs:
                    metadata.append(dict(ref=ref, metadata={k: v for k, v in item.items() if k != 'selected_clips'}))
                for requested in refs:
                    if not requested.startswith(ref + ':'):
                        continue
                    for clip in item.get('selected_clips', []):
                        bounds = requested[len(ref) + 1:].split('-')
                        if len(bounds) == 2 and [float(v) for v in bounds] == [clip.get('start'), clip.get('end')]:
                            metadata.append(dict(ref=requested, metadata={
                                **{k: v for k, v in item.items() if k not in ('selected_clips', 'local_path')},
                                **clip}))
    bundle = dict(scene_id=scene_id, source_scene_ids=scene['source_scene_ids'], begin_s=begin, end_s=end,
                  content_plan=[p.get('content_plan', '') for p in selected],
                  script='\n\n'.join(p for i, p in enumerate(script, 1) if i in indices),
                  cues=within(timeline.get('cues', [])),
                  subtitles=within(rows(read_json(comp / 'assets/subtitle-units.json', {}), 'units')),
                  materials=metadata, material_refs=refs, layout=scene['layout'],
                  theme=theme_summary(read_json(comp / 'design.json', {})),
                  previous_end_state=state(scenes[index-1], '终态') if index else '',
                  next_handoff=state(scenes[index+1], '首态') if index+1 < len(scenes) else '',
                  previous_effect_ids=[state(s, 'effect_id') for s in scenes[max(0,index-2):index] if state(s, 'effect_id')],
                  requirements=request_list(inputs, 'composition'))
    path = comp / '.bundles' / f'{scene_id}.json'
    constraints = path.with_name(f'{scene_id}-constraints.json')
    write_json(path, bundle)
    requirements = []
    if bundle['cues']:
        requirements.append('word_timings')
    # Only verified image metadata establishes screenshot capability.
    screenshots = any(m['metadata'].get('type') in ('screenshot', 'dom-block-screenshot') for m in metadata)
    if screenshots:
        requirements.append('real_screenshot')
    write_json(constraints, dict(duration_s=end-begin, canvas=config.get('canvas'),
                                orientation=inputs['orientation'],
                                regions=scene['layout']['regions'], energy=inputs.get('energy', 'moderate'),
                                available_requires=requirements, has_real_media=bool(metadata),
                                exclude_ids=bundle['previous_effect_ids']))
    extra = (f'\n原创按需加载：{ws}/modules/effects/shared/fallback-card.md\n'
             f'{ws}/modules/effects/shared/principles.md') if original else ''
    return (f'仅阅读本场任务包：{path}；禁止打开上游整份文件。{extra}',
            f'阶段 B：单场独立会话。{cmd} shortlist{catalog} --context {shlex.quote(str(constraints))}\n'
            f'确认 ID 后仅本场可用 {cmd} resolve{catalog} --ids <id>。'
            '先追加 4–5 行极短结构化详案（首态、关键变化、终态、2 个动作对照全片秒），再写本场代码。')


def cover_plan(ws: Path, inputs: dict[str, Any], *, refresh: bool = False) -> Plan:
    delegation = ws / DELEGATION
    base = delegation / 'cover' / 'base-instructions.md'
    presenter_wave = SKILL_ROOT / 'modules' / 'widgets' / 'presenter' / 'images' / 'presenter-wave.png'
    references: list[Reference] = [
        (
            f'{base}（基础指令：主题一致与点击率优先、钩子与重要数字、关键帧截取、'
            '招手主持人固定槽位、三比例独立 HTML 与缩略图验收）',
            [base],
        ),
    ]
    plan = Plan(
        values={
            'required_references': numbered([text for text, _ in references]),
            'additional_instructions': request_list(inputs, 'cover'),
            'orientation': str(inputs['orientation']),
            'default_sizes': '、'.join(video_contract.COVER_DEFAULT_SIZES),
        },
        inputs=[
            ws / 'inputs.json',
            ws / 'research-brief.md',
            ws / 'script.txt',
            ws / 'scene-plan.json',
            ws / 'transcribe' / 'timeline.json',
            ws / 'composition' / 'design.json',
            ws / 'composition' / 'scene-config.json',
            ws / 'composition' / 'assets' / 'subtitle-units.json',
            ws / 'composition' / 'renders' / 'final.mp4',
        ],
        references=[
            delegation / 'conventions.md',
            *(path for _, paths in references for path in paths),
        ],
        sources=[
            SKILL_ROOT / DELEGATION / 'conventions.md',
            SKILL_ROOT / DELEGATION / 'cover',
            presenter_wave,
        ],
    )
    if video_contract.catalog_applies(inputs):
        plan.values['material_catalog'] = str(ws / 'material-catalog.json')
        plan.inputs.append(ws / 'material-catalog.json')
    else:
        plan.values['material_catalog'] = '无（无可用素材）'
    return plan


STEP_PLANS = {
    'catalog': catalog_plan,
    'script': script_plan,
    'composition': composition_plan,
    'cover': cover_plan,
}

def read_template(step: str) -> str:
    path = SKILL_ROOT / DELEGATION / step / 'handoff-template.md'
    match = TEMPLATE_BLOCK.search(path.read_text(encoding='utf-8'))
    if not match:
        raise ValueError(f'{path} has no ```markdown code block')
    return match.group(1)


def fill(template: str, values: dict[str, str]) -> str:
    """先校验模板自己要的占位符，再一次性替换。

    只扫描模板本身：替换进去的值（例如用户原话里的 `{{name}}`）不再被当成占位
    符，因此字面量花括号能原样进入 handoff。缺值直接报错，不留下未替换的占位符。
    """
    missing = sorted(set(PLACEHOLDER.findall(template)) - set(values))
    if missing:
        raise ValueError(f'handoff template needs values the step does not provide: {", ".join(missing)}')
    return PLACEHOLDER.sub(lambda match: values[match.group(1)], template)


def render_handoff(
    ws: Path, step: str, inputs: dict[str, Any], plan: Plan, *, resolved_model: str | None
) -> str:
    # _q 开头的值是供命令中使用的、经 shell 引用的完整路径：带空格的 topic 名或
    # skill 根目录（例如 "AI Agents 2026"）不能把该行拆开。散文里仍用普通的
    # {{ws}} / {{skill_root}}。
    coding_agent, requested_model = resolve_delegation(inputs, step)
    coding_model, requested_model = resolve_models(requested_model, resolved_model)
    values = {
        'topic_name': ws.name,
        'ws': str(ws),
        'ws_q': shlex.quote(str(ws)),
        'skill_root': str(SKILL_ROOT),
        'skill_root_q': shlex.quote(str(SKILL_ROOT)),
        'venv_activate_q': shlex.quote(str(SKILL_ROOT / '.venv' / 'bin' / 'activate')),
        'composition_dir_q': shlex.quote(str(ws / 'composition')),
        'scene_config_q': shlex.quote(str(ws / 'composition' / 'scene-config.json')),
        'narration_audio_q': shlex.quote(str(ws / 'voice_clone' / 'narration.mp3')),
        'design_json_q': shlex.quote(str(ws / 'composition' / 'design.json')),
        'transcript_q': shlex.quote(str(ws / 'transcribe' / 'transcript.json')),
        'subtitle_units_q': shlex.quote(str(ws / 'composition' / 'assets' / 'subtitle-units.json')),
        'template_cues_q': shlex.quote(str(ws / 'composition' / 'assets' / 'template-cues.json')),
        'template_timeline_q': shlex.quote(
            str(ws / 'composition' / 'assets' / 'template-timeline.json')
        ),
        'timeline_q': shlex.quote(str(ws / 'transcribe' / 'timeline.json')),
        'check_report_q': shlex.quote(str(ws / 'composition' / 'check-composition.json')),
        'cover_dir_q': shlex.quote(str(ws / 'cover')),
        'cover_report_q': shlex.quote(str(ws / 'cover' / 'cover-report.json')),
        'cover_summary_q': shlex.quote(str(ws / 'cover' / 'cover-summary.md')),
        'script_txt_q': shlex.quote(str(ws / 'script.txt')),
        'narration_q': shlex.quote(str(ws / 'narration.txt')),
        'offsets_q': shlex.quote(str(ws / 'narration-offsets.json')),
        'lexicon_q': shlex.quote(str(ws / 'tts-lexicon.json')),
        'output_dir_q': shlex.quote(str(ws)),
        'coding_agent': coding_agent,
        'coding_model_instruction': (
            f'请求模型：{requested_model}；实际模型：{coding_model}'
            '（必须按实际模型派发，不得仅作为 prompt 要求）'
            if coding_model
            else ''
        ),
        **({'duration': duration_text(inputs['duration'])} if 'duration' in inputs else {}),
        **({'language': str(inputs['language'])} if 'language' in inputs else {}),
        'input_mode': str(inputs['input_mode']),
        **plan.values,
    }
    values.setdefault('batch_inputs', '')
    values.setdefault('batch_outputs', '')
    return fill(read_template(step), values)


def require_files(paths: list[Path], what: str) -> None:
    missing = [str(path) for path in paths if not path.exists()]
    if missing:
        raise FileNotFoundError(f'{what} do not exist: {", ".join(missing)}')


def main() -> int:
    args = parse_args()
    ws = Path(args.workspace).resolve()
    if not ws.is_dir():
        raise NotADirectoryError(f'workspace is not a directory: {ws}')
    inputs = load_inputs(ws, args.step)
    plan = STEP_PLANS[args.step](ws, inputs, refresh=args.refresh)
    text = render_handoff(ws, args.step, inputs, plan, resolved_model=args.resolved_model)
    derived = None
    if args.step == 'composition':
        if args.batch != 'scene' and (args.scene_id or args.original):
            raise ValueError('--scene-id and --original require --batch scene')
        require_files(plan.inputs, 'composition inputs')
        derived = composition_batch(ws, inputs, args.batch, args.scene_id, args.original)
        plan.values['batch_inputs'], plan.values['batch_outputs'] = derived
        if args.batch == 'assemble':
            plan.values['required_references'] = 'None（总装只按挂载清单操作）'
        text = render_handoff(ws, args.step, inputs, plan, resolved_model=args.resolved_model)
    require_files(plan.inputs, f'inputs of the {args.step} step')
    if args.step == 'catalog':
        harvest_manifest.load(ws / 'harvest_page')
    catalog_path = ws / 'material-catalog.json'
    if catalog_path in plan.inputs:
        catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
        problem = harvest_manifest.paths_problem(catalog, base=ws / 'harvest_page')
        if problem:
            raise ValueError(f'material-catalog.json: {problem}; regenerate Phase 5')
    # 在任何东西被写出之前校验 skill 侧的源文件：非法的显式 design 约束必须
    # 在 workspace 完全未被改动时就失败，就像缺少输入那样 —— 而不是等 modules/
    # 已被复制进去之后才失败。
    require_files(plan.sources, f'skill files the {args.step} handoff is built from')
    materialized = materialize(ws, args.step, args.refresh)
    # 兼容 CLI JSON 形状；composition agent 选定 design 后才安装字体。
    fonts = None
    require_files(plan.references, f'files the {args.step} handoff points at')
    expansion = {}
    if args.step == 'composition':
        if args.expand_design:
            expansion['theme_summary'] = expand_design(ws, args.expand_design)
        if args.expand_layout:
            expanded = expand_layout(args.expand_layout)
            write_json(ws / 'composition' / '.bundles' / 'layout.json', expanded)
            expansion['layout'] = expanded
        if args.copy_assets:
            expansion['copied_assets'] = copy_assets(ws)
    handoff = ws / f'{args.step}-handoff.md'
    handoff.write_text(text, encoding='utf-8')
    log(f'wrote {handoff}')
    coding_agent, requested_model = resolve_delegation(inputs, args.step)
    coding_model, requested_model = resolve_models(requested_model, args.resolved_model)
    cli.print_json({
        'success': True,
        'coding_agent': coding_agent,
        'coding_model': coding_model,
        'requested_model': requested_model,
        'handoff_path': str(handoff),
        'materialized': materialized,
        'fonts': fonts,
        **expansion,
        'dispatch_prompt': f'读取 {handoff} 并按它执行；完成后报告产物路径。',
    })
    return 0


if __name__ == '__main__':
    raise SystemExit(cli.run(main, TOOL_NAME))
