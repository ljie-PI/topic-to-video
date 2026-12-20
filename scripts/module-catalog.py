#!/usr/bin/env python3
"""模块库结构化检索与固化转场离线预览条生成工具。

提供两个子命令：
  1. search：实时扫描 modules/ 七层文档与代码文件，按层、关键字与是否有固化代码
     输出精简 JSON 清单，减少 composition agent 整篇通读目录文档的上下文开销。
  2. preview-transition：复用系统无头 Chrome（scripts/chrome_cdp.py）加载任意固化
     转场模块，等距 seek 截帧并用 Pillow 拼成离线预览条 PNG，便于直观验收转场效果。

用法：
  python3 scripts/module-catalog.py search [--layer motions] [--query 对比] [--has-code]
  python3 scripts/module-catalog.py preview-transition moving-bands --output /tmp/mb.png [--steps 6] [--region 120,140,1120,680]

输出约定：
  stdout : 单个 JSON 对象
  stderr : 带 `[module-catalog]` 前缀的人类可读进度
  退出码 : 0 = 成功，1 = 运行时错误，2 = 参数非法
"""
from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import threading
from typing import Any

from PIL import Image, ImageDraw

import chrome_cdp
import cli

TOOL_NAME = 'module-catalog'
REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODULES_DIR = REPO_ROOT / 'modules'
LAYERS = ('designs', 'layouts', 'widgets', 'components', 'motions', 'transitions', 'templates')

log = cli.make_logger(TOOL_NAME)

# 精简的确定性 GSAP 兼容 shim（与 tests/test_transitions_browser.py 保持一致），
# 离线预览所有 modules/transitions/* 而无需外部 CDN 或 node_modules。
GSAP_PREVIEW_SHIM = r"""
(() => {
  const isEl = (t) => t instanceof Element;
  const asArr = (t) => (Array.isArray(t) ? t : [t]);
  const cssProp = (k) => k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase());
  const num = (v, fb = 0) => { const n = parseFloat(v); return Number.isFinite(n) ? n : fb; };
  const TF_KEYS = new Set(['x', 'y', 'scale', 'scaleX', 'scaleY']);
  const readTf = (el) => el.dataset.__tf ? JSON.parse(el.dataset.__tf) : { x: 0, y: 0, scale: 1 };
  const writeTf = (el, st) => {
    el.dataset.__tf = JSON.stringify(st);
    const parts = [];
    if (st.x || st.y) parts.push(`translate(${st.x}px, ${st.y}px)`);
    if (st.scale !== 1) parts.push(`scale(${st.scale})`);
    el.style.transform = parts.length ? parts.join(' ') : 'none';
  };
  const put = (el, k, v) => {
    if (!isEl(el)) return;
    if (TF_KEYS.has(k)) {
      const st = readTf(el);
      if (k === 'x') st.x = num(v, 0);
      else if (k === 'y') st.y = num(v, 0);
      else st.scale = num(v, 1);
      writeTf(el, st);
      return;
    }
    if (k === 'width' || k === 'height' || k === 'left' || k === 'top') {
      el.style[k] = typeof v === 'number' ? `${v}px` : String(v);
      return;
    }
    el.style.setProperty(cssProp(k), String(v));
  };
  const get = (el, k) => {
    if (!isEl(el)) return 0;
    if (TF_KEYS.has(k)) { const st = readTf(el); return k === 'x' ? st.x : k === 'y' ? st.y : st.scale; }
    const inline = el.style.getPropertyValue(cssProp(k));
    if (inline !== '') return num(inline, inline);
    const comp = getComputedStyle(el).getPropertyValue(cssProp(k));
    return num(comp, comp);
  };
  const mix = (a, b, p) => {
    if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * p;
    if (typeof a === 'string' && typeof b === 'string') {
      const m1 = a.match(/^(-?\d+(?:\.\d+)?)([a-z%]*)$/);
      const m2 = b.match(/^(-?\d+(?:\.\d+)?)([a-z%]*)$/);
      if (m1 && m2 && m1[2] === m2[2]) return `${parseFloat(m1[1]) + (parseFloat(m2[1]) - parseFloat(m1[1])) * p}${m1[2]}`;
    }
    return p < 1 ? a : b;
  };
  class Timeline {
    constructor() { this.ops = []; this.origins = new Map(); this._t = 0; }
    remember(target) {
      for (const el of asArr(target)) {
        if (isEl(el) && !this.origins.has(el)) this.origins.set(el, el.getAttribute('style') || '');
      }
    }
    set(target, values, at = 0) { this.remember(target); this.ops.push({ kind: 'set', target, values, at: num(at, 0) }); return this; }
    fromTo(target, from, to, at = 0) { this.remember(target); this.ops.push({ kind: 'fromTo', target, from, to, at: num(at, 0) }); return this; }
    to(target, to, at = 0) { this.remember(target); this.ops.push({ kind: 'to', target, to, at: num(at, 0) }); return this; }
    time() { return this._t; }
    pause() { return this; }
    clear() { this.ops = []; this.origins.clear(); return this; }
    kill() { return this; }
    seek(t) {
      this._t = num(t, 0);
      for (const [el, style] of this.origins) {
        if (style) el.setAttribute('style', style); else el.removeAttribute('style');
        delete el.dataset.__tf;
      }
      const ordered = this.ops.map((op, i) => ({ op, i })).sort((a, b) => a.op.at - b.op.at || a.i - b.i);
      for (const { op } of ordered) {
        if (this._t < op.at) continue;
        for (const item of asArr(op.target)) {
          if (op.kind === 'set') {
            for (const [k, v] of Object.entries(op.values)) {
              if (isEl(item)) put(item, k, v); else item[k] = v;
            }
            continue;
          }
          const dur = num(op.to.duration, 0);
          const p = dur > 0 ? Math.max(0, Math.min(1, (this._t - op.at) / dur)) : 1;
          for (const [k, v] of Object.entries(op.to)) {
            if (k === 'duration' || k === 'ease' || k === 'onUpdate' || k === 'stagger' || k === 'immediateRender') continue;
            const startVal = op.kind === 'fromTo' ? op.from[k] : (isEl(item) ? get(item, k) : item[k]);
            if (isEl(item)) put(item, k, mix(startVal, v, p)); else item[k] = mix(startVal, v, p);
          }
          if (!isEl(item) && typeof op.to.onUpdate === 'function') op.to.onUpdate();
        }
      }
      return this;
    }
  }
  window.gsap = { timeline: () => new Timeline() };
})();
"""


def parse_region_arg(raw: str) -> dict[str, int]:
    parts = [p.strip() for p in raw.split(',')]
    if len(parts) != 4:
        raise ValueError(f'--region expects x,y,w,h (got {raw!r})')
    try:
        x, y, w, h = (int(p) for p in parts)
    except ValueError as exc:
        raise ValueError(f'--region values must be integers (got {raw!r})') from exc
    if x < 0 or y < 0 or w <= 0 or h <= 0:
        raise ValueError(f'--region must satisfy x>=0, y>=0, w>0, h>0 (got {raw!r})')
    return {'x': x, 'y': y, 'width': w, 'height': h}


def parse_args() -> argparse.Namespace:
    parser = cli.JsonArgumentParser(
        TOOL_NAME,
        description='Search topic-to-video modules or render offline transition preview strips.',
    )
    sub = parser.add_subparsers(
        dest='command',
        required=True,
        parser_class=partial(cli.JsonArgumentParser, TOOL_NAME),
    )

    search_p = sub.add_parser('search', help='Search modules/ across layers by keyword or code availability.')
    search_p.add_argument('--modules-dir', default=str(DEFAULT_MODULES_DIR), help='Path to modules/ directory.')
    search_p.add_argument('--layer', choices=LAYERS, default=None, help='Filter to a single module layer.')
    search_p.add_argument('--query', default=None, help='Space-separated keywords (all must match).')
    search_p.add_argument('--has-code', action='store_true', help='Only return modules with executable .mjs code.')

    prev_p = sub.add_parser('preview-transition', help='Render a multi-frame PNG preview strip for a transition.')
    prev_p.add_argument('name', help='Transition directory name under modules/transitions/ (e.g. moving-bands).')
    prev_p.add_argument('--output', required=True, help='Output PNG path for the preview strip.')
    prev_p.add_argument('--modules-dir', default=str(DEFAULT_MODULES_DIR), help='Path to modules/ directory.')
    prev_p.add_argument('--region', default=None, help='Optional scoped region as x,y,w,h.')
    prev_p.add_argument('--steps', type=int, default=6, help='Number of sampled frames across the transition (default 6).')
    prev_p.add_argument('--cell-width', type=int, default=480, help='Cell width in pixels (default 480).')
    prev_p.add_argument('--chrome-path', default=None, help='Optional explicit Chrome binary path.')

    args = parser.parse_args()
    if args.command == 'preview-transition':
        if not 2 <= args.steps <= 12:
            parser.error('--steps must be between 2 and 12')
        if not 160 <= args.cell_width <= 960:
            parser.error('--cell-width must be between 160 and 960')
        if args.region is not None:
            try:
                args.parsed_region = parse_region_arg(args.region)
            except ValueError as exc:
                parser.error(str(exc))
        else:
            args.parsed_region = None
    return args


def _clean_md_inline(text: str) -> str:
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'[`*_>#]', '', text)
    return re.sub(r'\s+', ' ', text).strip()


def _parse_markdown_meta(path: Path) -> tuple[str, str, str]:
    raw = path.read_text(encoding='utf-8')
    title = path.stem
    summary = ''
    lines = raw.splitlines()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('# '):
            title = _clean_md_inline(stripped[2:])
            break
    para_lines: list[str] = []
    in_code = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if not stripped:
            if para_lines:
                break
            continue
        if stripped.startswith('#') or stripped.startswith('|') or stripped.startswith('---'):
            if para_lines:
                break
            continue
        para_lines.append(stripped)
    if para_lines:
        summary = _clean_md_inline(' '.join(para_lines))
        if len(summary) > 140:
            summary = summary[:137] + '...'
    return title, summary, raw


def _rel(path: Path, base: Path) -> str:
    return path.relative_to(base).as_posix()


def collect_catalog(modules_dir: Path) -> list[dict[str, Any]]:
    if not modules_dir.is_dir():
        raise FileNotFoundError(f'modules directory not found: {modules_dir}')
    items: list[dict[str, Any]] = []

    def add_item(
        *,
        layer: str,
        item_id: str,
        doc_path: Path | None,
        code_files: list[Path],
        extra_files: list[Path] | None = None,
        fallback_summary: str = '',
    ) -> None:
        if doc_path and doc_path.is_file():
            title, summary, raw = _parse_markdown_meta(doc_path)
            doc_rel: str | None = _rel(doc_path, modules_dir)
        else:
            title, summary, raw = item_id, fallback_summary, ''
            doc_rel = None
        all_files = sorted(
            {_rel(p, modules_dir) for p in [*code_files, *(extra_files or [])] if p.is_file()}
        )
        items.append(
            {
                'id': item_id,
                'layer': layer,
                'title': title,
                'summary': summary or fallback_summary,
                'doc': doc_rel,
                'has_code': any(f.endswith('.mjs') for f in all_files),
                'files': all_files,
                '_search_blob': f'{layer} {item_id} {title} {summary} {raw}'.lower(),
            }
        )

    # 1. designs
    designs_dir = modules_dir / 'designs'
    if designs_dir.is_dir():
        for entry in sorted(designs_dir.iterdir()):
            if entry.is_dir():
                doc = entry / f'{entry.name}.md'
                if doc.is_file():
                    add_item(layer='designs', item_id=entry.name, doc_path=doc, code_files=[])

    # 2. layouts
    layouts_dir = modules_dir / 'layouts'
    if layouts_dir.is_dir():
        for jpath in sorted(layouts_dir.glob('*.json')):
            md_path = layouts_dir / f'{jpath.stem}.md'
            canvas_note = ''
            try:
                cfg = json.loads(jpath.read_text(encoding='utf-8'))
                canvas = cfg.get('canvas') or {}
                if canvas.get('width') and canvas.get('height'):
                    canvas_note = f'画布 {canvas["width"]}×{canvas["height"]} 布局预设'
            except (UnicodeDecodeError, json.JSONDecodeError):
                pass
            add_item(
                layer='layouts',
                item_id=jpath.stem,
                doc_path=md_path if md_path.is_file() else None,
                code_files=[],
                extra_files=[jpath],
                fallback_summary=canvas_note,
            )

    # 3. widgets
    widgets_dir = modules_dir / 'widgets'
    if widgets_dir.is_dir():
        for entry in sorted(widgets_dir.iterdir()):
            if entry.is_dir():
                doc = entry / f'{entry.name}.md'
                code = sorted([*entry.glob('*.mjs'), *entry.glob('*.html')])
                if doc.is_file() or code:
                    add_item(layer='widgets', item_id=entry.name, doc_path=doc, code_files=code)

    # 4. components (info / media / scene-blueprints)
    comp_dir = modules_dir / 'components'
    if comp_dir.is_dir():
        for sub_name in ('info', 'media', 'scene-blueprints'):
            sub_dir = comp_dir / sub_name
            if not sub_dir.is_dir():
                continue
            for md_path in sorted(sub_dir.rglob('*.md')):
                if 'reference' in md_path.relative_to(sub_dir).parts:
                    continue
                ref_dir = md_path.parent / 'reference'
                code = sorted([*ref_dir.glob('*.mjs'), *ref_dir.glob('*.html')]) if ref_dir.is_dir() else []
                rel_id = md_path.relative_to(comp_dir).with_suffix('').as_posix()
                # info/chart/chart -> info/chart
                parts = rel_id.split('/')
                if len(parts) >= 2 and parts[-1] == parts[-2]:
                    rel_id = '/'.join(parts[:-1])
                add_item(layer='components', item_id=rel_id, doc_path=md_path, code_files=code)

    # 5. motions
    motions_dir = modules_dir / 'motions'
    if motions_dir.is_dir():
        for md_path in sorted(motions_dir.glob('*.md')):
            if md_path.name == 'motions.md':
                continue
            add_item(layer='motions', item_id=md_path.stem, doc_path=md_path, code_files=[])

    # 6. transitions
    tr_dir = modules_dir / 'transitions'
    if tr_dir.is_dir():
        for entry in sorted(tr_dir.iterdir()):
            if entry.is_dir() and entry.name != 'shared':
                doc = entry / f'{entry.name}.md'
                code = sorted([*entry.glob('*.mjs'), *entry.glob('*.html')])
                if doc.is_file() or code:
                    add_item(layer='transitions', item_id=entry.name, doc_path=doc, code_files=code)

    # 7. templates
    tpl_dir = modules_dir / 'templates'
    if tpl_dir.is_dir():
        for entry in sorted(tpl_dir.iterdir()):
            if entry.is_dir():
                doc = entry / f'{entry.name}.md'
                code = sorted([*entry.glob('*.mjs'), *entry.glob('*.html'), *entry.glob('*.json')])
                if doc.is_file() or code:
                    add_item(layer='templates', item_id=entry.name, doc_path=doc, code_files=code)

    return items


def run_search(args: argparse.Namespace) -> dict[str, Any]:
    modules_dir = Path(args.modules_dir).expanduser().resolve()
    items = collect_catalog(modules_dir)
    if args.layer:
        items = [it for it in items if it['layer'] == args.layer]
    if args.has_code:
        items = [it for it in items if it['has_code']]
    if args.query:
        tokens = [tok.lower() for tok in args.query.split() if tok.strip()]
        items = [it for it in items if all(tok in it['_search_blob'] for tok in tokens)]

    public_items = [
        {k: v for k, v in it.items() if k != '_search_blob'}
        for it in items
    ]
    return {
        'success': True,
        'modules_dir': str(modules_dir),
        'count': len(public_items),
        'items': public_items,
    }


def _preview_payload(name: str, region: dict[str, int] | None) -> tuple[dict[str, Any], Any, float, float]:
    """返回 (params, data, t_start, t_end) 用于预览渲染。"""
    base: dict[str, Any] = {'width': 1920, 'height': 1080}
    if region is not None:
        base['region'] = region
    if name == 'tile-wipe':
        return ({**base, 'cols': 6, 'rows': 4}, [{'at': 1.0, 'label': '01', 'title': '核心机制', 'emphasis': '01', 'meta': '预览'}], 0.2, 2.0)
    if name == 'page-slide-over':
        return ({**base, 'at': 0.2, 'duration': 0.4}, {'incoming': {'html': '<div style="width:100%;height:100%;display:grid;place-items:center;background:#e2e8f0;color:#0f172a;font:700 56px sans-serif;">新页面</div>'}}, 0.0, 0.7)
    if name == 'crossfade':
        return ({**base, 'at': 0.2, 'duration': 0.5}, {'oldTitle': '旧画面', 'newTitle': '新画面'}, 0.0, 0.85)
    if name == 'title-morph':
        return ({**base, 'at': 0.2, 'duration': 0.6}, {'kicker': '02 / 章节', 'title': '标题入栏预览', 'subtitle': '副标题', 'bodyHtml': '<p>正文区内容</p>'}, 0.0, 0.95)
    if name == 'grid-layer-reveal':
        return ({**base, 'at': 0.3}, {'oldTitle': '概览结论', 'nextLabel': '工程层', 'nextTitle': '细节机制展开', 'carry': '主路径线索'}, 0.0, 1.3)
    if name == 'content-dissolve':
        return ({**base, 'at': 0.2, 'fadeOut': 0.3, 'fadeIn': 0.35}, {'oldTitle': '旧内容区', 'newTitle': '新内容区', 'preserve': '常驻章标'}, 0.0, 0.95)
    if name == 'chapter-card':
        return ({**base, 'at': 0.2, 'duration': 1.0}, {'fromChapter': '01', 'toChapter': '02', 'toTitle': '下一章实测', 'fromMedia': {'label': 'Case A'}, 'toMedia': {'label': 'Case B'}}, 0.0, 1.35)
    if name == 'demo-review-dock':
        return ({**base, 'at': 0.2, 'duration': 0.65}, {'demo': {'label': '实机窗口'}, 'score': {'label': '综合评分', 'value': '9.2 / 10', 'notes': ['布局稳定']}, 'ranking': [{'name': 'A', 'score': 92}, {'name': 'B', 'score': 86}]}, 0.0, 1.0)
    if name == 'recap-gallery':
        return ({**base, 'at': 0.2, 'duration': 1.0}, {'items': [{'label': '一', 'caption': '排版'}, {'label': '二', 'caption': '交互'}, {'label': '三', 'caption': '速度'}, {'label': '四', 'caption': '边界'}], 'summary': '阶段汇总'}, 0.0, 1.35)
    if name == 'moving-bands':
        return ({**base, 'at': 0.2, 'duration': 0.55, 'bands': 4, 'order': [0.4, 0, 0.3, 1]}, {'oldTitle': '旧对比榜单', 'oldBody': '四条水平带错峰滑出', 'newTitle': '新拆解视图', 'newBody': '底层新画面静稳揭露'}, 0.0, 0.9)
    if name == 'seam-open':
        return ({**base, 'at': 0.2, 'duration': 0.50, 'pivot': 0.5, 'axis': 'x'}, {'oldTitle': '系统总览', 'oldBody': '沿中缝先微张再向两侧推开', 'newTitle': '核心机制特写', 'newBody': '居中焦点无缝落稳'}, 0.0, 0.85)
    return ({**base, 'at': 0.2, 'duration': 0.6}, {'oldTitle': '旧画面', 'newTitle': '新画面'}, 0.0, 0.95)


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def _build_preview_sheet(frames: list[tuple[float, bytes]], cell_width: int) -> Image.Image:
    decoded = [(t, Image.open(BytesIO(png)).convert('RGB')) for t, png in frames]
    src_w, src_h = decoded[0][1].size
    cell_h = max(2, round(cell_width * src_h / src_w))
    bar_h = 28
    cols = min(3, len(decoded))
    rows = math.ceil(len(decoded) / cols)
    gap = 6

    sheet_w = cols * cell_width + (cols + 1) * gap
    sheet_h = rows * (cell_h + bar_h) + (rows + 1) * gap
    sheet = Image.new('RGB', (sheet_w, sheet_h), (24, 28, 36))
    draw = ImageDraw.Draw(sheet)

    for idx, (t, img) in enumerate(decoded):
        r, c = divmod(idx, cols)
        x0 = gap + c * (cell_width + gap)
        y0 = gap + r * (cell_h + bar_h + gap)
        resized = img.resize((cell_width, cell_h), Image.Resampling.LANCZOS)
        sheet.paste(resized, (x0, y0 + bar_h))
        draw.rectangle([x0, y0, x0 + cell_width, y0 + bar_h], fill=(15, 23, 42))
        draw.text((x0 + 10, y0 + 7), f'#{idx + 1}  t = {t:.2f}s', fill=(241, 245, 249))
    return sheet


def run_preview_transition(args: argparse.Namespace) -> dict[str, Any]:
    modules_dir = Path(args.modules_dir).expanduser().resolve()
    tr_root = modules_dir / 'transitions'
    tr_dir = tr_root / args.name
    if args.name == 'shared' or not tr_dir.is_dir():
        available = sorted(
            p.name for p in tr_root.iterdir()
            if p.is_dir() and p.name != 'shared'
        ) if tr_root.is_dir() else []
        raise FileNotFoundError(
            f'transition {args.name!r} not found under {tr_root}; available: {", ".join(available)}'
        )
    if not (tr_dir / f'{args.name}.html').is_file() or not (tr_dir / f'{args.name}.mjs').is_file():
        raise FileNotFoundError(f'transition {args.name!r} is missing .html or .mjs')

    params, data, t_start, t_end = _preview_payload(args.name, args.parsed_region)
    times = [
        round(t_start + (t_end - t_start) * i / (args.steps - 1), 3)
        for i in range(args.steps)
    ]

    output_path = Path(args.output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix='t2v_tr_preview_') as tmp:
        stage = Path(tmp)
        shutil.copytree(tr_root, stage / 'transitions')
        html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <style>
    :root {{
      --c-canvas: #faf8f4; --c-card: #ffffff; --c-surface: #f1ede5;
      --c-border: #d7d0c4; --c-ink: #1a1918; --c-ink2: #4a4845;
      --c-muted: #76736e; --c-focus: #2563eb; --c-focus-tint: rgba(37, 99, 235, 0.14);
      --c-chrome: #1e2430; --c-chrome-ink: #f8fafc;
      --c-tile0: #2563eb; --c-tile1: #1d4ed8; --c-tile2: #3b82f6; --c-tile3: #60a5fa; --c-tile4: #1e3a8a;
      --font-sans: sans-serif; --font-mono: monospace;
    }}
    html, body {{ margin: 0; padding: 0; width: 1920px; height: 1080px; overflow: hidden; background: var(--c-canvas); font-family: var(--font-sans); }}
    #host {{ position: relative; width: 1920px; height: 1080px; }}
  </style>
  <script>{GSAP_PREVIEW_SHIM}</script>
</head>
<body><div id="host"></div></body>
</html>"""
        (stage / 'index.html').write_text(html, encoding='utf-8')

        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(_QuietHandler, directory=str(stage)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        captured: list[tuple[float, bytes]] = []
        try:
            url = f'http://127.0.0.1:{server.server_port}/index.html'
            with chrome_cdp.launch_isolated(chrome_path=args.chrome_path) as session:
                page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
                page.goto(url, wait_until='domcontentloaded', timeout=30000)
                page.evaluate(
                    """async ({ name, params, data, dur }) => {
                      const host = document.getElementById('host');
                      const htmlText = await (await fetch(`./transitions/${name}/${name}.html`)).text();
                      const mod = await import(`./transitions/${name}/${name}.mjs`);
                      const doc = new DOMParser().parseFromString(htmlText, 'text/html');
                      const wrap = document.createElement('div');
                      wrap.style.cssText = 'position:absolute;inset:0;';
                      wrap.appendChild(doc.querySelector('template').content.cloneNode(true));
                      host.appendChild(wrap);
                      const root = wrap.querySelector('#root') || wrap.firstElementChild;
                      const inst = mod.init(root, { params, data, duration: dur, gsap: window.gsap });
                      if (inst.ready) await inst.ready;
                      window.__previewInst = inst;
                    }""",
                    {'name': args.name, 'params': params, 'data': data, 'dur': t_end + 0.5},
                )
                for t in times:
                    page.evaluate(
                        """(t) => {
                          const inst = window.__previewInst;
                          inst.timeline.seek(t, false);
                          if (typeof inst.seek === 'function') inst.seek(t);
                        }""",
                        t,
                    )
                    captured.append((t, page.screenshot(type='png')))
        finally:
            server.shutdown()
            server.server_close()

    sheet = _build_preview_sheet(captured, args.cell_width)
    sheet.save(output_path, format='PNG')
    log(f'wrote transition preview strip for {args.name} -> {output_path}')
    return {
        'success': True,
        'transition': args.name,
        'output': str(output_path),
        'steps': len(times),
        'times_s': times,
        'region': args.parsed_region,
        'size': {'width': sheet.width, 'height': sheet.height},
    }


def main() -> int:
    args = parse_args()
    if args.command == 'search':
        cli.print_json(run_search(args))
        return 0
    if args.command == 'preview-transition':
        cli.print_json(run_preview_transition(args))
        return 0
    raise ValueError(f'unsupported command: {args.command}')


if __name__ == '__main__':
    raise SystemExit(cli.run(main, TOOL_NAME))
