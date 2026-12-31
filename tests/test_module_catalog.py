"""Tests for scripts/module-catalog.py (search and offline transition preview)."""
from __future__ import annotations

import subprocess
import json
import shutil
import sys
from pathlib import Path

from PIL import Image
import pytest

from cli_helpers import parse_stdout as parse_result

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / 'scripts' / 'module-catalog.py'


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


def test_search_covers_all_seven_module_layers_and_filters():
    proc = run_cli('search')
    assert proc.returncode == 0, proc.stderr
    data = parse_result(proc)
    assert data['success'] is True
    assert data['count'] == len(data['items'])

    layers = {item['layer'] for item in data['items']}
    assert layers == {'designs', 'layouts', 'widgets', 'transitions', 'effects'}

    # Verify new motions and transitions are indexed
    motions = parse_result(run_cli('search', '--kind', 'effects', '--include-planned'))
    motion_ids = {item['id'] for item in motions['items']}
    assert len(motion_ids) >= 22
    assert {'shared-text-morph', 'prefix-swap', 'inline-slot-expand', 'brand-launch'}.issubset(motion_ids)

    transitions = parse_result(run_cli('search', '--layer', 'transitions', '--has-code'))
    transition_ids = {item['id'] for item in transitions['items']}
    assert len(transition_ids) >= 7
    assert {'moving-bands', 'seam-open'}.issubset(transition_ids)
    assert all(item['has_code'] is True for item in transitions['items'])

    # Keyword search matches across Chinese summary/title
    query_res = parse_result(run_cli('search', '--layer', 'transitions', '--query', '中缝'))
    assert [item['id'] for item in query_res['items']] == ['seam-open']


@pytest.mark.usefixtures('require_chrome')
def test_preview_transition_renders_six_frame_png_strip_in_chrome(tmp_path: Path):
    out_mb = tmp_path / 'moving-bands.png'
    proc = run_cli(
        'preview-transition', 'moving-bands',
        '--output', str(out_mb),
        '--steps', '6',
        '--cell-width', '320',
    )
    assert proc.returncode == 0, proc.stderr
    res = parse_result(proc)
    assert res['success'] is True
    assert res['transition'] == 'moving-bands'
    assert res['steps'] == 6
    assert len(res['times_s']) == 6
    assert out_mb.is_file()
    with Image.open(out_mb) as img:
        assert img.format == 'PNG'
        assert img.width == res['size']['width']
        assert img.height == res['size']['height']
        assert img.width > 900

    # Scoped region preview on seam-open
    out_so = tmp_path / 'seam-open-region.png'
    proc2 = run_cli(
        'preview-transition', 'seam-open',
        '--output', str(out_so),
        '--region', '120,140,1120,680',
        '--steps', '4',
        '--cell-width', '320',
    )
    assert proc2.returncode == 0, proc2.stderr
    res2 = parse_result(proc2)
    assert res2['region'] == {'x': 120, 'y': 140, 'width': 1120, 'height': 680}
    assert out_so.is_file()


def test_invalid_transition_and_bad_preview_flags_report_json_errors(tmp_path: Path):
    missing = run_cli('preview-transition', 'no-such-transition', '--output', str(tmp_path / 'x.png'))
    assert missing.returncode == 1
    assert parse_result(missing)['success'] is False

    bad_steps = run_cli('preview-transition', 'seam-open', '--output', str(tmp_path / 'x.png'), '--steps', '1')
    assert bad_steps.returncode == 2
    assert parse_result(bad_steps)['success'] is False

    bad_region = run_cli('preview-transition', 'seam-open', '--output', str(tmp_path / 'x.png'), '--region', '1,2,3')
    assert bad_region.returncode == 2
    assert parse_result(bad_region)['success'] is False


@pytest.mark.usefixtures('require_chrome')
def test_crossfade_preview_frames_visibly_change(tmp_path: Path):
    output = tmp_path / 'crossfade.png'
    proc = run_cli('preview-transition', 'crossfade', '--output', str(output), '--steps', '6', '--cell-width', '320')
    assert proc.returncode == 0, proc.stderr
    result = parse_result(proc)
    assert result['steps'] == 6
    with Image.open(output) as sheet:
        # Six cells in two rows of three; exclude timestamp strips and gutters.
        first = sheet.crop((6, 6, 326, 186)).convert('RGB')
        last = sheet.crop((658, 220, 978, 400)).convert('RGB')
        from PIL import ImageChops, ImageStat
        delta = ImageStat.Stat(ImageChops.difference(first, last))
        assert sum(delta.mean) > 80, 'crossfade must visibly switch content, not emit six identical blank frames'


def test_shared_portrait_docs_and_no_sibling_reference_ownership():
    result = parse_result(run_cli('search', '--include-planned'))
    items = {item['id']: item for item in result['items']}
    assert items['portrait-3x4']['doc'] == 'layouts/portrait.md'
    assert items['portrait-3x4-presenter']['doc'] == 'layouts/portrait-presenter.md'
    assert all('/reference/' not in path for item in result['items'] for path in item['files'])
    assert items['document-stack']['has_code']
    assert not items['ambient-formation']['has_code']


def test_build_verify_and_tamper_errors(tmp_path):
    root = tmp_path / 'modules'
    shutil.copytree(REPO_ROOT / 'modules', root)
    assert run_cli('build', '--modules-dir', str(root)).returncode == 0
    assert run_cli('verify', '--modules-dir', str(root)).returncode == 0
    index = root / 'catalog.json'
    original = index.read_text()
    data = json.loads(original)
    data['items'].append(data['items'][0])
    index.write_text(json.dumps(data))
    assert run_cli('verify', '--modules-dir', str(root)).returncode == 1
    index.write_text(original)
    (root / 'effects' / 'flow-path' / 'flow-path.md').write_text('tampered')
    assert run_cli('verify', '--modules-dir', str(root)).returncode == 1
    data['version'] = -1
    index.write_text(json.dumps(data))
    assert run_cli('shortlist', '--index', str(index)).returncode == 1
    index.unlink()
    missing = run_cli('verify', '--modules-dir', str(root))
    assert missing.returncode == 1
    assert parse_result(missing)['success'] is False


def test_index_only_isolation_aliases_and_hard_filters(tmp_path):
    index = tmp_path / 'catalog.json'
    shutil.copyfile(REPO_ROOT / 'modules/catalog.json', index)
    for command in ('shortlist', 'search'):
        result = parse_result(run_cli(command, '--index', str(index), '--kind', 'effects', '--compact'))
        assert result['items']
        serialized = json.dumps(result)
        assert '.md' not in serialized and '.mjs' not in serialized
        assert all(i['status'] != 'planned' for i in result['items'])
    a = parse_result(run_cli('search', '--index', str(index), '--query', 'K 线'))
    b = parse_result(run_cli('search', '--index', str(index), '--query', 'K线'))
    c = parse_result(run_cli('search', '--index', str(index), '--query', 'candlestick'))
    assert a['items'] == b['items'] == c['items']
    assert a['recommended'] == 'chart-build'
    alias = parse_result(run_cli('search', '--index', str(index), '--query', 'landscape-chapter'))
    assert alias['recommended'] == 'landscape-full'
    context = tmp_path / 'context.json'
    context.write_text(json.dumps({'energy': 'calm', 'exclude_ids': ['flow-path'], 'available_requires': []}))
    result = parse_result(run_cli('shortlist', '--index', str(index), '--context', str(context), '--kind', 'effects'))
    assert 'flow-path' not in {i['id'] for i in result['items']}
    assert all('calm' in i['energy'] for i in result['items'])


def test_resolve_selected_content_and_audit():
    result = parse_result(run_cli('resolve', '--ids', 'chart-build', '--kind', 'effects'))
    assert result['items'][0]['content']
    assert result['read_files'] == ['effects/chart-build/chart-build.md']
    assert run_cli('resolve', '--ids', '../not-an-id').returncode == 1


def test_nested_metadata_helpers_and_recipe_preview_rejection(tmp_path):
    root = tmp_path / 'modules'
    directory = root / 'effects' / 'future-effect'
    directory.mkdir(parents=True)
    (directory / 'future-effect.md').write_text('''---
id: future-effect
scope: technique
runtime: recipe
status: ready
energy: [calm, moderate]
helpers: [camera.mjs]
tags: [未来]
summary: 只编译这句摘要
cases:
  - when: 阅读独立证据
    task: 定位目标
    requires: [real_screenshot]
    avoid: 无素材
    aliases: [寻找证据]
    sources: [legacy/example]
---
# future-effect

## 参数
必要参数 sentinel

## 原片
不应返回的原片长段落
''')
    shared = root / 'effects' / 'shared'
    shared.mkdir()
    (shared / 'camera.mjs').write_text('export function aim(root, box) { return root; }\nconst secret = 123;')
    assert run_cli('build', '--modules-dir', str(root)).returncode == 0
    assert run_cli('verify', '--modules-dir', str(root)).returncode == 0
    index = json.loads((root / 'catalog.json').read_text())
    assert index['items'][0]['cases'][0]['requires'] == ['real_screenshot']
    assert 'sentinel' not in json.dumps(index)
    resolved = parse_result(run_cli('resolve', '--modules-dir', str(root), '--ids', 'future-effect', '--section', '参数'))
    assert 'sentinel' in resolved['items'][0]['content']
    assert '不应返回' not in resolved['items'][0]['content']
    assert resolved['items'][0]['helpers']['camera.mjs'] == ['export function aim(root, box)']
    assert resolved['read_files'] == ['effects/future-effect/future-effect.md', 'effects/shared/camera.mjs']
    transition = root / 'transitions' / 'recipe-only'
    transition.mkdir(parents=True)
    (transition / 'recipe-only.md').write_text('---\nid: recipe-only\nruntime: recipe\n---\n# Recipe')
    proc = run_cli('preview-transition', 'recipe-only', '--modules-dir', str(root), '--output', str(tmp_path / 'out.png'))
    assert proc.returncode == 1
    assert 'recipe-only.md' in proc.stdout and 'solidified' in proc.stdout


@pytest.fixture
def future_index(tmp_path):
    data = json.loads((REPO_ROOT / 'modules/catalog.json').read_text())
    scroll = next(i for i in data['items'] if i['id'] == 'tracked-scroll')
    scroll['status'] = 'ready'
    template = next(i for i in data['items'] if i['id'] == 'flow-path')
    existing_ids = {item['id'] for item in data['items']}
    for ident, when, requires, avoid in [
        ('workflow-approval', '任务失败后重试 人工审批', ['human_approval'], '无人工审批 没有人审批'),
        ('hero-counter-burst', '冲击性核心数字', ['single_hero_metric'], '看表格右下角的单位'),
        ('push', '翻到下一页', [], '同一视口 翻到下一条'),
    ]:
        if ident not in existing_ids:
            data['items'].append({**template, 'id': ident, 'cases': [dict(when=when, task=when, requires=requires, avoid=avoid, aliases=[], sources=[])]})
    path = tmp_path / 'catalog.json'
    path.write_text(json.dumps(data))
    return path


@pytest.mark.parametrize('query,requires,expected,rejected', [
    ('看表格右下角的单位', ['real_screenshot', 'target_box'], 'focus-callout', ['hero-counter-burst']),
    ('从第一季度看到第四季度', ['comparable_values'], 'chart-build', ['hero-counter-burst']),
    ('从第一季度看到第四季度 只有表格截图 核对原文', ['readable_long_asset', 'known_stops'], 'tracked-scroll', ['chart-build']),
    ('任务失败后重试 无人工审批', [], 'flow-path', ['workflow-approval']),
    ('同一张架构图相邻深讲两段', [], 'none', ['tile-wipe']),
    ('翻到下一条 长榜单仍在同一视口', ['readable_long_asset', 'known_stops'], 'tracked-scroll', ['page-slide-over', 'push']),
    ('只有结论，无数据、无素材', [], 'none', ['chart-build', 'focus-callout']),
])
def test_natural_language_routing(future_index, tmp_path, query, requires, expected, rejected):
    context = tmp_path / 'constraints.json'
    context.write_text(json.dumps({'available_requires': requires}))
    result = parse_result(run_cli('search', '--index', str(future_index), '--context', str(context), '--query', query, '--compact'))
    assert result['recommended'] == expected
    assert not set(rejected).intersection(i['id'] for i in result['items'])
    if expected == 'none':
        assert result['items'] == []


@pytest.mark.usefixtures('require_chrome')
@pytest.mark.parametrize('ident', ['crossfade', 'chart-build'])
def test_real_mp4_preview(tmp_path, ident):
    proc = run_cli('render-preview', ident, '--output', str(tmp_path), '--duration', '0.6', '--fps', '10', '--size', '640x360')
    assert proc.returncode == 0, proc.stdout + proc.stderr
    result = parse_result(proc)
    expected_name = f'transition-{ident}.mp4' if ident == 'crossfade' else f'{ident}.mp4'
    output = tmp_path / expected_name
    assert Path(result['output']) == output
    assert output.stat().st_size > 0
    assert all(result[k] is True for k in ('ffprobe_valid', 'deterministic', 'non_static', 'non_blank'))
    assert result['video']['width'] == 640
    assert result['video']['height'] == 360
    assert result['video']['pix_fmt'] == 'yuv420p'
    # Exact 1:1 real-time sampling (dt == 1/fps, no slow-motion time stretching)
    times = result['sample_times_s']
    assert len(times) == 6
    assert all(abs((b - a) - 0.1) < 1e-5 for a, b in zip(times, times[1:]))
    if ident == 'chart-build':
        assert result['init_duration'] == pytest.approx(0.6)
