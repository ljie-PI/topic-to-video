"""T15A real-video gates, including the independent logo-chain branch."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
IDS = ('avatar-network-arch', 'animated-charts', 'brand-reveal-zoom',
       'proof-takeover-chain', 'path-flow', 'path-scrub')
pytestmark = pytest.mark.usefixtures('require_chrome')


@pytest.mark.parametrize('ident,override', [(ident, None) for ident in IDS] + [
    ('proof-takeover-chain', "mode: 'logo-chain'"),
    ('avatar-network-arch', "mode: 'orbit-3d'"),
    ('brand-reveal-zoom', "mode: 'outro'"),
    *[('animated-charts', f"variant: '{v}'") for v in ('donut', 'racing', 'rating')],
])
def test_render_preview(ident, override, tmp_path):
    modules = ROOT / 'modules'
    if override:
        # Public CLI has no params flag: inject a default into an isolated copy,
        # leaving the actual init contract and rendering pipeline unchanged.
        modules = tmp_path / 'modules'
        shutil.copytree(ROOT / 'modules', modules)
        source = modules / 'effects' / ident / f'{ident}.mjs'
        text = source.read_text()
        text = text.replace(' const timeline=', f' params = {{{override}, ...params}};\n const timeline=', 1) if ident != 'proof-takeover-chain' else text.replace("  if(params.mode===", f'  params = {{{override}, ...params}};\n  if(params.mode===', 1)
        source.write_text(text)
    output = tmp_path / f'{ident}.mp4'
    result = subprocess.run([
        sys.executable, str(ROOT / 'scripts/module-catalog.py'),
        'render-preview', ident, '--modules-dir', str(modules),
        '--output', str(output), '--duration', '1.2', '--fps', '10',
        '--size', '640x360'], capture_output=True, text=True, timeout=180, cwd=ROOT)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    for gate in ('success', 'ffprobe_valid', 'deterministic', 'non_static', 'non_blank'):
        assert report[gate] is True, report
    assert output.stat().st_size > 1000


@pytest.mark.parametrize('ident', IDS)
def test_recipe_contract(ident):
    folder = ROOT / 'modules/effects' / ident
    recipe = (folder / f'{ident}.md').read_text()
    assert 120 <= len(recipe.splitlines()) <= 220
    for token in ('status: verified', 'runtime: module', 'scope: scene', 'cases:'):
        assert token in recipe
    source = '\n'.join((folder / f'{ident}.{ext}').read_text() for ext in ('html', 'mjs'))
    for token in ('window.__timelines', 'repeat: -1', 'Math.random()', 'Date.now()', 'https://'):
        assert token not in source
    assert 'destroy()' in source


def test_svg_path_draw_independent_discovery():
    recipe = (ROOT / 'modules/effects/avatar-network-arch/avatar-network-arch.md').read_text()
    assert '### svg-path-draw' in recipe
    assert 'motion-list.md #44' in recipe
    assert all(name in recipe for name in ('path-flow', 'path-scrub', 'topology-graph'))
