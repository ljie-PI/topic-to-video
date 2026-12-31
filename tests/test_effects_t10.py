"""T10 real-browser video gates; intentionally exercise the public renderer."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
IDS = ('hero-counter-burst', 'hacker-flip-3d', 'typewriter-suite',
       'vertical-ticker', 'spotlight-sweep', 'text-depth-3d')


@pytest.mark.usefixtures('require_chrome')
@pytest.mark.parametrize('ident', IDS)
def test_render_preview(ident, tmp_path):
    output = tmp_path / f'{ident}.mp4'
    result = subprocess.run(
        [sys.executable, str(ROOT / 'scripts/module-catalog.py'),
         'render-preview', ident, '--output', str(output),
         '--duration', '1.2', '--fps', '10', '--size', '640x360'],
        capture_output=True, text=True, timeout=180, cwd=ROOT)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    for gate in ('ffprobe_valid', 'deterministic', 'non_static', 'non_blank'):
        assert report[gate] is True, report
    assert output.stat().st_size > 1000


@pytest.mark.parametrize('ident', IDS)
def test_recipe_contract(ident):
    folder = ROOT / 'modules/effects' / ident
    recipe = (folder / f'{ident}.md').read_text()
    assert 120 <= len(recipe.splitlines()) <= 220
    source = '\n'.join((folder / f'{ident}.{ext}').read_text() for ext in ('html', 'mjs'))
    assert 'window.__timelines' not in source
    assert 'infinite' not in source
    assert 'repeat: -1' not in source
    assert 'tabular-nums' in source
    assert 'destroy()' in source


def test_hero_independent_cases():
    recipe = (ROOT / 'modules/effects/hero-counter-burst/hero-counter-burst.md').read_text()
    assert '#center-expansion' in recipe
    assert '#svg-micro-motion' in recipe
    source = (ROOT / 'modules/effects/hero-counter-burst/hero-counter-burst.mjs').read_text()
    assert '(1 - START_OFFSET)' in source
    assert 'COUNT_AT + COUNT_DUR + .25' in source
