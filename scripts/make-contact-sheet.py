#!/usr/bin/env python3
"""从渲染好的视频生成按 scene 分组的 contact sheet。

可选 --motion-pair SCENE_ID BEFORE_S AFTER_S 将同一场的动作前后帧并排放在最前（全片秒，可重复）。
默认采样保留：在每个 scene 的中点抽一帧。qa_level=strict 额外为每个 scene 抽一张入场帧
（scene 起点 + 0.25s），并在相邻 scene 之间的每个切点抽三帧（切点前 0.4s / 切点
/ 切点后 0.4s，均夹到视频时长之内）。

每 4 帧用 Pillow 拼成一张 2x2 的 sheet：每帧带一条黑色标注条，写明 scene_id、
帧类型和时间戳。sheet 以 sheet_001.jpg…… 写入输出目录（默认 qa/）；单张标注过的
帧保留在 <output_dir>/frames/ 下。

本脚本不做任何视觉调用 —— 由主 agent（和用户）自己看 sheet。帧与 scene 的对应
关系在 stdout 上报告。

用法：
  python3 make-contact-sheet.py --video composition/renders/final.mp4 \
      --timeline composition/scene-config.json --inputs inputs.json [--output-dir qa]
  旧单 layout 工程可将 --timeline 换成 transcribe/timeline.json（叙事 scenes）。

输出约定：
  stdout: 单个 JSON 对象
    success: {"success": true, "output_dir": ..., "qa_level": ...,
              "vision_check_required": bool, "frame_count": N,
              "sheet_count": M, "sheets": [...],
              "frames": [{"scene_id", "kind", "time_s", "image", "sheet", "cell"}]}
    error:   {"success": false, "error": "..."}
  stderr: 带 `[make-contact-sheet]` 前缀的人类可读进度行
  退出码：0 = 成功，1 = 运行时错误，2 = 参数非法
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path

import cli
import media
from timeline_scenes import normalize_scenes, scene_ranges

TOOL_NAME = 'make-contact-sheet'

FFMPEG_TIMEOUT_SECONDS = 300
FFPROBE_TIMEOUT_SECONDS = 30

FRAMES_PER_SHEET = 4
GRID_COLUMNS = 2
CELL_WIDTH_PX = 640
FFMPEG_JPEG_QSCALE = 3
PIL_JPEG_QUALITY = 90

CUT_WINDOW_S = 0.4
ENTRANCE_OFFSET_S = 0.25

QA_LEVELS = ('standard', 'strict')

FRAME_GLOB = 'frame_*.jpg'


@dataclass
class FrameSpec:
    scene_id: str
    kind: str
    time_s: float


log = cli.make_logger(TOOL_NAME)


def parse_args() -> argparse.Namespace:
    parser = cli.JsonArgumentParser(TOOL_NAME, description='Extract per-scene frames and montage 2x2 contact sheets.')
    parser.add_argument('--video', required=True, help='Rendered video file.')
    parser.add_argument(
        '--timeline',
        required=True,
        help='Scene list: Phase 8 composition/scene-config.json (final visual scenes) or legacy '
             'timeline.json narrative scenes; only scene_id / begin_s / end_s are read.',
    )
    parser.add_argument('--output-dir', default='qa', help='Output directory for sheets (default: qa).')
    parser.add_argument('--inputs', required=True, help='inputs.json; qa_level controls extraction and vision QA.')
    parser.add_argument(
        '--motion-pair', nargs=3, action='append', default=[],
        metavar=('SCENE_ID', 'BEFORE_S', 'AFTER_S'),
        help='Prepend a before/after row for a scene (absolute video seconds; repeatable).',
    )
    args = parser.parse_args()
    pairs = []
    for scene_id, start, end in args.motion_pair:
        try:
            before, after = round(float(start), 3), round(float(end), 3)
        except ValueError:
            parser.error(f'--motion-pair {scene_id}: expected two times in seconds')
        if not (0 <= before < after and math.isfinite(after)):
            parser.error(f'--motion-pair {scene_id}: need finite 0 <= BEFORE_S < AFTER_S at ms precision')
        pairs.append((scene_id, before, after))
    args.motion_pair = pairs
    return args


def load_scenes(timeline_path: Path) -> list[dict[str, object]]:
    """scene 列表（共享的宽松读取器）：scene-config.json 的最终视觉 scenes 或
    timeline.json 的叙事 scenes，都只读 scene_id / begin_s / end_s。

    非法的 scene 会被跳过并给出警告；只有结果完全为空才算错误，因为没有东西可以
    用来生成 sheet。
    """
    data = json.loads(timeline_path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError(f'{timeline_path} is not a JSON object')
    scenes, warnings = normalize_scenes(data)
    for warning in warnings:
        log(f'timeline scenes: {warning}')
    if not scenes:
        raise ValueError(f'{timeline_path} has no valid scenes; nothing to build sheets from')
    return scenes


def load_qa_level(inputs_path: Path) -> str:
    data = json.loads(inputs_path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError(f'{inputs_path} is not a JSON object')
    qa_level = data.get('qa_level', 'standard')
    if qa_level not in ('quick', *QA_LEVELS):
        raise ValueError(f'{inputs_path} field qa_level must be quick, standard, or strict')
    return qa_level


def clamp_time(time_s: float, duration_s: float) -> float:
    return min(max(time_s, 0.0), max(duration_s - 0.01, 0.0))


def build_frame_specs(
    scenes: list[dict[str, object]], qa_level: str, duration_s: float,
    *,
    transition_scenes: list[dict[str, object]] | None = None,
    motion_pairs: list[tuple[str, float, float]] | None = None,
) -> list[FrameSpec]:
    specs = []
    # Put pairs first so each fits on a single row, even with an odd number of midpoints.
    if motion_pairs:
        ranges = {sid: (begin, end) for sid, begin, end in scene_ranges(scenes)}
        for scene_id, before, after in motion_pairs:
            if scene_id not in ranges:
                raise ValueError(f'--motion-pair: unknown scene_id {scene_id!r}')
            begin, end = ranges[scene_id]
            end = min(end, duration_s)
            if not begin <= before < after < end:
                raise ValueError(f'--motion-pair {scene_id}: both times must be inside [{begin}, {end})')
            specs.append(FrameSpec(scene_id, 'motion_before', before))
            specs.append(FrameSpec(scene_id, 'motion_after', after))
    for scene in scenes:
        scene_id = scene['scene_id']
        begin = scene['begin_s']
        end = scene['end_s']
        midpoint = (begin + end) / 2
        specs.append(FrameSpec(scene_id=scene_id, kind='midpoint', time_s=clamp_time(midpoint, duration_s)))
        if qa_level == 'strict':
            entrance = clamp_time(begin + ENTRANCE_OFFSET_S, duration_s)
            specs.append(FrameSpec(scene_id=scene_id, kind='entrance', time_s=entrance))
    if qa_level == 'strict':
        transitions = transition_scenes if transition_scenes is not None else scenes
        for previous, current in zip(transitions, transitions[1:]):
            # 视觉布局在新 scene 开始时切换；重叠转场不能取首尾中点，否则
            # 会把实际切换后的画面错当成切换前。
            cut = (
                current['begin_s'] if transition_scenes is not None
                else (previous['end_s'] + current['begin_s']) / 2
            )
            label = f"{previous['scene_id']}->{current['scene_id']}"
            specs.append(
                FrameSpec(scene_id=label, kind='cut_before', time_s=clamp_time(cut - CUT_WINDOW_S, duration_s))
            )
            specs.append(FrameSpec(scene_id=label, kind='cut_mid', time_s=clamp_time(cut, duration_s)))
            specs.append(
                FrameSpec(scene_id=label, kind='cut_after', time_s=clamp_time(cut + CUT_WINDOW_S, duration_s))
            )
    return specs


def extract_frame(video_path: Path, time_s: float, output_path: Path) -> None:
    media.run_ffmpeg(
        [
            '-hide_banner',
            '-loglevel',
            'error',
            '-y',
            '-ss',
            f'{time_s:.3f}',
            '-i',
            str(video_path),
            '-frames:v',
            '1',
            '-q:v',
            str(FFMPEG_JPEG_QSCALE),
            str(output_path),
        ],
        timeout=FFMPEG_TIMEOUT_SECONDS,
    )


def annotate_frame(image_path: Path, spec: FrameSpec) -> None:
    """在帧上画一条黑色标注条（scene_id、类型、时间戳）。"""
    from PIL import Image, ImageDraw, ImageFont

    with Image.open(image_path) as image:
        frame = image.convert('RGB')
    width, height = frame.size
    strip_height = max(24, height // 12)
    annotation = Image.new('RGB', (width, strip_height), (0, 0, 0))
    draw = ImageDraw.Draw(annotation)
    font_size = max(14, strip_height - 10)
    try:
        font = ImageFont.load_default(size=font_size)
    except TypeError:  # Pillow < 10.1 的兜底
        font = ImageFont.load_default()
    text = f'{spec.scene_id}  [{spec.kind}]  t={spec.time_s:.2f}s'
    draw.text((8, strip_height // 2), text, fill=(255, 255, 255), font=font, anchor='lm')
    combined = Image.new('RGB', (width, height + strip_height), (0, 0, 0))
    combined.paste(annotation, (0, 0))
    combined.paste(frame, (0, strip_height))
    combined.save(image_path, quality=PIL_JPEG_QUALITY)


def scale_to_width(image: Image.Image, width: int) -> Image.Image:
    from PIL import Image

    if image.width == width:
        return image
    height = round(image.height * width / image.width)
    return image.resize((width, height), Image.LANCZOS)


def build_sheets(
    frames_dir: Path, specs: list[FrameSpec], output_dir: Path
) -> tuple[list[Path], list[dict[str, object]]]:
    from PIL import Image

    sheet_paths = []
    mapping = []
    sheet_count = math.ceil(len(specs) / FRAMES_PER_SHEET)
    for sheet_index in range(sheet_count):
        chunk_offset = sheet_index * FRAMES_PER_SHEET
        chunk = specs[chunk_offset : chunk_offset + FRAMES_PER_SHEET]
        cells: list[tuple[FrameSpec, Path]] = []
        images = []
        for cell_index, spec in enumerate(chunk):
            frame_path = frames_dir / f'frame_{chunk_offset + cell_index + 1:03d}.jpg'
            cells.append((spec, frame_path))
            with Image.open(frame_path) as image:
                images.append(scale_to_width(image.convert('RGB'), CELL_WIDTH_PX))
        cell_height = max(image.height for image in images)
        sheet = Image.new('RGB', (CELL_WIDTH_PX * GRID_COLUMNS, cell_height * GRID_COLUMNS), (255, 255, 255))
        for cell_index, image in enumerate(images):
            left = (cell_index % GRID_COLUMNS) * CELL_WIDTH_PX
            top = (cell_index // GRID_COLUMNS) * cell_height
            sheet.paste(image, (left, top))
        sheet_path = output_dir / f'sheet_{sheet_index + 1:03d}.jpg'
        sheet.save(sheet_path, quality=PIL_JPEG_QUALITY)
        sheet_paths.append(sheet_path)
        for cell_index, (spec, frame_path) in enumerate(cells):
            mapping.append(
                {
                    'scene_id': spec.scene_id,
                    'kind': spec.kind,
                    'time_s': round(spec.time_s, 3),
                    'image': str(frame_path),
                    'sheet': str(sheet_path),
                    'cell': cell_index,
                }
            )
    return sheet_paths, mapping


def main() -> int:
    args = parse_args()
    video_path = Path(args.video).expanduser()
    if not video_path.is_file():
        raise FileNotFoundError(f'video file not found: {args.video}')
    scene_path = Path(args.timeline).expanduser()
    if not scene_path.is_file():
        raise FileNotFoundError(f'scene timing file not found: {scene_path}')
    inputs_path = Path(args.inputs).expanduser()
    if not inputs_path.is_file():
        raise FileNotFoundError(f'inputs file not found: {args.inputs}')
    qa_level = load_qa_level(inputs_path.resolve())
    media.ensure_media_binaries()
    duration_s = media.probe_duration(video_path.resolve(), timeout=FFPROBE_TIMEOUT_SECONDS)
    scenes = load_scenes(scene_path.resolve())
    extraction_level = 'strict' if qa_level == 'strict' else 'standard'
    specs = build_frame_specs(scenes, extraction_level, duration_s, motion_pairs=args.motion_pair)

    output_dir = Path(args.output_dir).expanduser()
    frames_dir = output_dir / 'frames'
    frames_dir.mkdir(parents=True, exist_ok=True)
    for stale in frames_dir.glob(FRAME_GLOB):
        stale.unlink()

    log(f'Extracting {len(specs)} frame(s) from {video_path} (qa_level={qa_level})...')
    for index, spec in enumerate(specs):
        frame_path = frames_dir / f'frame_{index + 1:03d}.jpg'
        extract_frame(video_path.resolve(), spec.time_s, frame_path)
        annotate_frame(frame_path, spec)

    sheet_paths, mapping = build_sheets(frames_dir, specs, output_dir)
    log(f'Wrote {len(sheet_paths)} sheet(s) to {output_dir}')
    cli.print_json(
        {
            'success': True,
            'output_dir': str(output_dir.resolve()),
            'qa_level': qa_level,
            'vision_check_required': qa_level != 'quick',
            'frame_count': len(specs),
            'sheet_count': len(sheet_paths),
            'sheets': [str(path.resolve()) for path in sheet_paths],
            'frames': mapping,
        }
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(cli.run(main, TOOL_NAME))
