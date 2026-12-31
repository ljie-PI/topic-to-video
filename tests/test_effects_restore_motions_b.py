"""Restored native motion modules: real browser video acceptance gates."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
IDS = ('progress-fill', 'metric-build', 'draw-connector', 'state-morph',
       'panel-reflow', 'paper-fanout', 'sprite-move')
pytestmark = pytest.mark.usefixtures('require_chrome')


@pytest.mark.parametrize('ident', IDS)
def test_render_preview(ident, tmp_path):
    output = tmp_path / f'{ident}.mp4'
    result = subprocess.run(
        [sys.executable, str(ROOT / 'scripts/module-catalog.py'),
         'render-preview', ident, '--kind', 'effects', '--output', str(output),
         '--duration', '1.2', '--fps', '10', '--size', '640x360'],
        capture_output=True, text=True, timeout=180, cwd=ROOT)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    for gate in ('ffprobe_valid', 'deterministic', 'non_static', 'non_blank'):
        assert report[gate] is True, report
    assert output.stat().st_size > 1000
