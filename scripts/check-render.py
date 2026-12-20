#!/usr/bin/env python3
"""对成品视频做确定性的渲染后检查。

在 composition 渲染（Phase 9 的 final.mp4）之后运行，替代任何整片抽帧采样。四组
检查，都是确定性的：

  1. 容器元数据检查：存在音轨；容器时长与音频时长的偏差 <= 0.5s；视频分辨率与
     inputs.json 中记录的 orientation 对应的精确画布一致（1920×1080、1080×1920
     或 1080×1440），不是只判断横竖。
  2. 通过 ffmpeg 的 blackdetect 滤镜检测黑屏（在 ffmpeg 内部对解码帧分析）：
     任何长于 --black-threshold（默认 0.5s）的黑屏区间，以及片尾的黑屏尾巴。
  3. 通过 ffmpeg 的 freezedetect 滤镜检测定格：任何长于 --freeze-threshold
     （默认 4s）的定格区间。
  4. 单次低分辨率灰度流像素检测（可用 --skip-pixel-qa 跳过）：
     - local_flash（阻塞 finding）：4×4 区块前后帧一致但中间单帧突变，抓出
       blackdetect 漏检的单帧局部闪黑/闪白/渲染坏块；
     - content_freeze（非阻塞 warning）：按 scene-config 的 content 区域（无
       regions 时排除底部 15% 字幕带）检测主体长时间静止（默认 >= 6.0s，忽略
       片尾 1.2s），抓出被滚动字幕掩盖的静态画面。

每条发现通过 --timeline 的 scene 时间范围映射回 scene_id：Phase 8 的
composition/scene-config.json（最终视觉 scenes）或旧工程的 timeline.json 叙事
scenes 都可以直接传入（前者额外提供 content 区域掩码，后者只读 scene_id /
begin_s / end_s）。当发现的时间不落在任何 scene 内时，取中点最近的 scene；
完全没有 scenes 时，scene_id 为 null。

用法：
  python3 check-render.py --video composition/renders/final.mp4 \
      --inputs inputs.json [--timeline composition/scene-config.json] \
      [--freeze-threshold 4.0] [--black-threshold 0.5] \
      [--content-freeze-threshold 6.0] [--skip-pixel-qa]

输出约定：
  stdout: 单个 JSON 对象
    success:  {"success": true, "video": ..., "duration_s": ...,
               "findings": [{"scene_id", "check", "issue", "time_s", "frame"}],
               "warnings": [{"scene_id", "check", "issue", "time_s", "end_s", "duration_s"}],
               "verdict": "pass" | "fail"}
    error:    {"success": false, "error": "..."}
  stderr: 带 `[check-render]` 前缀的人类可读进度行
  退出码：0 = 运行完成（检查结论 pass/fail 在 JSON 里），
          1 = 运行时错误，2 = 参数非法
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import cli
import media
import video_contract
from timeline_scenes import normalize_scenes, scene_ranges

TOOL_NAME = 'check-render'

FFMPEG_TIMEOUT_SECONDS = 600
FFPROBE_TIMEOUT_SECONDS = 30

DURATION_TOLERANCE_S = 0.5
BLACK_PIX_THRESHOLD = 0.10
FREEZE_NOISE_THRESHOLD = 0.001
END_EPSILON_S = 0.1

PIXEL_QA_LONG_EDGE = 96
LOCAL_FLASH_DIFF_THRESHOLD = 15
LOCAL_FLASH_NEIGHBOR_MAX_DIFF = 9
LOCAL_FLASH_PATCH_SIZE = 4
LOCAL_FLASH_MERGE_WINDOW_S = 0.5

CONTENT_FREEZE_SAMPLE_INTERVAL_S = 0.25
CONTENT_FREEZE_PIXEL_DIFF = 12
CONTENT_FREEZE_CHANGED_RATIO = 0.015
CONTENT_FREEZE_TAIL_IGNORE_S = 1.2
DEFAULT_CAPTION_BOTTOM_FRACTION = 0.15

BLACK_START_RE = re.compile(r'black_start[:=]?\s*([0-9.]+)')
BLACK_END_RE = re.compile(r'black_end[:=]?\s*([0-9.]+)')
FREEZE_START_RE = re.compile(r'freeze_start[:=]?\s*([0-9.]+)')
FREEZE_END_RE = re.compile(r'freeze_end[:=]?\s*([0-9.]+)')


log = cli.make_logger(TOOL_NAME)


def parse_args() -> argparse.Namespace:
    parser = cli.JsonArgumentParser(
        TOOL_NAME,
        description='Deterministic post-render checks (metadata, blackdetect, freezedetect, pixel QA).',
    )
    parser.add_argument('--video', required=True, help='Rendered video file to check.')
    parser.add_argument('--inputs', required=True, help='inputs.json (orientation source).')
    parser.add_argument(
        '--timeline',
        help='Scene ranges for scene_id mapping: Phase 8 composition/scene-config.json (final visual '
             'scenes), or legacy timeline.json narrative scenes.',
    )
    parser.add_argument(
        '--freeze-threshold',
        type=float,
        default=4.0,
        help='Minimum frozen segment length in seconds (default: 4.0).',
    )
    parser.add_argument(
        '--black-threshold',
        type=float,
        default=0.5,
        help='Minimum black segment length in seconds (default: 0.5).',
    )
    parser.add_argument(
        '--content-freeze-threshold',
        type=float,
        default=6.0,
        help='Minimum nearly-static content-region length in seconds for non-blocking warnings (default: 6.0).',
    )
    parser.add_argument(
        '--skip-pixel-qa',
        action='store_true',
        help='Skip low-res pixel QA pass (local_flash and content_freeze).',
    )
    args = parser.parse_args()
    if args.freeze_threshold <= 0:
        parser.error('--freeze-threshold must be greater than 0')
    if args.black_threshold <= 0:
        parser.error('--black-threshold must be greater than 0')
    if args.content_freeze_threshold <= 0:
        parser.error('--content-freeze-threshold must be greater than 0')
    return args


def load_orientation(inputs_path: Path) -> str | None:
    data = json.loads(inputs_path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError(f'{inputs_path} is not a JSON object')
    orientation = data.get('orientation')
    problem = video_contract.orientation_problem(orientation)
    if problem:
        raise ValueError(problem)
    return orientation


def load_timeline_scene_ranges(timeline_path: Path | None) -> list[tuple[str, float, float]]:
    """scene 时间范围（共享的宽松读取器）：scene-config.json 的最终视觉 scenes
    或旧 timeline.json 的叙事 scenes，都只读 scene_id / begin_s / end_s。"""
    if timeline_path is None:
        return []
    data = json.loads(Path(timeline_path).read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError(f'{timeline_path} is not a JSON object')
    scenes, warnings = normalize_scenes(data)
    for warning in warnings:
        log(f'timeline scenes: {warning}')
    return scene_ranges(scenes)


def map_time_to_scene(scene_ranges: list[tuple[str, float, float]], time_s: float) -> str | None:
    # 半开区间，使恰好从切点开始的发现归到切点之后的那个 scene；
    # 最后一个 scene 同时认领它的终点。
    final_end = max((end for _, _, end in scene_ranges), default=None)
    containing = [
        (index, scene_id, begin) for index, (scene_id, begin, end) in enumerate(scene_ranges)
        if begin <= time_s < end or (time_s == final_end and end == final_end)
    ]
    if containing:
        # 转场重叠时，后开始的视觉 scene 接管当前反馈归属。
        return max(containing, key=lambda item: (item[2], item[0]))[1]
    if not scene_ranges:
        return None
    # 回退到中点离该发现最近的 scene。
    nearest = min(scene_ranges, key=lambda r: abs((r[1] + r[2]) / 2 - time_s))
    return nearest[0]


def run_detection_pass(video_path: Path, black_threshold: float, freeze_threshold: float) -> str:
    """一次 ffmpeg 解码同时跑 blackdetect + freezedetect；返回 stderr。"""
    filter_expr = (
        f'blackdetect=d={black_threshold}:pix_th={BLACK_PIX_THRESHOLD},'
        f'freezedetect=n={FREEZE_NOISE_THRESHOLD}:d={freeze_threshold}'
    )
    log(f'Running detection pass: {filter_expr}')
    result = media.run_ffmpeg(
        [
            '-hide_banner',
            '-loglevel',
            'info',
            '-i',
            str(video_path),
            '-vf',
            filter_expr,
            '-an',
            '-f',
            'null',
            '-',
        ],
        timeout=FFMPEG_TIMEOUT_SECONDS,
    )
    return result.stderr


def parse_intervals(stderr_text: str) -> tuple[list[tuple[float, float]], list[tuple[float, float | None]]]:
    black_intervals = []
    freeze_starts: list[float] = []
    freeze_ends: list[float] = []
    line_count = 0
    unmatched_count = 0
    for line in stderr_text.splitlines():
        line_count += 1
        black_start = BLACK_START_RE.search(line)
        if black_start:
            black_end = BLACK_END_RE.search(line)
            start = float(black_start.group(1))
            end = float(black_end.group(1)) if black_end else start
            black_intervals.append((start, end))
            continue
        freeze_start = FREEZE_START_RE.search(line)
        if freeze_start:
            freeze_starts.append(float(freeze_start.group(1)))
            continue
        freeze_end = FREEZE_END_RE.search(line)
        if freeze_end:
            freeze_ends.append(float(freeze_end.group(1)))
            continue
        if 'black' in line or 'freeze' in line:
            unmatched_count += 1
    # 按顺序把 start 与 end 配对；始终没等到 end 的 start（定格跑到 EOF）保留
    # None，之后按容器时长收口。
    if len(freeze_starts) != len(freeze_ends):
        log(
            f'warning: {len(freeze_starts)} freeze_start line(s) but {len(freeze_ends)} '
            f'freeze_end line(s); unpaired starts are clamped to the video end'
        )
    freeze_intervals: list[tuple[float, float | None]] = [
        (start, freeze_ends[index] if index < len(freeze_ends) else None)
        for index, start in enumerate(freeze_starts)
    ]
    log(
        f'detection log parsed: {len(black_intervals)} black interval(s), '
        f'{len(freeze_intervals)} freeze interval(s), {unmatched_count} unmatched '
        f'black/freeze line(s) out of {line_count} log lines'
    )
    return black_intervals, freeze_intervals


def check_container(probe: dict[str, object], orientation: str | None) -> list[dict[str, object]]:
    findings = []
    if not probe['has_audio']:
        findings.append(
            {
                'scene_id': None,
                'check': 'audio_track',
                'issue': 'no audio track in rendered video',
                'time_s': None,
            }
        )
    elif probe['audio_duration_s'] is not None:
        deviation = abs(probe['container_duration_s'] - float(probe['audio_duration_s']))
        if deviation > DURATION_TOLERANCE_S:
            findings.append(
                {
                    'scene_id': None,
                    'check': 'duration_deviation',
                    'issue': (
                        f'container duration {probe["container_duration_s"]:.2f}s deviates from '
                        f'audio duration {probe["audio_duration_s"]:.2f}s by {deviation:.2f}s '
                        f'(tolerance {DURATION_TOLERANCE_S}s)'
                    ),
                    'time_s': None,
                }
            )
    width = int(probe['width'])
    height = int(probe['height'])
    expected = video_contract.orientation_canvas(orientation)
    if expected is None:
        raise ValueError(video_contract.orientation_problem(orientation))
    if (width, height) != expected:
        findings.append(
            {
                'scene_id': None,
                'check': 'orientation',
                'issue': f'expected {orientation} {expected[0]}x{expected[1]} but video is {width}x{height}',
                'time_s': None,
            }
        )
    return findings


def check_black_and_freeze(
    stderr_text: str,
    container_duration: float,
    freeze_threshold: float,
    scene_ranges: list[tuple[str, float, float]],
    *,
    parsed: tuple[list[tuple[float, float]], list[tuple[float, float | None]]] | None = None,
) -> list[dict[str, object]]:
    findings = []
    black_intervals, freeze_intervals = (
        parsed if parsed is not None else parse_intervals(stderr_text)
    )
    for start, end in black_intervals:
        duration = end - start
        scene_id = map_time_to_scene(scene_ranges, start)
        findings.append(
            {
                'scene_id': scene_id,
                'check': 'black_screen',
                'issue': f'black screen for {duration:.2f}s',
                'time_s': round(start, 3),
            }
        )
        if end >= container_duration - END_EPSILON_S:
            findings.append(
                {
                    'scene_id': scene_id,
                    'check': 'black_tail',
                    'issue': 'black tail at the end of the video',
                    'time_s': round(start, 3),
                }
            )
    for start, end in freeze_intervals:
        effective_end = end if end is not None else container_duration
        duration = effective_end - start
        findings.append(
            {
                'scene_id': map_time_to_scene(scene_ranges, start),
                'check': 'freeze',
                'issue': f'frozen picture for {duration:.2f}s (threshold {freeze_threshold}s)',
                'time_s': round(start, 3),
            }
        )
    return findings


def pixel_qa_grid_size(width: int, height: int) -> tuple[int, int]:
    """将画布按比例缩放到长边 96 px 的偶数网格，兼顾横屏与竖屏。"""
    if width >= height:
        grid_w = PIXEL_QA_LONG_EDGE
        grid_h = max(16, round(PIXEL_QA_LONG_EDGE * height / width / 2) * 2)
    else:
        grid_h = PIXEL_QA_LONG_EDGE
        grid_w = max(16, round(PIXEL_QA_LONG_EDGE * width / height / 2) * 2)
    return grid_w, grid_h


def probe_video_fps(video_path: Path) -> float | None:
    """用 ffprobe 读取首条视频流标称帧率；失败时返回 None 由总帧数推算。"""
    executable = media.ensure_binary(os.environ.get('FFPROBE_BIN', 'ffprobe'))
    result = subprocess.run(
        [
            executable, '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=avg_frame_rate,r_frame_rate',
            '-of', 'json',
            str(video_path),
        ],
        capture_output=True,
        text=True,
        timeout=FFPROBE_TIMEOUT_SECONDS,
        check=False,
    )
    if result.returncode != 0:
        return None
    try:
        streams = json.loads(result.stdout or '{}').get('streams') or []
    except json.JSONDecodeError:
        return None
    if not streams:
        return None
    for key in ('avg_frame_rate', 'r_frame_rate'):
        raw = streams[0].get(key)
        if not raw or raw in ('0/0', 'N/A'):
            continue
        try:
            fps = float(Fraction(str(raw)))
        except (ValueError, ZeroDivisionError):
            continue
        if fps > 0:
            return fps
    return None


def _rect_mask_indices(
    rects: list[tuple[float, float, float, float]],
    canvas_w: float,
    canvas_h: float,
    grid_w: int,
    grid_h: int,
) -> tuple[int, ...]:
    indices: set[int] = set()
    for x, y, w, h in rects:
        x0 = max(0, min(grid_w, int(x * grid_w / canvas_w)))
        y0 = max(0, min(grid_h, int(y * grid_h / canvas_h)))
        x1 = max(x0, min(grid_w, int((x + w) * grid_w / canvas_w + 0.999)))
        y1 = max(y0, min(grid_h, int((y + h) * grid_h / canvas_h + 0.999)))
        for row in range(y0, y1):
            base = row * grid_w
            for col in range(x0, x1):
                indices.add(base + col)
    return tuple(sorted(indices))


def load_scene_content_masks(
    timeline_path: Path | None,
    grid_w: int,
    grid_h: int,
) -> tuple[tuple[int, ...], dict[str, tuple[int, ...]]]:
    """为 content_freeze 构建主体内容像素掩码。

    scene-config.json 提供了明确的 content 区域时，取每个 scene 所有
    kind == "content" 区域的并集（天然排除 ground、caption-bar、nav-bar、
    presenter 等 reserved 区）；无 content 区域或旧 timeline.json 时，回退到
    排除底部 15% 字幕带。
    """
    cutoff_y = max(1, round(grid_h * (1.0 - DEFAULT_CAPTION_BOTTOM_FRACTION)))
    default_mask = tuple(range(cutoff_y * grid_w))
    if timeline_path is None:
        return default_mask, {}
    data = json.loads(Path(timeline_path).read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        return default_mask, {}
    canvas = data.get('canvas')
    if not isinstance(canvas, dict):
        return default_mask, {}
    try:
        canvas_w = float(canvas.get('width', 0))
        canvas_h = float(canvas.get('height', 0))
    except (TypeError, ValueError):
        return default_mask, {}
    if canvas_w <= 0 or canvas_h <= 0:
        return default_mask, {}

    by_scene: dict[str, tuple[int, ...]] = {}
    for scene in data.get('scenes') or []:
        if not isinstance(scene, dict) or not isinstance(scene.get('scene_id'), str):
            continue
        layout = scene.get('layout')
        regions = layout.get('regions') if isinstance(layout, dict) else None
        if not isinstance(regions, list):
            continue
        rects: list[tuple[float, float, float, float]] = []
        for region in regions:
            if not isinstance(region, dict) or region.get('kind') != 'content':
                continue
            rect = region.get('rect')
            if not isinstance(rect, dict):
                continue
            try:
                rx = float(rect['x'])
                ry = float(rect['y'])
                rw = float(rect['width'])
                rh = float(rect['height'])
            except (KeyError, TypeError, ValueError):
                continue
            if rw > 0 and rh > 0:
                rects.append((rx, ry, rw, rh))
        if rects:
            mask = _rect_mask_indices(rects, canvas_w, canvas_h, grid_w, grid_h)
            if mask:
                by_scene[scene['scene_id']] = mask
    return default_mask, by_scene


def detect_local_flash(
    prev_frame: bytes,
    curr_frame: bytes,
    next_frame: bytes,
    grid_w: int,
    grid_h: int,
) -> tuple[float, float] | None:
    """检查三连续灰度帧中间帧是否存在 >= 4×4 的局部单帧突变块。"""
    if prev_frame == curr_frame or curr_frame == next_frame:
        return None
    patch = LOCAL_FLASH_PATCH_SIZE
    diff_th = LOCAL_FLASH_DIFF_THRESHOLD
    neighbor_th = LOCAL_FLASH_NEIGHBOR_MAX_DIFF
    vertical = [0] * grid_w
    for row in range(grid_h):
        base = row * grid_w
        run_len = 0
        for col in range(grid_w):
            idx = base + col
            a = prev_frame[idx]
            b = curr_frame[idx]
            c = next_frame[idx]
            if abs(a - b) > diff_th and abs(b - c) > diff_th and abs(a - c) < neighbor_th:
                run_len += 1
                if run_len >= patch:
                    vertical[col] += 1
                    if vertical[col] >= patch:
                        cx = round((col - patch / 2 + 1) / grid_w, 3)
                        cy = round((row - patch / 2 + 1) / grid_h, 3)
                        return cx, cy
                    continue
            else:
                run_len = 0
            vertical[col] = 0
    return None


def _masked_changed_ratio(prev_frame: bytes, curr_frame: bytes, mask: tuple[int, ...]) -> float:
    if prev_frame == curr_frame or not mask:
        return 0.0
    changed = 0
    threshold = CONTENT_FREEZE_PIXEL_DIFF
    for idx in mask:
        if abs(curr_frame[idx] - prev_frame[idx]) > threshold:
            changed += 1
    return changed / len(mask)


def _read_exact(stream, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining > 0:
        chunk = stream.read(remaining)
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    return b''.join(chunks)


def run_pixel_qa_pass(
    video_path: Path,
    *,
    width: int,
    height: int,
    container_duration: float,
    content_freeze_threshold: float,
    scene_ranges: list[tuple[str, float, float]],
    timeline_path: Path | None,
    freeze_spans: list[tuple[float, float]],
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """单次 96px 灰度流解码，同时跑 local_flash（阻塞）与 content_freeze（非阻塞）。"""
    grid_w, grid_h = pixel_qa_grid_size(width, height)
    frame_size = grid_w * grid_h
    default_mask, masks_by_scene = load_scene_content_masks(timeline_path, grid_w, grid_h)
    fps = probe_video_fps(video_path)
    sample_step = max(1, round((fps or 25.0) * CONTENT_FREEZE_SAMPLE_INTERVAL_S))

    ffmpeg_bin = media.ensure_binary(os.environ.get('FFMPEG_BIN', 'ffmpeg'))
    command = [
        ffmpeg_bin, '-hide_banner', '-loglevel', 'error',
        '-i', str(video_path),
        '-an',
        '-vf', f'scale={grid_w}:{grid_h}:flags=area,format=gray',
        '-f', 'rawvideo', '-',
    ]
    log(f'Running pixel QA pass ({grid_w}x{grid_h} gray, sample_step={sample_step})')

    flash_hits: list[tuple[int, float, float]] = []
    quiet_frame_spans: list[tuple[int, int]] = []
    prev2: bytes | None = None
    prev1: bytes | None = None
    last_sample: bytes | None = None
    last_sample_idx = 0
    quiet_start_idx: int | None = None
    quiet_end_idx = 0
    frame_count = 0

    with tempfile.TemporaryFile() as stderr_file:
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=stderr_file)
        assert proc.stdout is not None
        try:
            while True:
                frame = _read_exact(proc.stdout, frame_size)
                if len(frame) < frame_size:
                    break
                idx = frame_count
                frame_count += 1

                if prev2 is not None and prev1 is not None:
                    hit = detect_local_flash(prev2, prev1, frame, grid_w, grid_h)
                    if hit is not None:
                        flash_hits.append((idx - 1, hit[0], hit[1]))
                prev2 = prev1
                prev1 = frame

                if idx == 0:
                    last_sample = frame
                    last_sample_idx = 0
                elif idx - last_sample_idx >= sample_step:
                    if fps is not None:
                        sid = map_time_to_scene(scene_ranges, idx / fps)
                        mask = masks_by_scene.get(sid, default_mask) if sid is not None else default_mask
                    else:
                        mask = default_mask
                    assert last_sample is not None
                    ratio = _masked_changed_ratio(last_sample, frame, mask)
                    if ratio < CONTENT_FREEZE_CHANGED_RATIO:
                        if quiet_start_idx is None:
                            quiet_start_idx = last_sample_idx
                        quiet_end_idx = idx
                    elif quiet_start_idx is not None:
                        quiet_frame_spans.append((quiet_start_idx, quiet_end_idx))
                        quiet_start_idx = None
                    last_sample = frame
                    last_sample_idx = idx
            returncode = proc.wait(timeout=FFMPEG_TIMEOUT_SECONDS)
        except BaseException:
            proc.kill()
            proc.wait()
            raise
        finally:
            proc.stdout.close()
        stderr_file.seek(0)
        stderr_bytes = stderr_file.read()

    if returncode != 0:
        raise media.FfmpegError(command, returncode, stderr_bytes.decode('utf-8', errors='replace'))

    if quiet_start_idx is not None and frame_count > 0:
        quiet_frame_spans.append((quiet_start_idx, max(quiet_end_idx, frame_count - 1)))

    effective_fps = fps or (frame_count / container_duration if container_duration > 0 and frame_count > 0 else 25.0)

    # 合并邻近单帧闪烁，生成阻塞 finding
    flash_findings: list[dict[str, object]] = []
    last_flash_s = -1e9
    for hit_idx, cx, cy in flash_hits:
        hit_s = hit_idx / effective_fps
        if hit_s - last_flash_s < LOCAL_FLASH_MERGE_WINDOW_S:
            continue
        last_flash_s = hit_s
        flash_findings.append(
            {
                'scene_id': map_time_to_scene(scene_ranges, hit_s),
                'check': 'local_flash',
                'issue': (
                    f'single-frame local flash / unpainted patch near '
                    f'({cx:.2f}, {cy:.2f}) at frame {hit_idx}'
                ),
                'time_s': round(hit_s, 3),
            }
        )

    # 整理主体静默段，去重已被 freezedetect 捕获的整屏定格，生成非阻塞 warning
    content_warnings: list[dict[str, object]] = []
    tail_cutoff = max(0.0, container_duration - CONTENT_FREEZE_TAIL_IGNORE_S)
    for start_idx, end_idx in quiet_frame_spans:
        start_s = start_idx / effective_fps
        end_s = min(end_idx / effective_fps, tail_cutoff)
        duration = end_s - start_s
        if duration < content_freeze_threshold:
            continue
        # 若该段主体静默已被阻塞性 freeze finding 覆盖过半，不再重复报 warning。
        covered_by_freeze = any(
            max(0.0, min(end_s, f_end) - max(start_s, f_start)) >= duration * 0.5
            for f_start, f_end in freeze_spans
        )
        if covered_by_freeze:
            continue
        content_warnings.append(
            {
                'scene_id': map_time_to_scene(scene_ranges, start_s),
                'check': 'content_freeze',
                'issue': (
                    f'content region nearly static for {duration:.2f}s '
                    f'(threshold {content_freeze_threshold}s; reserved regions excluded)'
                ),
                'time_s': round(start_s, 3),
                'end_s': round(end_s, 3),
                'duration_s': round(duration, 3),
            }
        )

    log(
        f'pixel QA complete: {frame_count} frame(s), {len(flash_findings)} local_flash finding(s), '
        f'{len(content_warnings)} content_freeze warning(s)'
    )
    return flash_findings, content_warnings


def main() -> int:
    args = parse_args()
    video_path = Path(args.video).expanduser()
    if not video_path.is_file():
        raise FileNotFoundError(f'video file not found: {args.video}')
    inputs_path = Path(args.inputs).expanduser()
    if not inputs_path.is_file():
        raise FileNotFoundError(f'inputs file not found: {args.inputs}')
    if args.timeline and not Path(args.timeline).expanduser().is_file():
        raise FileNotFoundError(f'timeline / scene-config file not found: {args.timeline}')

    resolved_video = video_path.resolve()
    resolved_timeline = Path(args.timeline).expanduser().resolve() if args.timeline else None

    metadata = media.probe(resolved_video, timeout=FFPROBE_TIMEOUT_SECONDS)
    if metadata['width'] is None or metadata['height'] is None:
        raise ValueError(f'no video stream found in {video_path}')
    probe = {
        'width': metadata['width'],
        'height': metadata['height'],
        'has_audio': metadata['has_audio'],
        'audio_duration_s': metadata['audio_duration_seconds'],
        'container_duration_s': metadata['duration_seconds'] or 0.0,
    }
    orientation = load_orientation(inputs_path.resolve())
    scene_ranges = load_timeline_scene_ranges(resolved_timeline)

    findings = check_container(probe, orientation)
    stderr_text = run_detection_pass(resolved_video, args.black_threshold, args.freeze_threshold)
    parsed_intervals = parse_intervals(stderr_text)
    freeze_spans = [
        (start, end if end is not None else probe['container_duration_s'])
        for start, end in parsed_intervals[1]
    ]
    findings.extend(
        check_black_and_freeze(
            stderr_text,
            probe['container_duration_s'],
            args.freeze_threshold,
            scene_ranges,
            parsed=parsed_intervals,
        )
    )

    warnings: list[dict[str, object]] = []
    if not args.skip_pixel_qa:
        flash_findings, content_warnings = run_pixel_qa_pass(
            resolved_video,
            width=int(probe['width']),
            height=int(probe['height']),
            container_duration=probe['container_duration_s'],
            content_freeze_threshold=args.content_freeze_threshold,
            scene_ranges=scene_ranges,
            timeline_path=resolved_timeline,
            freeze_spans=freeze_spans,
        )
        findings.extend(flash_findings)
        warnings.extend(content_warnings)

    # 确定性检查不带帧引用；qa-report.json 要求每条发现都有 frame 键，
    # 因此默认置为 null。
    for finding in findings:
        finding.setdefault('frame', None)

    verdict = 'fail' if findings else 'pass'
    log(
        f'checks complete: {len(findings)} finding(s), {len(warnings)} warning(s), '
        f'verdict={verdict}'
    )
    cli.print_json(
        {
            'success': True,
            'video': str(resolved_video),
            'duration_s': round(probe['container_duration_s'], 3),
            'findings': findings,
            'warnings': warnings,
            'verdict': verdict,
        }
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(cli.run(main, TOOL_NAME))
