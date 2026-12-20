"""Tests for scripts/module-catalog.py (search and offline transition preview)."""
from __future__ import annotations

import subprocess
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
    assert layers == {'designs', 'layouts', 'widgets', 'components', 'motions', 'transitions', 'templates'}

    # Verify new motions and transitions are indexed
    motions = parse_result(run_cli('search', '--layer', 'motions'))
    motion_ids = {item['id'] for item in motions['items']}
    assert len(motion_ids) == 24
    assert {'shared-text-morph', 'prefix-swap', 'inline-slot-expand'}.issubset(motion_ids)

    transitions = parse_result(run_cli('search', '--layer', 'transitions', '--has-code'))
    transition_ids = {item['id'] for item in transitions['items']}
    assert len(transition_ids) == 11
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
