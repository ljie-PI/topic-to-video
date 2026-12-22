"""Integration tests for scripts/make-contact-sheet.py.

The test seam is the script's command line (repo convention: stdout = one
JSON, exit codes 0 / 1 / 2). A tiny testsrc video is generated with ffmpeg in
a tmp dir and paired with fabricated timeline.json and inputs.json files.
ffmpeg / ffprobe are required dependencies, without them these tests fail via
the require_ffmpeg fixture, never skip.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from cli_helpers import parse_stdout as parse_result

pytestmark = pytest.mark.usefixtures('require_ffmpeg')

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / 'scripts' / 'make-contact-sheet.py'

TIMELINE = {
    'total_s': 10.0,
    'scenes': [
        {'scene_id': 'intro', 'begin_s': 0.0, 'end_s': 2.0},
        {'scene_id': 'middle', 'begin_s': 2.0, 'end_s': 5.0},
        {'scene_id': 'outro', 'begin_s': 5.0, 'end_s': 10.0},
    ],
}


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


def make_video(path: Path) -> None:
    subprocess.run(
        [
            'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
            '-f', 'lavfi', '-i', 'testsrc=duration=10:size=320x240:rate=25',
            '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def write_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')


def run_sheet(workspace: Path, output_dir: str = 'qa', *args: str) -> subprocess.CompletedProcess:
    return run_cli(
        '--video', str(workspace / 'final.mp4'),
        '--timeline', str(workspace / 'timeline.json'),
        '--inputs', str(workspace / 'inputs.json'),
        '--output-dir', str(workspace / output_dir),
        *args,
    )


@pytest.fixture(scope='module')
def sample_video_bytes(tmp_path_factory: pytest.TempPathFactory, require_ffmpeg) -> bytes:
    video = tmp_path_factory.mktemp('contact_sheet_video') / 'sample.mp4'
    make_video(video)
    return video.read_bytes()


@pytest.fixture
def workspace(tmp_path: Path, sample_video_bytes: bytes) -> Path:
    (tmp_path / 'final.mp4').write_bytes(sample_video_bytes)
    write_json(tmp_path / 'timeline.json', TIMELINE)
    write_json(tmp_path / 'inputs.json', {'qa_level': 'standard'})
    return tmp_path


@pytest.mark.parametrize('qa_level, expected_level, vision_required', [
    pytest.param('standard', 'standard', True, id='standard'),
    pytest.param('quick', 'quick', False, id='quick'),
    pytest.param(None, 'standard', True, id='default'),
])
def test_standard_frames_and_vision_policy(workspace: Path, qa_level, expected_level, vision_required):
    from PIL import Image

    write_json(workspace / 'inputs.json', {} if qa_level is None else {'qa_level': qa_level})
    proc = run_sheet(workspace)
    result = parse_result(proc)
    assert proc.returncode == 0
    assert result['success'] is True
    assert result['qa_level'] == expected_level
    assert result['vision_check_required'] is vision_required
    assert result['frame_count'] == 3
    assert result['sheet_count'] == math.ceil(3 / 4)
    assert len(result['sheets']) == 1
    for frame in result['frames']:
        assert frame['kind'] == 'midpoint'
        assert Path(frame['image']).is_file()
        assert Path(frame['sheet']).is_file()
    by_scene = {f['scene_id']: f['time_s'] for f in result['frames']}
    assert by_scene == {'intro': 1.0, 'middle': 3.5, 'outro': 7.5}

    if qa_level == 'standard':
        for sheet in result['sheets']:
            with Image.open(sheet) as image:
                assert image.quantization[0][0] <= 10
        for frame in result['frames']:
            with Image.open(frame['image']) as image:
                width, height = image.size
                strip = image.convert('RGB').crop((0, 0, width, max(8, height // 12)))
            colors = strip.getcolors(maxcolors=1_000_000) or []
            assert min(band for _, rgb in colors for band in rgb) == 0
            assert max(band for _, rgb in colors for band in rgb) > 200


def test_sheet_count_is_ceil_frames_over_four(workspace: Path):
    timeline = json.loads(json.dumps(TIMELINE))
    timeline['scenes'] = [
        {'scene_id': f's{i}', 'begin_s': float(i), 'end_s': float(i) + 1} for i in range(5)
    ]
    write_json(workspace / 'timeline.json', timeline)
    result = parse_result(run_sheet(workspace))
    assert result['frame_count'] == 5
    assert result['sheet_count'] == 2  # ceil(5/4)
    for sheet in result['sheets']:
        assert Path(sheet).is_file()
        assert Path(sheet).stat().st_size > 0


def test_strict_adds_entrance_and_cut_point_frames(workspace: Path):
    write_json(workspace / 'inputs.json', {'qa_level': 'strict'})
    result = parse_result(run_sheet(workspace, 'qa_strict'))
    assert result['qa_level'] == 'strict'
    assert result['vision_check_required'] is True
    kinds = [f['kind'] for f in result['frames']]
    # 3 midpoints + 3 entrances + 2 cut points x (before/mid/after)
    assert kinds.count('midpoint') == 3
    assert kinds.count('entrance') == 3
    assert kinds.count('cut_before') == 2
    assert kinds.count('cut_mid') == 2
    assert kinds.count('cut_after') == 2
    assert result['frame_count'] == 3 + 3 + 6
    assert result['sheet_count'] == math.ceil(12 / 4)
    cut_frames = [f for f in result['frames'] if f['kind'].startswith('cut_')]
    assert all('->' in f['scene_id'] for f in cut_frames)


@pytest.mark.parametrize('level, base_count', [('standard', 3), ('strict', 12)])
def test_motion_pairs_share_rows_and_keep_regular_samples(workspace: Path, level: str, base_count: int):
    write_json(workspace / 'inputs.json', {'qa_level': level})
    proc = run_sheet(
        workspace, 'qa', '--motion-pair', 'middle', '2.125', '4.6',
        '--motion-pair', 'outro', '6', '8.5',
    )
    assert proc.returncode == 0, proc.stdout
    result = parse_result(proc)
    frames = result['frames']
    assert len(frames) == base_count + 4
    assert [(f['scene_id'], f['kind'], f['time_s'], f['cell']) for f in frames[:4]] == [
        ('middle', 'motion_before', 2.125, 0), ('middle', 'motion_after', 4.6, 1),
        ('outro', 'motion_before', 6, 2), ('outro', 'motion_after', 8.5, 3),
    ]
    assert all(f['sheet'] == result['sheets'][0] for f in frames[:4])
    assert [f['time_s'] for f in frames[4:] if f['kind'] == 'midpoint'] == [1, 3.5, 7.5]


@pytest.mark.parametrize('scene, before, after, code', [
    ('absent', '2', '3', 1), ('middle', '1.8', '3', 1), ('middle', '3', '5', 1),
    ('middle', '4', '3', 2), ('middle', '3', '3.0001', 2), ('middle', 'nan', '4', 2),
    ('middle', '2', 'inf', 2), ('middle', '2s', '4', 2),
])
def test_bad_motion_pair_preserves_existing_frames(workspace: Path, scene: str, before: str, after: str, code: int):
    existing = workspace / 'qa/frames/frame_existing.jpg'
    existing.parent.mkdir(parents=True)
    existing.write_bytes(b'previous sample')
    proc = run_sheet(workspace, 'qa', '--motion-pair', scene, before, after)
    assert proc.returncode == code
    assert '--motion-pair' in parse_result(proc)['error']
    assert existing.read_bytes() == b'previous sample'


def test_legacy_strict_keeps_narrative_gap_cut_midpoint(workspace: Path):
    write_json(workspace / 'inputs.json', {'qa_level': 'strict'})
    write_json(workspace / 'timeline.json', {'scenes': [
        {'scene_id': 'a', 'begin_s': 0, 'end_s': 2},
        {'scene_id': 'b', 'begin_s': 4, 'end_s': 6},
    ]})

    result = parse_result(run_sheet(workspace, 'qa_gap'))
    cuts = {f['kind']: f['time_s'] for f in result['frames'] if f['kind'].startswith('cut_')}
    assert cuts == {'cut_before': 2.6, 'cut_mid': 3.0, 'cut_after': 3.4}


def test_missing_scenes_in_timeline_is_runtime_error(workspace: Path):
    write_json(
        workspace / 'timeline.json',
        {'total_s': 10.0, 'paragraphs': [{'index': 1, 'begin_s': 0.0, 'end_s': 10.0}]},
    )
    proc = run_sheet(workspace)
    assert proc.returncode == 1
    result = parse_result(proc)
    assert result['success'] is False


def test_missing_required_inputs_exit_1(workspace: Path):
    missing_video = run_cli(
        '--video', str(workspace / 'nope.mp4'),
        '--timeline', str(workspace / 'timeline.json'),
        '--inputs', str(workspace / 'inputs.json'),
    )
    assert missing_video.returncode == 1
    assert parse_result(missing_video)['success'] is False

    missing_inputs = run_cli(
        '--video', str(workspace / 'final.mp4'),
        '--timeline', str(workspace / 'timeline.json'),
        '--inputs', str(workspace / 'nope.json'),
    )
    assert missing_inputs.returncode == 1
    assert parse_result(missing_inputs)['success'] is False


@pytest.mark.parametrize('binary_env', ['FFMPEG_BIN', 'FFPROBE_BIN'])
def test_missing_media_binary_preserves_existing_frames(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, binary_env: str
):
    output_dir = workspace / 'qa'
    frames_dir = output_dir / 'frames'
    frames_dir.mkdir(parents=True)
    existing = frames_dir / 'frame_existing.jpg'
    existing.write_bytes(b'pre-existing frame')
    monkeypatch.setenv(binary_env, '/nonexistent')

    proc = run_sheet(workspace)

    assert proc.returncode == 1
    assert existing.read_bytes() == b'pre-existing frame'
