"""Tests for the offline brand SVG logo pool and scripts/install-logos.py."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from cli_helpers import parse_stdout as parse_result

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / 'scripts' / 'install-logos.py'
LOGOS_DIR = REPO_ROOT / 'resources' / 'logos'


def run_cli(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        env=env,
    )


def test_vendored_logo_pool_manifest_and_svgs_are_complete():
    manifest_path = LOGOS_DIR / 'logos.json'
    credits_path = LOGOS_DIR / 'CREDITS.md'
    assert manifest_path.is_file()
    assert credits_path.is_file()

    data = json.loads(manifest_path.read_text(encoding='utf-8'))
    assert data['version'] == 1
    logos = data['logos']
    assert len(logos) >= 40

    referenced: set[str] = set()
    for logo_id, entry in logos.items():
        assert isinstance(entry['name'], str) and entry['name'].strip()
        assert isinstance(entry['light'], str) and entry['light'].endswith('.svg')
        light_path = LOGOS_DIR / entry['light']
        assert light_path.is_file(), f'{logo_id}: missing light svg {entry["light"]}'
        assert '<svg' in light_path.read_text(encoding='utf-8').lower()
        referenced.add(entry['light'])

        if entry.get('dark') is not None:
            assert isinstance(entry['dark'], str) and entry['dark'].endswith('.svg')
            dark_path = LOGOS_DIR / entry['dark']
            assert dark_path.is_file(), f'{logo_id}: missing dark svg {entry["dark"]}'
            assert '<svg' in dark_path.read_text(encoding='utf-8').lower()
            referenced.add(entry['dark'])

    on_disk = {p.name for p in LOGOS_DIR.glob('*.svg')}
    assert on_disk == referenced, f'unreferenced or missing svgs: {on_disk ^ referenced}'


def test_list_and_search_return_expected_brands():
    all_proc = run_cli('--list')
    assert all_proc.returncode == 0, all_proc.stderr
    all_data = parse_result(all_proc)
    assert all_data['success'] is True
    assert all_data['count'] == len(all_data['logos'])
    ids = {item['id'] for item in all_data['logos']}
    assert {'github', 'claude', 'openai', 'nvidia', 'docker'}.issubset(ids)

    filtered = parse_result(run_cli('--list', '--search', 'claude'))
    assert [item['id'] for item in filtered['logos']] == ['claude']


def test_install_light_dark_fallback_both_and_incremental_manifest(tmp_path: Path):
    target = tmp_path / 'composition' / 'assets' / 'logos'

    # dark mode: github has .dark.svg, claude falls back to light .svg
    proc = run_cli(str(target), '--names', 'github,claude', '--mode', 'dark')
    assert proc.returncode == 0, proc.stderr
    res = parse_result(proc)
    assert res['success'] is True
    assert res['dry_run'] is False
    by_id = {item['id']: item for item in res['installed']}
    assert by_id['github']['files'] == ['github.dark.svg']
    assert by_id['github']['fallback_to_light'] is False
    assert by_id['claude']['files'] == ['claude.svg']
    assert by_id['claude']['fallback_to_light'] is True
    assert (target / 'github.dark.svg').is_file()
    assert (target / 'claude.svg').is_file()

    # Incremental second install with alias + both mode preserves previous manifest entries
    proc2 = run_cli(str(target), '--names', 'Visual Studio Code', '--names', 'openai', '--mode', 'both')
    assert proc2.returncode == 0, proc2.stderr
    res2 = parse_result(proc2)
    ids2 = {item['id'] for item in res2['installed']}
    assert ids2 == {'visual-studio-code', 'openai'}
    assert (target / 'openai.svg').is_file()
    assert (target / 'openai.dark.svg').is_file()
    assert (target / 'visual-studio-code.svg').is_file()

    manifest = json.loads((target / 'logos-manifest.json').read_text(encoding='utf-8'))
    assert manifest['version'] == 1
    assert set(manifest['installed']) == {'github', 'claude', 'visual-studio-code', 'openai'}


def test_dry_run_does_not_write_files(tmp_path: Path):
    target = tmp_path / 'dry_logos'
    proc = run_cli(str(target), '--names', 'github,figma', '--dry-run')
    assert proc.returncode == 0, proc.stderr
    res = parse_result(proc)
    assert res['dry_run'] is True
    assert len(res['installed']) == 2
    assert not target.exists()


def test_unknown_brand_and_invalid_cli_combinations(tmp_path: Path):
    unknown = run_cli(str(tmp_path / 'out'), '--names', 'githb')
    assert unknown.returncode == 1
    err = parse_result(unknown)
    assert err['success'] is False
    assert 'github' in err['error']

    missing_target = run_cli('--names', 'github')
    assert missing_target.returncode == 2
    assert parse_result(missing_target)['success'] is False

    search_with_names = run_cli(str(tmp_path / 'out'), '--names', 'github', '--search', 'git')
    assert search_with_names.returncode == 2
    assert parse_result(search_with_names)['success'] is False

    target_with_list = run_cli(str(tmp_path / 'out'), '--list')
    assert target_with_list.returncode == 2
    assert parse_result(target_with_list)['success'] is False
