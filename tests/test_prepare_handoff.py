"""CLI integration contracts: bounded Phase 8 context and unchanged dispatch envelope."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from cli_helpers import load_script_module

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/prepare-handoff.py'
INPUTS = dict(input_mode='standard', duration='5min', language='zh', orientation='landscape',
              coding_agent='pi-coding-agent', fetch_materials=True)


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False), encoding='utf-8')


def workspace(tmp_path):
    ws = tmp_path / 'workspace with spaces'
    write(ws / 'inputs.json', INPUTS)
    write(ws / 'material-catalog.json', {'entries': []})
    write(ws / 'script.txt', '\n\n'.join('旁白原文' for _ in range(20)))
    write(ws / 'scene-plan.json', [dict(scene_id=f's{i}', paragraphs=[i], content_plan='说明变化') for i in range(1,21)])
    for path in ('voice_clone/narration.mp3', 'narration.txt', 'narration-offsets.json', 'transcribe/transcript.json'):
        write(ws / path, '[]')
    write(ws / 'transcribe/timeline.json', {'paragraphs': [dict(index=i, begin_s=(i-1)*5, end_s=i*5) for i in range(1,21)]})
    layout = json.loads((ROOT / 'modules/layouts/landscape-full.json').read_text())
    write(ws / 'composition/scene-config.json', dict(version=1, total_s=100, canvas=layout['canvas'], scenes=[
        dict(scene_id=f's{i}', source_scene_ids=[f's{i}'], begin_s=(i-1)*5, end_s=i*5,
             template=None, layout={k:layout[k] for k in ('regions','caption')}) for i in range(1,21)]))
    write(ws / 'composition/storyboard.md', '\n'.join(f'## s{i}\n首态：完整\n终态：完成\neffect_id：effect{i}\n' + '历史创意不应传递' * 1000 for i in range(1,21)))
    return ws


def run(ws, *args, script=SCRIPT):
    proc = subprocess.run([sys.executable, str(script), str(ws), 'composition', *args], capture_output=True, text=True)
    result = json.loads(proc.stdout)
    return proc, result


def prepare(ws, *args, **kwargs):
    proc, result = run(ws, *args, **kwargs)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert result['success'] is True
    assert result['dispatch_prompt'] == f'读取 {ws}/composition-handoff.md 并按它执行；完成后报告产物路径。'
    return (ws / 'composition-handoff.md').read_text()


@pytest.mark.parametrize('batch', ['global', 'scene', 'assemble'])
def test_zero_module_body_leak(tmp_path, batch):
    skill = tmp_path / 'skill'
    shutil.copytree(ROOT / 'scripts', skill / 'scripts', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(ROOT / 'references', skill / 'references')
    shutil.copytree(ROOT / 'modules', skill / 'modules')
    sentinel = 'SENTINEL_EFFECT_BODY_DO_NOT_LEAK'
    for path in (skill / 'modules').rglob('*.md'):
        path.write_text(path.read_text() + '\n' + sentinel)
    ws = workspace(tmp_path)
    before = (ws / 'composition/scene-config.json').read_bytes()
    args = ['--batch', batch] + (['--scene-id', 's20'] if batch == 'scene' else [])
    text = prepare(ws, *args, script=skill / 'scripts/prepare-handoff.py')
    for path in [ws / 'composition-handoff.md', *(ws / 'composition/.bundles').glob('*')]:
        assert sentinel not in path.read_text()
    assert before == (ws / 'composition/scene-config.json').read_bytes()
    if batch != 'scene':
        assert ' resolve' not in text


def test_constant_scene_bundle_size_and_real_slice(tmp_path):
    ws = workspace(tmp_path)
    prepare(ws, '--batch', 'scene', '--scene-id', 's1')
    prepare(ws, '--batch', 'scene', '--scene-id', 's20')
    a, b = [ws / f'composition/.bundles/{s}.json' for s in ('s1', 's20')]
    assert abs(b.stat().st_size-a.stat().st_size) < 1000
    data = json.loads(b.read_text())
    assert data['script'] == '旁白原文'
    assert data['previous_effect_ids'] == ['effect18', 'effect19']
    assert '历史创意' not in b.read_text()
    text = (ws / 'composition-handoff.md').read_text()
    for name in ('scene-plan.json', 'timeline.json', 'material-catalog.json', 'storyboard.md'):
        assert str(ws / name) not in text


def test_original_only_adds_shared_cards(tmp_path):
    ws = workspace(tmp_path)
    text = prepare(ws, '--batch', 'scene', '--scene-id', 's1')
    assert 'fallback-card.md' not in text and 'principles.md' not in text
    text = prepare(ws, '--batch', 'scene', '--scene-id', 's1', '--original')
    assert 'fallback-card.md' in text and 'principles.md' in text


def test_default_core_refs_model_and_literal_requests(tmp_path):
    ws = workspace(tmp_path)
    write(ws / 'inputs.json', dict(INPUTS, composition_requests=['保留 {{name}}'],
                                 delegation={'composition': {'agent':'codex', 'model':'exact'}}))
    proc, result = run(ws)
    assert proc.returncode == 1 and 'not resolved' in result['error']
    text = prepare(ws, '--resolved-model', 'exact')
    assert 'codex' in text and '实际模型：exact' in text and '{{name}}' in text
    refs = text.split('## Required References')[1].split('## Additional')[0]
    assert len([line for line in refs.splitlines() if line[:1].isdigit()]) == 3
    assert 'designs/designs.md' not in refs


def test_deterministic_expansion_and_declared_assets(tmp_path):
    module = load_script_module('prepare-handoff.py', 'handoff_expansion')
    ws = workspace(tmp_path)
    assert len(module.expand_design(ws, 'github')) == 5
    design = json.loads((ws / 'composition/design.json').read_text())
    assert design['preset'] == 'github' and '--c-ink' in design['tokens']
    assert module.expand_layout('landscape-full')['caption']['font_size_px'] > 0
    write(ws / 'composition/asset-manifest.json', {'files':['transitions/shared/transition-region.mjs']})
    module.copy_assets(ws)
    assert (ws / 'composition/modules/transitions/shared/transition-region.mjs').exists()
    write(ws / 'composition/asset-manifest.json', {'files':['../inputs.json']})
    with pytest.raises(ValueError):
        module.copy_assets(ws)


@pytest.mark.parametrize('args', [('--batch','scene'), ('--original',), ('--batch','scene','--scene-id','../bad')])
def test_invalid_batch_contract(tmp_path, args):
    proc, result = run(workspace(tmp_path), *args)
    assert proc.returncode != 0 and not result['success']


@pytest.mark.parametrize('step', ['catalog', 'script', 'cover'])
def test_other_step_generation_and_refresh_are_unchanged(tmp_path, step):
    ws = tmp_path / step
    write(ws / 'inputs.json', dict(INPUTS, source='https://example.com'))
    write(ws / 'research-brief.md', '# Brief')
    write(ws / 'material-catalog.json', {'entries': []})
    write(ws / 'harvest_page/manifest.json', {'version': 2, 'entries': []})
    write(ws / 'vision_analyze/topic-context.txt', 'Topic')
    for relative in ('script.txt', 'scene-plan.json', 'transcribe/timeline.json',
                     'composition/design.json', 'composition/scene-config.json',
                     'composition/assets/subtitle-units.json', 'composition/renders/final.mp4'):
        write(ws / relative, '[]')
    command = [sys.executable, str(SCRIPT), str(ws), step]
    proc = subprocess.run(command, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    result = json.loads(proc.stdout)
    assert result['fonts'] is None
    assert result['handoff_path'] == str(ws / f'{step}-handoff.md')
    target = ws / f'references/delegation/{step}/base-instructions.md'
    target.write_text('user edit')
    assert subprocess.run(command, capture_output=True).returncode == 0
    assert target.read_text() == 'user edit'
    assert subprocess.run(command + ['--refresh'], capture_output=True).returncode == 0
    assert target.read_bytes() == (ROOT / f'references/delegation/{step}/base-instructions.md').read_bytes()


def test_missing_prerequisite_does_not_materialize(tmp_path):
    ws = workspace(tmp_path)
    (ws / 'transcribe/timeline.json').unlink()
    proc, _ = run(ws)
    assert proc.returncode != 0
    assert not (ws / 'modules').exists()
