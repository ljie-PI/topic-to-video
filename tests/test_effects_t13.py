"""T13 native props: actual MP4 gates, including a CLI-mode preview wrapper."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
IDS = ('chat-thread', 'photo-wall-3d', 'vinyl-player', 'ruler-progress',
       'procedural-fish', 'terminal-demo')
pytestmark = pytest.mark.usefixtures('require_chrome')


def cli_modules(destination):
    """The preview CLI has no params flag; stage a local mode adapter only."""
    shutil.copytree(ROOT / 'modules', destination)
    folder = destination / 'effects/terminal-demo'
    (folder / 'terminal-demo.mjs').rename(folder / 'implementation.mjs')
    (folder / 'terminal-demo.mjs').write_text(
        "import {init as original} from './implementation.mjs';\n"
        "export function init(root, options) {return original(root, "
        "{...options, params:{...options.params, mode:'cli-tilt'}});}\n")
    return destination


@pytest.mark.parametrize('name,cli', [(name, False) for name in IDS] + [('terminal-demo', True)])
def test_render_preview(name, cli, tmp_path):
    command = [sys.executable, str(ROOT / 'scripts/module-catalog.py'),
               'render-preview', name, '--output', str(tmp_path / 'preview.mp4'),
               '--duration', '1.2', '--fps', '10', '--size', '640x360']
    if cli:
        command.extend(['--modules-dir', str(cli_modules(tmp_path / 'modules'))])
    run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=240)
    assert run.returncode == 0, run.stdout + run.stderr
    result = json.loads(run.stdout)
    for gate in ('ffprobe_valid', 'deterministic', 'non_static', 'non_blank'):
        assert result[gate] is True, result


@pytest.mark.parametrize('name', IDS)
def test_recipe_contract(name):
    folder = ROOT / 'modules/effects' / name
    recipe = (folder / f'{name}.md').read_text()
    assert 120 <= len(recipe.splitlines()) <= 220
    assert 'status: verified' in recipe
    assert 'runtime: module' in recipe
    assert 'energy: [' in recipe
    source = '\n'.join((folder / f'{name}.{ext}').read_text() for ext in ('html', 'mjs'))
    assert 'stroke:none' in source
    for forbidden in ('window.__timelines', 'repeat: -1', 'Math.random()', 'https://'):
        assert forbidden not in source
    assert 'destroy()' in source
