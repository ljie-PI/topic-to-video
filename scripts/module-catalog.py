#!/usr/bin/env python3
"""模块库预编译检索、隔离读取与真实浏览器预览工具。

维护期 build / verify 编译并严格校验五块模块与文件指纹。
选型期 shortlist / search 仅读取 catalog.json；只有显式旧临时目录兼容扫描。
实现期 resolve 仅读取已选正文与 helper 签名，并返回 read_files 审计。
render-preview 逐帧 seek、校验确定性及画面变化，输出真实 H.264 MP4；
preview-transition 保留固化转场 PNG 预览条接口。

用法：
  python3 scripts/module-catalog.py search [--layer effects] [--query 对比] [--has-code]
  python3 scripts/module-catalog.py preview-transition moving-bands --output /tmp/mb.png [--steps 6] [--region 120,140,1120,680]

输出约定：
  stdout : 单个 JSON 对象
  stderr : 带 `[module-catalog]` 前缀的人类可读进度
  退出码 : 0 = 成功，1 = 运行时错误，2 = 参数非法
"""
from __future__ import annotations

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import math
from pathlib import Path
import re
import shutil
import ast
import hashlib
import subprocess
import unicodedata
from PIL import ImageChops, ImageStat
import tempfile
import threading
from typing import Any

from PIL import Image, ImageDraw

import chrome_cdp
import cli
from video_contract import _layout_doc_candidates

TOOL_NAME = 'module-catalog'
REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODULES_DIR = REPO_ROOT / 'modules'
LAYERS = KINDS = ('designs', 'layouts', 'widgets', 'transitions', 'effects')

log = cli.make_logger(TOOL_NAME)

# 精简的确定性 GSAP 兼容 shim（与 tests/test_transitions_browser.py 保持一致），
# 离线预览所有 modules/transitions/* 而无需外部 CDN 或 node_modules。
GSAP_PREVIEW_SHIM = r"""
(() => {
  const isEl = (t) => t instanceof Element;
  const asArr = (t) => {
    if (Array.isArray(t)) return t;
    if (typeof NodeList !== 'undefined' && t instanceof NodeList) return [...t];
    if (typeof t === 'string') return [...document.querySelectorAll(t)];
    return [t];
  };
  const cssProp = (k) => k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase());
  const num = (v, fb = 0) => { const n = parseFloat(v); return Number.isFinite(n) ? n : fb; };
  const TF_KEYS = new Set(['x', 'y', 'z', 'scale', 'scaleX', 'scaleY', 'rotation', 'rotate', 'rotateX', 'rotateY', 'skewX', 'skewY']);
  const defTf = () => ({ x: 0, y: 0, z: 0, sx: 1, sy: 1, rot: 0, rx: 0, ry: 0, skx: 0, sky: 0 });
  const readTf = (el) => el.dataset.__tf ? JSON.parse(el.dataset.__tf) : defTf();
  const writeTf = (el, st) => {
    el.dataset.__tf = JSON.stringify(st);
    const parts = [];
    if (st.x || st.y || st.z) parts.push(st.z ? `translate3d(${st.x}px, ${st.y}px, ${st.z}px)` : `translate(${st.x}px, ${st.y}px)`);
    if (st.rx) parts.push(`rotateX(${st.rx}deg)`);
    if (st.ry) parts.push(`rotateY(${st.ry}deg)`);
    if (st.rot) parts.push(`rotate(${st.rot}deg)`);
    if (st.skx) parts.push(`skewX(${st.skx}deg)`);
    if (st.sky) parts.push(`skewY(${st.sky}deg)`);
    if (st.sx !== 1 || st.sy !== 1) parts.push(st.sx === st.sy ? `scale(${st.sx})` : `scale(${st.sx}, ${st.sy})`);
    el.style.transform = parts.length ? parts.join(' ') : 'none';
  };
  const put = (el, k, v) => {
    if (!isEl(el)) return;
    if (TF_KEYS.has(k)) {
      const st = readTf(el);
      if (k === 'x') st.x = num(v, 0);
      else if (k === 'y') st.y = num(v, 0);
      else if (k === 'z') st.z = num(v, 0);
      else if (k === 'scale') { st.sx = st.sy = num(v, 1); }
      else if (k === 'scaleX') st.sx = num(v, 1);
      else if (k === 'scaleY') st.sy = num(v, 1);
      else if (k === 'rotation' || k === 'rotate') st.rot = num(v, 0);
      else if (k === 'rotateX') st.rx = num(v, 0);
      else if (k === 'rotateY') st.ry = num(v, 0);
      else if (k === 'skewX') st.skx = num(v, 0);
      else if (k === 'skewY') st.sky = num(v, 0);
      writeTf(el, st);
      return;
    }
    if (k === 'transformOrigin') { el.style.transformOrigin = String(v); return; }
    if (k === 'width' || k === 'height' || k === 'left' || k === 'top') {
      el.style[k] = typeof v === 'number' ? `${v}px` : String(v);
      return;
    }
    el.style.setProperty(cssProp(k), String(v));
  };
  const get = (el, k) => {
    if (!isEl(el)) return 0;
    if (TF_KEYS.has(k)) {
      const st = readTf(el);
      if (k === 'x') return st.x;
      if (k === 'y') return st.y;
      if (k === 'z') return st.z;
      if (k === 'scale' || k === 'scaleX') return st.sx;
      if (k === 'scaleY') return st.sy;
      if (k === 'rotation' || k === 'rotate') return st.rot;
      if (k === 'rotateX') return st.rx;
      if (k === 'rotateY') return st.ry;
      if (k === 'skewX') return st.skx;
      if (k === 'skewY') return st.sky;
    }
    const inline = el.style.getPropertyValue(cssProp(k));
    if (inline !== '') return num(inline, inline);
    const comp = getComputedStyle(el).getPropertyValue(cssProp(k));
    return num(comp, comp);
  };
  const easeFn = (name, p) => {
    if (!name || name === 'none' || name === 'linear') return p;
    const s = String(name);
    if (s.startsWith('back.out')) {
      const m = s.match(/\(([^)]+)\)/);
      const c1 = m ? num(m[1], 1.70158) : 1.70158;
      const c3 = c1 + 1;
      return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2);
    }
    if (s === 'power2.out') return 1 - (1 - p) * (1 - p);
    if (s === 'power3.out') return 1 - Math.pow(1 - p, 3);
    if (s === 'power2.in') return p * p;
    if (s === 'power3.in') return p * p * p;
    if (s === 'power2.inOut' || s === 'sine.inOut') return p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
    if (s === 'power3.inOut') return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
    return p;
  };
  const mix = (a, b, p) => {
    if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * p;
    if (typeof a === 'string' && typeof b === 'string') {
      const m1 = a.match(/^(-?\d+(?:\.\d+)?)([a-z%]*)$/);
      const m2 = b.match(/^(-?\d+(?:\.\d+)?)([a-z%]*)$/);
      if (m1 && m2 && m1[2] === m2[2]) return `${parseFloat(m1[1]) + (parseFloat(m2[1]) - parseFloat(m1[1])) * p}${m1[2]}`;
    }
    return p < 1 ? a : b;
  };
  class Timeline {
    constructor() { this.ops = []; this.origins = new Map(); this.objOrigins = new Map(); this._t = 0; }
    remember(target) {
      for (const el of asArr(target)) {
        if (isEl(el) && !this.origins.has(el)) this.origins.set(el, { style: el.getAttribute('style') || '', tf: el.dataset.__tf || '' });
        else if (el && typeof el === 'object' && !isEl(el) && !this.objOrigins.has(el)) this.objOrigins.set(el, { ...el });
      }
    }
    set(target, values, at = 0) { this.remember(target); this.ops.push({ kind: 'set', target, values, at: num(at, 0) }); return this; }
    fromTo(target, from, to, at = 0) { this.remember(target); this.ops.push({ kind: 'fromTo', target, from, to, at: num(at, 0) }); return this; }
    to(target, to, at = 0) { this.remember(target); this.ops.push({ kind: 'to', target, to, at: num(at, 0) }); return this; }
    from(target, from, at = 0) {
      this.remember(target);
      const cleanTo = {};
      for (const [k, v] of Object.entries(from)) {
        if (k === 'duration' || k === 'ease' || k === 'onUpdate' || k === 'stagger' || k === 'immediateRender') cleanTo[k] = v;
        else {
          const items = asArr(target);
          cleanTo[k] = items[0] ? (isEl(items[0]) ? get(items[0], k) : items[0][k]) : v;
        }
      }
      this.ops.push({ kind: 'fromTo', target, from, to: cleanTo, at: num(at, 0) });
      return this;
    }
    time() { return this._t; }
    pause() { return this; }
    clear() { this.ops = []; this.origins.clear(); this.objOrigins.clear(); return this; }
    kill() { return this; }
    seek(t) {
      this._t = num(t, 0);
      for (const [el, orig] of this.origins) {
        if (orig.style) el.setAttribute('style', orig.style); else el.removeAttribute('style');
        if (orig.tf) el.dataset.__tf = orig.tf; else delete el.dataset.__tf;
      }
      for (const [obj, snap] of this.objOrigins) Object.assign(obj, snap);
      const ordered = this.ops.map((op, i) => ({ op, i })).sort((a, b) => a.op.at - b.op.at || a.i - b.i);
      for (const { op } of ordered) {
        const items = asArr(op.target);
        const stag = op.to ? num(op.to.stagger, 0) : 0;
        items.forEach((item, idx) => {
          const itemAt = op.at + idx * stag;
          if (this._t < itemAt) return;
          if (op.kind === 'set') {
            for (const [k, v] of Object.entries(op.values)) {
              if (isEl(item)) put(item, k, v); else item[k] = v;
            }
            return;
          }
          const dur = num(op.to.duration, 0);
          const rawP = dur > 0 ? Math.max(0, Math.min(1, (this._t - itemAt) / dur)) : 1;
          const p = easeFn(op.to.ease, rawP);
          for (const [k, v] of Object.entries(op.to)) {
            if (k === 'duration' || k === 'ease' || k === 'onUpdate' || k === 'stagger' || k === 'immediateRender') continue;
            const startVal = op.kind === 'fromTo' ? op.from[k] : (isEl(item) ? get(item, k) : item[k]);
            if (isEl(item)) put(item, k, mix(startVal, v, p)); else item[k] = mix(startVal, v, p);
          }
          if (typeof op.to.onUpdate === 'function') op.to.onUpdate();
        });
      }
      return this;
    }
  }
  window.gsap = {
    timeline: () => new Timeline(),
    set: (target, values) => {
      for (const item of asArr(target)) {
        for (const [k, v] of Object.entries(values)) {
          if (isEl(item)) put(item, k, v); else item[k] = v;
        }
      }
    },
  };
})();
"""


def parse_region_arg(raw: str) -> dict[str, int]:
    parts = [p.strip() for p in raw.split(',')]
    if len(parts) != 4:
        raise ValueError(f'--region expects x,y,w,h (got {raw!r})')
    try:
        x, y, w, h = (int(p) for p in parts)
    except ValueError as exc:
        raise ValueError(f'--region values must be integers (got {raw!r})') from exc
    if x < 0 or y < 0 or w <= 0 or h <= 0:
        raise ValueError(f'--region must satisfy x>=0, y>=0, w>0, h>0 (got {raw!r})')
    return {'x': x, 'y': y, 'width': w, 'height': h}


def parse_args() -> argparse.Namespace:
    parser = cli.JsonArgumentParser(
        TOOL_NAME,
        description='Search topic-to-video modules or render offline transition preview strips.',
    )
    sub = parser.add_subparsers(
        dest='command',
        required=True,
        parser_class=partial(cli.JsonArgumentParser, TOOL_NAME),
    )

    search_p = sub.add_parser('search', help='Search modules/ across layers by keyword or code availability.')
    search_p.add_argument('--modules-dir', default=str(DEFAULT_MODULES_DIR), help='Path to modules/ directory.')
    search_p.add_argument('--layer', '--kind', choices=LAYERS, default=None, help='Filter to a single module layer.')
    search_p.add_argument('--query', default=None, help='Natural-language query (weighted OR matching).')
    search_p.add_argument('--has-code', action='store_true', help='Only return modules with executable .mjs code.')

    prev_p = sub.add_parser('preview-transition', help='Render a multi-frame PNG preview strip for a transition.')
    prev_p.add_argument('name', help='Transition directory name under modules/transitions/ (e.g. moving-bands).')
    prev_p.add_argument('--output', required=True, help='Output PNG path for the preview strip.')
    prev_p.add_argument('--modules-dir', default=str(DEFAULT_MODULES_DIR), help='Path to modules/ directory.')
    prev_p.add_argument('--region', default=None, help='Optional scoped region as x,y,w,h.')
    prev_p.add_argument('--steps', type=int, default=6, help='Number of sampled frames across the transition (default 6).')
    prev_p.add_argument('--cell-width', type=int, default=480, help='Cell width in pixels (default 480).')
    prev_p.add_argument('--chrome-path', default=None, help='Optional explicit Chrome binary path.')

    for name in ('build', 'verify', 'shortlist', 'resolve', 'render-preview'):
        p = sub.add_parser(name)
        p.add_argument('--modules-dir', default=str(DEFAULT_MODULES_DIR))
        p.add_argument('--index')
        if name in ('shortlist', 'resolve', 'render-preview'):
            p.add_argument('--kind', choices=KINDS)
        if name == 'resolve':
            p.add_argument('--ids', required=True)
            p.add_argument('--section')
        if name == 'render-preview':
            p.add_argument('name')
            p.add_argument('--output', required=True)
            p.add_argument('--duration', type=float, default=3.0)
            p.add_argument('--fps', type=int, default=30)
            p.add_argument('--size', default='1920x1080')
            p.add_argument('--region')
            p.add_argument('--chrome-path')
        if name == 'shortlist':
            p.add_argument('--context')
            p.add_argument('--energy')
            p.add_argument('--scope')
            p.add_argument('--limit', type=int, default=25)
            p.add_argument('--compact', action='store_true')
            p.add_argument('--include-planned', action='store_true')
    search_p.add_argument('--index')
    search_p.add_argument('--context')
    search_p.add_argument('--scope')
    search_p.add_argument('--energy')
    search_p.add_argument('--runtime')
    search_p.add_argument('--limit', type=int, default=1000)
    search_p.add_argument('--compact', action='store_true')
    search_p.add_argument('--include-planned', action='store_true')
    args = parser.parse_args()
    if args.command == 'preview-transition':
        if not 2 <= args.steps <= 12:
            parser.error('--steps must be between 2 and 12')
        if not 160 <= args.cell_width <= 960:
            parser.error('--cell-width must be between 160 and 960')
        if args.region is not None:
            try:
                args.parsed_region = parse_region_arg(args.region)
            except ValueError as exc:
                parser.error(str(exc))
        else:
            args.parsed_region = None
    return args


def _clean_md_inline(text: str) -> str:
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'[`*_>#]', '', text)
    return re.sub(r'\s+', ' ', text).strip()


def _parse_markdown_meta(path: Path) -> tuple[str, str, str]:
    raw = path.read_text(encoding='utf-8')
    title = path.stem
    summary = ''
    lines = raw.splitlines()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('# '):
            title = _clean_md_inline(stripped[2:])
            break
    para_lines: list[str] = []
    in_code = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if not stripped:
            if para_lines:
                break
            continue
        if stripped.startswith('#') or stripped.startswith('|') or stripped.startswith('---'):
            if para_lines:
                break
            continue
        para_lines.append(stripped)
    if para_lines:
        summary = _clean_md_inline(' '.join(para_lines))
        if len(summary) > 140:
            summary = summary[:137] + '...'
    return title, summary, raw


def _rel(path: Path, base: Path) -> str:
    return path.relative_to(base).as_posix()


def collect_catalog(modules_dir: Path) -> list[dict[str, Any]]:
    if not modules_dir.is_dir():
        raise FileNotFoundError(f'modules directory not found: {modules_dir}')
    items: list[dict[str, Any]] = []

    def add_item(
        *,
        layer: str,
        item_id: str,
        doc_path: Path | None,
        code_files: list[Path],
        extra_files: list[Path] | None = None,
        fallback_summary: str = '',
    ) -> None:
        if doc_path and doc_path.is_file():
            title, summary, raw = _parse_markdown_meta(doc_path)
            doc_rel: str | None = _rel(doc_path, modules_dir)
        else:
            title, summary, raw = item_id, fallback_summary, ''
            doc_rel = None
        all_files = sorted(
            {_rel(p, modules_dir) for p in [*code_files, *(extra_files or [])] if p.is_file()}
        )
        items.append(
            {
                'id': item_id,
                'layer': layer,
                'title': title,
                'summary': summary or fallback_summary,
                'doc': doc_rel,
                'has_code': any(f.endswith('.mjs') for f in all_files),
                'files': all_files,
            }
        )

    # 1. designs
    designs_dir = modules_dir / 'designs'
    if designs_dir.is_dir():
        for entry in sorted(designs_dir.iterdir()):
            if entry.is_dir():
                doc = entry / f'{entry.name}.md'
                if doc.is_file():
                    add_item(layer='designs', item_id=entry.name, doc_path=doc, code_files=[])

    # 2. layouts
    layouts_dir = modules_dir / 'layouts'
    if layouts_dir.is_dir():
        for jpath in sorted(layouts_dir.glob('*.json')):
            md_path = next((layouts_dir / n for n in _layout_doc_candidates(jpath.stem) if (layouts_dir / n).is_file()), layouts_dir / f'{jpath.stem}.md')
            canvas_note = ''
            try:
                cfg = json.loads(jpath.read_text(encoding='utf-8'))
                canvas = cfg.get('canvas') or {}
                if canvas.get('width') and canvas.get('height'):
                    canvas_note = f'画布 {canvas["width"]}×{canvas["height"]} 布局预设'
            except (UnicodeDecodeError, json.JSONDecodeError):
                pass
            add_item(
                layer='layouts',
                item_id=jpath.stem,
                doc_path=md_path if md_path.is_file() else None,
                code_files=[],
                extra_files=[jpath],
                fallback_summary=canvas_note,
            )

    # 3. widgets
    widgets_dir = modules_dir / 'widgets'
    if widgets_dir.is_dir():
        for entry in sorted(widgets_dir.iterdir()):
            if entry.is_dir():
                doc = entry / f'{entry.name}.md'
                code = sorted([*entry.glob('*.mjs'), *entry.glob('*.html')])
                if doc.is_file() or code:
                    add_item(layer='widgets', item_id=entry.name, doc_path=doc, code_files=code)

    for layer in ('transitions', 'effects'):
        directory = modules_dir / layer
        if directory.is_dir():
            for entry in sorted(directory.iterdir()):
                if not entry.is_dir() or entry.name == 'shared':
                    continue
                doc = entry / f'{entry.name}.md'
                code = sorted([*entry.glob('*.mjs'), *entry.glob('*.html'), *entry.glob('*.json')])
                if doc.is_file():
                    add_item(layer=layer, item_id=entry.name, doc_path=doc, code_files=code)

    return items


def _preview_payload(name: str, region: dict[str, int] | None) -> tuple[dict[str, Any], Any, float, float]:
    """返回 (params, data, t_start, t_end) 用于预览渲染。"""
    base: dict[str, Any] = {'width': 1920, 'height': 1080}
    if region is not None:
        base['region'] = region
    if name == 'tile-wipe':
        return ({**base, 'cols': 6, 'rows': 4}, [{'at': 1.0, 'label': '01', 'title': '核心机制', 'emphasis': '01', 'meta': '预览'}], 0.2, 2.0)
    if name == 'page-slide-over':
        return ({**base, 'at': 0.2, 'duration': 0.4}, {'incoming': {'html': '<div style="width:100%;height:100%;display:grid;place-items:center;background:#e2e8f0;color:#0f172a;font:700 56px sans-serif;">新页面</div>'}}, 0.0, 0.7)
    if name == 'crossfade':
        return ({**base, 'at': 0.2, 'duration': 0.5}, {'from': {'html': '<div style="width:100%;height:100%;background:#172554;color:white;font:96px sans-serif">旧画面</div>'}, 'to': {'html': '<div style="width:100%;height:100%;background:#f97316;color:black;font:96px sans-serif">新画面</div>'}}, 0.0, 0.85)
    if name == 'title-morph':
        return ({**base, 'at': 0.2, 'duration': 0.6}, {'kicker': '02 / 章节', 'title': '标题入栏预览', 'subtitle': '副标题', 'bodyHtml': '<p>正文区内容</p>'}, 0.0, 0.95)
    if name == 'grid-layer-reveal':
        return ({**base, 'at': 0.3}, {'oldTitle': '概览结论', 'nextLabel': '工程层', 'nextTitle': '细节机制展开', 'carry': '主路径线索'}, 0.0, 1.3)
    if name == 'content-dissolve':
        return ({**base, 'at': 0.2, 'fadeOut': 0.3, 'fadeIn': 0.35}, {'oldTitle': '旧内容区', 'newTitle': '新内容区', 'preserve': '常驻章标'}, 0.0, 0.95)
    if name == 'chapter-card':
        return ({**base, 'at': 0.2, 'duration': 1.0}, {'fromChapter': '01', 'toChapter': '02', 'toTitle': '下一章实测', 'fromMedia': {'label': 'Case A'}, 'toMedia': {'label': 'Case B'}}, 0.0, 1.35)
    if name == 'demo-review-dock':
        return ({**base, 'at': 0.2, 'duration': 0.65}, {'demo': {'label': '实机窗口'}, 'score': {'label': '综合评分', 'value': '9.2 / 10', 'notes': ['布局稳定']}, 'ranking': [{'name': 'A', 'score': 92}, {'name': 'B', 'score': 86}]}, 0.0, 1.0)
    if name == 'recap-gallery':
        return ({**base, 'at': 0.2, 'duration': 1.0}, {'items': [{'label': '一', 'caption': '排版'}, {'label': '二', 'caption': '交互'}, {'label': '三', 'caption': '速度'}, {'label': '四', 'caption': '边界'}], 'summary': '阶段汇总'}, 0.0, 1.35)
    if name == 'moving-bands':
        return ({**base, 'at': 0.2, 'duration': 0.55, 'bands': 4, 'order': [0.4, 0, 0.3, 1]}, {'oldTitle': '旧对比榜单', 'oldBody': '四条水平带错峰滑出', 'newTitle': '新拆解视图', 'newBody': '底层新画面静稳揭露'}, 0.0, 0.9)
    if name == 'seam-open':
        return ({**base, 'at': 0.2, 'duration': 0.50, 'pivot': 0.5, 'axis': 'x'}, {'oldTitle': '系统总览', 'oldBody': '沿中缝先微张再向两侧推开', 'newTitle': '核心机制特写', 'newBody': '居中焦点无缝落稳'}, 0.0, 0.85)
    return ({**base, 'at': 0.2, 'duration': 0.6}, {
        'from': {'html': '<div style="width:100%;height:100%;display:grid;place-items:center;background:#172554;color:#f8fafc;font:700 72px sans-serif;">旧画面 · BEFORE</div>'},
        'to': {'html': '<div style="width:100%;height:100%;display:grid;place-items:center;background:#f97316;color:#111827;font:700 72px sans-serif;">新画面 · AFTER</div>'},
        'oldTitle': '旧画面', 'newTitle': '新画面',
    }, 0.0, 0.95)


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def _build_preview_sheet(frames: list[tuple[float, bytes]], cell_width: int) -> Image.Image:
    decoded = [(t, Image.open(BytesIO(png)).convert('RGB')) for t, png in frames]
    src_w, src_h = decoded[0][1].size
    cell_h = max(2, round(cell_width * src_h / src_w))
    bar_h = 28
    cols = min(3, len(decoded))
    rows = math.ceil(len(decoded) / cols)
    gap = 6

    sheet_w = cols * cell_width + (cols + 1) * gap
    sheet_h = rows * (cell_h + bar_h) + (rows + 1) * gap
    sheet = Image.new('RGB', (sheet_w, sheet_h), (24, 28, 36))
    draw = ImageDraw.Draw(sheet)

    for idx, (t, img) in enumerate(decoded):
        r, c = divmod(idx, cols)
        x0 = gap + c * (cell_width + gap)
        y0 = gap + r * (cell_h + bar_h + gap)
        resized = img.resize((cell_width, cell_h), Image.Resampling.LANCZOS)
        sheet.paste(resized, (x0, y0 + bar_h))
        draw.rectangle([x0, y0, x0 + cell_width, y0 + bar_h], fill=(15, 23, 42))
        draw.text((x0 + 10, y0 + 7), f'#{idx + 1}  t = {t:.2f}s', fill=(241, 245, 249))
    return sheet


def run_preview_transition(args: argparse.Namespace) -> dict[str, Any]:
    modules_dir = Path(args.modules_dir).expanduser().resolve()
    tr_root = modules_dir / 'transitions'
    tr_dir = tr_root / args.name
    if args.name == 'shared' or not tr_dir.is_dir():
        available = sorted(
            p.name for p in tr_root.iterdir()
            if p.is_dir() and p.name != 'shared'
        ) if tr_root.is_dir() else []
        raise FileNotFoundError(
            f'transition {args.name!r} not found under {tr_root}; available: {", ".join(available)}'
        )
    doc_path = tr_dir / f'{args.name}.md'
    metadata = frontmatter(doc_path.read_text()) if doc_path.exists() else {}
    if metadata.get('runtime', 'module') != 'module':
        raise ValueError(f'{doc_path}: runtime is recipe, not module; implementation has not been solidified')
    if not (tr_dir / f'{args.name}.html').is_file() or not (tr_dir / f'{args.name}.mjs').is_file():
        raise ValueError(f'{tr_dir / (args.name + ".md")}: runtime is recipe, not module; no solidified .html/.mjs implementation')

    params, data, t_start, t_end = _preview_payload(args.name, args.parsed_region)
    times = [
        round(t_start + (t_end - t_start) * i / (args.steps - 1), 3)
        for i in range(args.steps)
    ]

    output_path = Path(args.output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix='t2v_tr_preview_') as tmp:
        stage = Path(tmp)
        shutil.copytree(tr_root, stage / 'transitions')
        html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <style>
    :root {{
      --c-canvas: #faf8f4; --c-card: #ffffff; --c-surface: #f1ede5;
      --c-border: #d7d0c4; --c-ink: #1a1918; --c-ink2: #4a4845;
      --c-muted: #76736e; --c-focus: #2563eb; --c-focus-tint: rgba(37, 99, 235, 0.14);
      --c-chrome: #1e2430; --c-chrome-ink: #f8fafc;
      --c-tile0: #2563eb; --c-tile1: #1d4ed8; --c-tile2: #3b82f6; --c-tile3: #60a5fa; --c-tile4: #1e3a8a;
      --font-sans: sans-serif; --font-mono: monospace;
    }}
    html, body {{ margin: 0; padding: 0; width: 1920px; height: 1080px; overflow: hidden; background: var(--c-canvas); font-family: var(--font-sans); }}
    #host {{ position: relative; width: 1920px; height: 1080px; }}
  </style>
  <script>{GSAP_PREVIEW_SHIM}</script>
</head>
<body><div id="host"></div></body>
</html>"""
        (stage / 'index.html').write_text(html, encoding='utf-8')

        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(_QuietHandler, directory=str(stage)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        captured: list[tuple[float, bytes]] = []
        try:
            url = f'http://127.0.0.1:{server.server_port}/index.html'
            with chrome_cdp.launch_isolated(chrome_path=args.chrome_path) as session:
                page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
                page.goto(url, wait_until='domcontentloaded', timeout=30000)
                page.evaluate(
                    """async ({ name, params, data, dur }) => {
                      const host = document.getElementById('host');
                      const htmlText = await (await fetch(`./transitions/${name}/${name}.html`)).text();
                      const mod = await import(`./transitions/${name}/${name}.mjs`);
                      const doc = new DOMParser().parseFromString(htmlText, 'text/html');
                      const wrap = document.createElement('div');
                      wrap.style.cssText = 'position:absolute;inset:0;';
                      wrap.appendChild(doc.querySelector('template').content.cloneNode(true));
                      host.appendChild(wrap);
                      const root = wrap.querySelector('#root') || wrap.firstElementChild;
                      const inst = mod.init(root, { params, data, duration: dur, gsap: window.gsap });
                      if (inst.ready) await inst.ready;
                      window.__previewInst = inst;
                    }""",
                    {'name': args.name, 'params': params, 'data': data, 'dur': t_end + 0.5},
                )
                for t in times:
                    page.evaluate(
                        """(t) => {
                          const inst = window.__previewInst;
                          inst.timeline.seek(t, false);
                          if (typeof inst.seek === 'function') inst.seek(t);
                        }""",
                        t,
                    )
                    captured.append((t, page.screenshot(type='png')))
        finally:
            server.shutdown()
            server.server_close()

    sheet = _build_preview_sheet(captured, args.cell_width)
    sheet.save(output_path, format='PNG')
    log(f'wrote transition preview strip for {args.name} -> {output_path}')
    return {
        'success': True,
        'transition': args.name,
        'output': str(output_path),
        'steps': len(times),
        'times_s': times,
        'region': args.parsed_region,
        'size': {'width': sheet.width, 'height': sheet.height},
    }


CATALOG_VERSION = 2


def _scalar(value):
    value = value.strip()
    if (value.startswith('[') and value.endswith(']')) or (value.startswith('{') and value.endswith('}')):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            if value.startswith('[') and value.endswith(']'):
                return [_scalar(x) for x in value[1:-1].split(',') if x.strip()]
            raise
    if value in ('true', 'false'):
        return value == 'true'
    if value[:1] in ('"', "'"):
        return ast.literal_eval(value)
    return value.split(' #', 1)[0].strip()


def frontmatter(raw):
    """Parse the deliberately small YAML metadata subset, including nested case lists.

    Unsupported YAML is rejected instead of silently compiling incorrect metadata.
    """
    if not raw.startswith('---\n'):
        return {}
    lines = raw.split('---', 2)[1].splitlines()
    tokens = [(len(s) - len(s.lstrip()), s.strip()) for s in lines if s.strip() and not s.lstrip().startswith('#')]

    def block(pos, indent):
        seq = tokens[pos][1].startswith('- ')
        out = [] if seq else {}
        while pos < len(tokens) and tokens[pos][0] == indent:
            text = tokens[pos][1]
            pos += 1
            if seq:
                text = text[2:]
                if ': ' not in text and not text.endswith(':'):
                    out.append(_scalar(text))
                    continue
                entry = {}
                key, value = text.split(':', 1)
                entry[key] = _scalar(value) if value.strip() else []
                if pos < len(tokens) and tokens[pos][0] > indent:
                    rest, pos = block(pos, tokens[pos][0])
                    entry.update(rest)
                out.append(entry)
            else:
                key, value = text.split(':', 1)
                if not value.strip() and pos < len(tokens) and tokens[pos][0] > indent:
                    out[key], pos = block(pos, tokens[pos][0])
                elif value.strip() in ('>', '|', '>-', '|-'):
                    parts = []
                    while pos < len(tokens) and tokens[pos][0] > indent:
                        parts.append(tokens[pos][1]); pos += 1
                    out[key] = ' '.join(parts)
                else:
                    out[key] = _scalar(value) if value.strip() else []
        return out, pos
    return block(0, tokens[0][0])[0] if tokens else {}


def _list(value):
    return value if isinstance(value, list) else [value] if value else []


# Transitional routing metadata for existing V1 docs, never harvested from negative
# examples or source transcripts. V2 frontmatter cases override these defaults.
ROUTES = {
    'focus-callout': ('看表格右下角的单位 局部目标框 原图标注', ['real_screenshot', 'target_box'], '没有原图'),
    'chart-build': ('从第一季度看到第四季度 同口径实测值 趋势 折线 柱状图 K线 candlestick', ['comparable_values'], '只有表格截图 核对原文 无数据'),
    'tracked-scroll': ('从第一季度看到第四季度 核对原文 翻到下一条 长榜单 同一视口', ['readable_long_asset', 'known_stops'], '只看一个角落'),
    'flow-path': ('任务失败后重试 步骤流程 回路', [], '必须人工审批'),
    'tile-wipe': ('章节切换 章间擦除', [], '同一张架构图 相邻深讲'),
    'page-slide-over': ('整页切换 新页面', [], '长榜单 同一视口 翻到下一条'),
    'seam-open': ('中缝展开 深入机制', [], ''),
}


def compile_catalog(root):
    root = Path(root)
    seed_path = root / 'legacy-cases-seed.json'
    seed = json.loads(seed_path.read_text()) if seed_path.exists() else {}
    docs = []
    for kind in KINDS:
        for path in sorted((root / kind).rglob('*.md')):
            if 'shared' in path.relative_to(root).parts or 'reference' in path.relative_to(root).parts:
                continue
            raw = path.read_text(encoding='utf-8')
            meta = frontmatter(raw)
            if meta.get('id'):
                docs.append((kind, path, raw, meta))
    # Legacy temporary directories remain supported, but never mix their body into an index.
    if not docs:
        return [{k: v for k, v in i.items() if not k.startswith('_')} for i in collect_catalog(root)]
    items = []
    for kind, path, raw, meta in docs:
        ident = meta['id']
        files = sorted(p.relative_to(root).as_posix() for p in path.parent.glob('*')
                       if p.is_file() and p.suffix in ('.html', '.mjs', '.json') and
                       (p.stem == ident or kind in ('designs', 'layouts')))
        if kind == 'layouts' and (root / kind / f'{ident}.json').exists():
            files = [f'{kind}/{ident}.json']
        runtime = meta.get('runtime', 'recipe')
        runtime = 'recipe' if runtime == 'document' else runtime
        aliases = _list(meta.get('aliases')) + seed.get('naming', {}).get(ident, [])
        aliases += [a for a, target in seed.get('layout_aliases', {}).items() if target == ident]
        cases = meta.get('cases') or []
        if not cases and ident in ROUTES:
            when, requires, avoid = ROUTES[ident]
            cases = [dict(when=when, task=when, requires=requires, avoid=avoid)]
        def _norm_case(c):
            merged = {**{k: '' for k in ('when', 'task', 'avoid')}, 'requires': [], 'aliases': [], 'sources': [], **c}
            for k in ('when', 'task', 'avoid'):
                if isinstance(merged[k], list):
                    merged[k] = '，'.join(str(x) for x in merged[k])
                else:
                    merged[k] = str(merged[k])
            for k in ('requires', 'aliases', 'sources'):
                merged[k] = [str(x) for x in _list(merged[k])]
            return merged
        cases = [_norm_case(c) for c in cases]
        helpers = [Path(h).name if h.startswith(('../shared/', 'shared/', 'effects/shared/')) else h for h in _list(meta.get('helpers'))]
        energy = [{'medium': 'moderate', 'low': 'calm'}.get(e, e) for e in _list(meta.get('energy', 'moderate'))]
        items.append(dict(id=ident, kind=kind, layer=kind, scope=meta.get('scope', meta.get('family') if kind == 'transitions' else 'block'),
                          status=meta.get('status', 'ready'), runtime=runtime, energy=energy,
                          helpers=helpers, tags=_list(meta.get('tags')), aliases=sorted(set(aliases)),
                          summary=str(meta.get('summary', ident))[:200], doc=path.relative_to(root).as_posix(),
                          files=files, has_code=any(f.endswith('.mjs') for f in files), cases=cases,
                          **({'orientation': meta['orientation']} if 'orientation' in meta else {})))
    for old in collect_catalog(root):
        kind = old['layer']
        if any(i['kind'] == kind and i['id'] == old['id'] for i in items):
            continue
        aliases = [a for a, target in seed.get('layout_aliases', {}).items() if target == old['id']]
        items.append(dict(id=old['id'], kind=kind, layer=kind, scope='block', status='ready',
                          runtime='preset' if kind in ('designs', 'layouts') else 'module' if old['has_code'] else 'recipe',
                          energy=['calm', 'moderate', 'high'], helpers=[], tags=[], aliases=aliases,
                          summary=old['summary'], doc=old['doc'], files=old['files'], has_code=old['has_code'], cases=[]))
    # Portrait presets intentionally share one document; preserve each preset identity.
    for p in sorted((root / 'layouts').glob('*.json')):
        if any(i['kind'] == 'layouts' and i['id'] == p.stem for i in items):
            continue
        candidate = next((root / 'layouts' / n for n in _layout_doc_candidates(p.stem) if (root / 'layouts' / n).exists()), None)
        if candidate:
            source = next((i for i in items if i['doc'] == candidate.relative_to(root).as_posix()), None)
            if source:
                items.append({**source, 'id': p.stem, 'files': [p.relative_to(root).as_posix()]})
    return sorted(items, key=lambda i: (i.get('kind', i.get('layer')), i['id']))


def _inventory(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for kind in KINDS for p in sorted((root / kind).rglob('*')) if p.is_file()} | {
                p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [root / 'legacy-cases-seed.json'] if p.exists()}


def load_index(args):
    path = Path(args.index) if args.index else Path(args.modules_dir) / 'catalog.json'
    if not path.exists():
        raise ValueError(f'catalog index missing: {path}; run build')
    data = json.loads(path.read_text(encoding='utf-8'))
    if data.get('version') != CATALOG_VERSION:
        raise ValueError('catalog version mismatch; run build')
    return data


def maintain(args):
    root = Path(args.modules_dir).resolve()
    path = Path(args.index) if args.index else root / 'catalog.json'
    if args.command == 'build':
        seed_file = root / 'legacy-cases-seed.json'
        seed = json.loads(seed_file.read_text()) if seed_file.exists() else {}
        data = dict(version=CATALOG_VERSION, items=compile_catalog(root), inventory=_inventory(root),
                    routing_notes=seed.get('routing_notes', []), naming=seed.get('naming', {}))
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    else:
        data = load_index(args)
        if data.get('inventory') != _inventory(root) or data['items'] != compile_catalog(root):
            raise ValueError('catalog differs from modules file tree or metadata; run build')
    seen = set()
    for item in data['items']:
        key = (item['kind'], item['id'])
        if key in seen:
            raise ValueError(f'duplicate module: {key}')
        seen.add(key)
        if item['status'] not in ('planned', 'ready', 'verified') or item['runtime'] not in ('preset', 'recipe', 'module', 'shader') or not set(item['energy']) <= {'calm', 'moderate', 'high'}:
            raise ValueError(f'{key}: invalid metadata enum')
        for name in [item['doc'], *item['files']]:
            safe_path(root, name)
        for helper in item['helpers']:
            resolve_helper_path(root, item['kind'], helper)
        if item['runtime'] == 'module' and not all(any(f.endswith(ext) for f in item['files']) for ext in ('.html', '.mjs')):
            raise ValueError(f'{key}: module requires .html + .mjs')
        for case in item['cases']:
            if not all(isinstance(case[k], str) for k in ('when', 'task', 'avoid')) or not all(isinstance(case[k], list) and all(isinstance(s, str) for s in case[k]) for k in ('requires', 'aliases', 'sources')):
                raise ValueError(f'{key}: malformed cases')
    return dict(success=True, count=len(data['items']), index=str(path))


def safe_path(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f'invalid module file: {name}')
    return path


def resolve_helper_path(root, kind, helper):
    base = helper if helper.endswith('.mjs') else helper + '.mjs'
    candidates = [f'{kind}/shared/{base}', f'effects/shared/{base}', f'transitions/shared/{base}']
    for rel in candidates:
        path = (root / rel).resolve()
        if path.is_relative_to(root.resolve()) and path.is_file():
            return rel, path
    raise ValueError(f'invalid helper file: {helper}')


def normalize(text):
    text = unicodedata.normalize('NFKC', str(text)).lower()
    text = re.sub(r'(?<=[\u3400-\u9fffk])\s+(?=[\u3400-\u9fff])', '', text)
    return text.replace('candlestick', 'k线')


def terms(text):
    text = normalize(text)
    result = set(re.findall(r'[a-z0-9][a-z0-9_-]+', text))
    if 'k线' in text:
        result.add('k线')
    for run in re.findall(r'[\u3400-\u9fff]+', text):
        result.update(run[i:i+2] for i in range(len(run)-1))
    return result - {'科技', '开场', '数字', '只有', '没有', '一个'}


def query_catalog(args):
    root = Path(args.modules_dir)
    if args.command == 'search' and not args.index and not (root / 'catalog.json').exists() and root.resolve() != DEFAULT_MODULES_DIR:
        items = collect_catalog(root)
        items = [{**i, 'kind': i['layer'], 'status': 'ready', 'energy': ['moderate'], 'scope': 'block', 'cases': [], 'aliases': [], 'tags': [], 'runtime': 'recipe'} for i in items]
    else:
        items = load_index(args)['items']
    context = json.loads(Path(args.context).read_text()) if args.context else None
    available = set((context or {}).get('available_requires', []))
    if (context or {}).get('has_real_media'):
        available.update(['real_media', 'real_screenshot'])
    kind = getattr(args, 'kind', None) or getattr(args, 'layer', None)
    query = normalize(getattr(args, 'query', '') or '')
    tokens = terms(query)
    ranked = []
    for item in items:
        if kind and item['kind'] != kind or item['status'] == 'planned' and not args.include_planned:
            continue
        if item['id'] in (context or {}).get('exclude_ids', []):
            continue
        if getattr(args, 'has_code', False) and not item['has_code']:
            continue
        if getattr(args, 'runtime', None) and item['runtime'] != args.runtime:
            continue
        scope = args.scope or (context or {}).get('scope')
        energy = args.energy or (context or {}).get('energy')
        if scope and item['scope'] not in _list(scope) or energy and not set(_list(energy)).intersection(item['energy']):
            continue
        orientation = (context or {}).get('orientation')
        if orientation and item.get('orientation') and orientation not in _list(item['orientation']):
            continue
        cases = [c for c in item['cases'] if (not c['requires'] or set(c['requires']) <= available)]
        if item['cases'] and not cases and (context is not None or args.command == 'shortlist'):
            continue
        active_cases = cases if context is not None or args.command == 'shortlist' else item['cases']
        score = 0
        if query:
            if not tokens:
                continue
            # Avoid fields never contribute positive terms. Match a meaningful phrase,
            # not isolated common words shared by many unrelated viewing tasks.
            if any(any(normalize(p) in query for p in re.split(r'[，,。；;\s]+', c['avoid']) if len(p) >= 2) for c in active_cases):
                continue
            fields = [(item['id'], 12), (' '.join(item.get('aliases', [])), 12), (' '.join(item.get('tags', [])), 8), (item['summary'], 1)]
            fields += [(' '.join(str(c.get(k, '')) for k in ('when', 'task', 'aliases')), 6) for c in active_cases]
            for text, weight in fields:
                score += weight * len(tokens & terms(text)) / (1 + len(terms(text)) / 40)
                if normalize(text) and normalize(text) in query:
                    score += weight * 3
            if query in [normalize(item['id']), *[normalize(a) for a in item.get('aliases', [])]]:
                score += 100
            if score < 2:
                continue
        ranked.append((score, {**item, 'cases': active_cases}))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]['id']))
    public = []
    for _, item in ranked[:args.limit]:
        if args.command == 'shortlist' or args.compact or args.context:
            entry = {k: item[k] for k in ('id', 'scope', 'status', 'energy', 'summary')}
            entry['cases'] = [{k: c[k] for k in ('when', 'requires')} for c in item['cases']]
            if args.compact:
                entry['line'] = f"{item['id']} | {item['scope']} | " + ('；'.join(c['when'] for c in item['cases']) or item['summary'])[:60]
        else:
            entry = {k: v for k, v in item.items() if not k.startswith('_')}
        public.append(entry)
    return dict(success=True, count=len(public), items=public, recommended=public[0]['id'] if public else 'none')


def resolve(args):
    root = Path(args.modules_dir).resolve()
    items = load_index(args)['items']
    result, reads = [], []
    for ident in args.ids.split(','):
        exact = [i for i in items if i['id'] == ident and (not args.kind or i['kind'] == args.kind)]
        matches = exact or [i for i in items if ident in i['aliases'] and (not args.kind or i['kind'] == args.kind)]
        if len(matches) != 1:
            raise ValueError(f'unknown or ambiguous module: {ident}')
        item = matches[0]
        path = safe_path(root, item['doc'])
        reads.append(item['doc'])
        body = path.read_text(encoding='utf-8')
        if body.startswith('---'):
            body = body.split('---', 2)[2]
        sections = re.split(r'(?m)(?=^#{1,6} )', body)
        if args.section:
            anchor = normalize(args.section.lstrip('#')).replace('-', ' ')
            sections = [s for s in sections if anchor in normalize(s.split('\n')[0]).replace('-', ' ')]
            if not sections:
                raise ValueError(f'section not found: {args.section}')
        else:
            selected = [s for s in sections if re.search(r'参数|接口|结构|实现|代码|避免|边界|时间|初始化|使用|契约', s.split('\n')[0])]
            sections = selected or sections[:2]
        helpers = {}
        for helper in item['helpers']:
            rel, helper_path = resolve_helper_path(root, item['kind'], helper)
            raw = helper_path.read_text()
            reads.append(rel)
            helpers[helper] = re.findall(r'export\s+(?:async\s+)?function\s+[\w$]+\s*\([^)]*\)|export\s+(?:const|class)\s+[\w$]+', raw)
        result.append(dict(id=item['id'], content=''.join(sections), helpers=helpers))
    return dict(success=True, items=result, read_files=reads)


def render_preview(args):
    root = Path(args.modules_dir).resolve()
    if args.duration <= 0 or args.fps <= 0:
        raise ValueError('duration and fps must be positive')
    width, height = map(int, args.size.split('x'))
    if width <= 0 or height <= 0 or width % 2 or height % 2:
        raise ValueError('size must be positive even dimensions')
    matches = [p for k in ([args.kind] if args.kind else ['effects', 'transitions'])
               for p in (root / k).rglob(args.name + '.mjs') if p.with_suffix('.html').exists()]
    if len(matches) != 1:
        raise ValueError('preview requires exactly one solidified .html/.mjs module')
    module = matches[0].relative_to(root).with_suffix('').as_posix()
    is_effect = module.startswith('effects/')
    if is_effect:
        params = {'width': 1920, 'height': 1080}
        if args.region:
            params['region'] = parse_region_arg(args.region)
        data: Any = {}
        start = 0.0
        payload_end = float(args.duration)
        init_duration = float(args.duration)
        if args.name == 'flow-path':
            data = {'nodes': [{'id': 'a', 'label': 'Start', 'at': 0.1}, {'id': 'b', 'label': 'Retry', 'at': 0.5}, {'id': 'c', 'label': 'Done', 'at': 0.9}]}
        elif args.name == 'chart-build':
            data = [{'label': 'Q1', 'value': 20, 'at': 0.1}, {'label': 'Q2', 'value': 55, 'at': 0.3}, {'label': 'Q3', 'value': 90, 'at': 0.5}]
        elif args.name == 'topology-graph':
            data = {
                'layers': [{'id': 'edge', 'label': 'Gateway'}, {'id': 'core', 'label': 'Scheduler'}, {'id': 'store', 'label': 'Storage'}],
                'nodes': [
                    {'id': 'gw', 'label': 'API Gateway', 'detail': 'Auth & rate limit', 'layer': 'edge', 'at': 0.1},
                    {'id': 'sched', 'label': 'Task Scheduler', 'detail': 'Deterministic DAG', 'layer': 'core', 'at': 0.5, 'emphasis': True},
                    {'id': 'worker', 'label': 'Render Worker', 'detail': 'Isolated sandbox', 'layer': 'core', 'at': 0.8},
                    {'id': 'cas', 'label': 'Content Store', 'detail': 'Hashed assets', 'layer': 'store', 'at': 1.2},
                ],
                'links': [
                    {'from': 'gw', 'to': 'sched', 'label': 'gRPC', 'at': 0.4, 'emphasis': True},
                    {'from': 'sched', 'to': 'worker', 'at': 0.9, 'emphasis': True},
                    {'from': 'worker', 'to': 'cas', 'at': 1.3},
                ],
                'focusSequence': [{'nodeIds': ['gw', 'sched'], 'at': 0.7}, {'nodeIds': ['sched', 'worker', 'cas'], 'at': 1.6}],
            }
        elif args.name == 'focus-callout':
            svg_img = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='1200' height='800'><rect width='1200' height='800' fill='%231e293b'/><rect x='80' y='80' width='440' height='260' rx='18' fill='%23334155'/><rect x='600' y='80' width='520' height='260' rx='18' fill='%235e559e'/><rect x='80' y='410' width='1040' height='310' rx='18' fill='%230f172a'/><rect x='140' y='480' width='360' height='160' rx='14' fill='%233d7353'/><rect x='560' y='480' width='480' height='160' rx='14' fill='%23e2e8f0'/></svg>"
            params.update({'src': svg_img, 'intrinsicWidth': 1200, 'intrinsicHeight': 800, 'title': 'Architecture Focus Callout'})
            data = {
                'stops': [
                    {'crop': {'x': 0.0, 'y': 0.0, 'w': 1.0, 'h': 1.0}, 'anchor': {'x': 0.75, 'y': 0.28}, 'label': 'System Overview', 'detail': 'Full diagram before zooming into detail', 'at': 0.4},
                    {'crop': {'x': 0.4, 'y': 0.48, 'w': 0.55, 'h': 0.46}, 'anchor': {'x': 0.85, 'y': 0.68}, 'label': 'Core Routing Block', 'detail': 'Smooth zoom-in with external callout line', 'at': 1.4},
                ]
            }
    else:
        params, data, start, payload_end = _preview_payload(args.name, parse_region_arg(args.region) if args.region else None)
        init_duration = max(start + float(args.duration), payload_end)
    end = start + float(args.duration)
    raw_output = Path(args.output).expanduser().resolve()
    if raw_output.suffix.lower() != '.mp4':
        raw_output.mkdir(parents=True, exist_ok=True)
        filename = f'{args.name}.mp4' if is_effect else f'transition-{args.name}.mp4'
        output = raw_output / filename
    else:
        output = raw_output
        output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='module_mp4_') as tmp:
        stage = Path(tmp)
        shutil.copytree(root, stage / 'modules')
        (stage / 'index.html').write_text(
            '<html><head><style>:root{'
            '--c-canvas:#f3f1ec;--c-card:#fbfaf7;--c-surface:#e9e4da;--c-border:#d9d4cc;'
            '--c-ink:#25232a;--c-ink2:#58545f;--c-muted:#878290;'
            '--c-focus:#5e559e;--c-focus-tint:#ece9f4;--c-info:#3e6994;--c-warning:#94661b;--c-danger:#a4434a;'
            '--c-positive:#3d7353;--c-positive-solid:#4a8261;--c-positive-tint:#e5eee7;--c-positive-text:#2c573f;'
            '--c-highlight:#a3823f;--c-done:#4c4583;--c-chrome:#2a282f;--c-chrome-ink:#f5f3ef;'
            '--c-tile0:#e8e4dd;--c-tile1:#d9d4e6;--c-tile2:#b8b0d5;--c-tile3:#8a80bd;--c-tile4:#5e559e;'
            '--el-radius:16px;--el-border:none;--el-shadow:none;--el-rule:3px solid #25232a;'
            '--action-depth:6px;--action-radius:12px;--action-shadow-color:#25232a;'
            '--font-sans:sans-serif;--font-mono:monospace;}'
            'html,body{margin:0;background:var(--c-canvas);font-family:var(--font-sans);overflow:hidden;}'
            '#host{position:relative;width:1920px;height:1080px;transform-origin:top left;'
            'transform:scale(' + str(width/1920) + ',' + str(height/1080) + ');}</style>'
            '<script>' + GSAP_PREVIEW_SHIM + '</script></head><body><div id="host"></div></body></html>'
        )
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(_QuietHandler, directory=str(stage)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        frames = []
        try:
            with chrome_cdp.launch_isolated(chrome_path=args.chrome_path) as session:
                page = session.browser.new_page(viewport={'width': width, 'height': height})
                page.goto(f'http://127.0.0.1:{server.server_port}/index.html')
                page.evaluate('''async ({module, params, data, duration}) => {
                    const text = await (await fetch('./modules/' + module + '.html')).text();
                    const doc = new DOMParser().parseFromString(text, 'text/html');
                    const host = document.querySelector('#host');
                    host.appendChild(doc.querySelector('template').content.cloneNode(true));
                    const mod = await import('./modules/' + module + '.mjs');
                    window.inst = mod.init(host.querySelector('#root') || host.firstElementChild, {params, data, duration, gsap:window.gsap});
                    if (inst.ready) await inst.ready;
                    await document.fonts.ready;
                }''', dict(module=module, params=params, data=data, duration=init_duration))
                def capture(t):
                    page.evaluate('''async t => {
                        if(inst.timeline) inst.timeline.seek(t, false);
                        if(inst.seek) inst.seek(t);
                        void document.body.offsetHeight;
                        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                    }''', t)
                    return page.screenshot(type='png')
                count = max(3, round(float(args.duration) * args.fps))
                sample_times = [round(start + i / float(args.fps), 6) for i in range(count)]
                for i, t in enumerate(sample_times):
                    png = capture(t)
                    (stage / f'{i:05d}.png').write_bytes(png)
                    frames.append(Image.open(BytesIO(png)).convert('RGB'))
                mid_t = start + min(float(args.duration), max(0.1, payload_end - start)) / 2.0
                forward = capture(mid_t)
                capture(sample_times[-1]); capture(sample_times[0])
                backward = capture(mid_t)
                diff_img = ImageChops.difference(Image.open(BytesIO(forward)), Image.open(BytesIO(backward)))
                deterministic = max((hi for _, hi in ImageStat.Stat(diff_img).extrema), default=0) <= 6 and sum(ImageStat.Stat(diff_img).mean) < 0.01
        finally:
            server.shutdown(); server.server_close()
        deltas = [sum(ImageStat.Stat(ImageChops.difference(a,b)).mean) for a,b in zip(frames, frames[1:])]
        non_static = max(deltas) > 0.1
        non_blank = any(sum(ImageStat.Stat(f).stddev) > 1 for f in frames)
        if not (deterministic and non_static and non_blank):
            raise ValueError(f'preview validation failed: deterministic={deterministic}, non_static={non_static}, non_blank={non_blank}')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(args.fps), '-i', str(stage / '%05d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(output)], check=True, capture_output=True)
    probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams', '-of', 'json', str(output)], check=True, capture_output=True, text=True).stdout)
    stream = probe['streams'][0]
    rate = stream['r_frame_rate'].split('/')
    valid = (output.stat().st_size > 0 and stream['codec_name'] == 'h264' and stream['pix_fmt'] == 'yuv420p' and stream['width'] == width and stream['height'] == height and abs(float(rate[0])/float(rate[1])-args.fps) < .01 and abs(float(stream['duration'])-count/args.fps) < .1)
    if not valid:
        raise ValueError('ffprobe validation failed')
    return dict(success=True, output=str(output), deterministic=deterministic, non_static=non_static, non_blank=non_blank, ffprobe_valid=valid, init_duration=init_duration, sample_times_s=sample_times, video=stream, frame_differences=deltas)


def main() -> int:
    args = parse_args()
    if args.command == 'search':
        cli.print_json(query_catalog(args))
        return 0
    if args.command == 'preview-transition':
        cli.print_json(run_preview_transition(args))
        return 0
    if args.command in ('build', 'verify'):
        result = maintain(args)
    elif args.command == 'shortlist':
        result = query_catalog(args)
    elif args.command == 'resolve':
        result = resolve(args)
    elif args.command == 'render-preview':
        result = render_preview(args)
    else:
        raise ValueError(f'unsupported command: {args.command}')
    cli.print_json(result)
    return 0


if __name__ == '__main__':
    raise SystemExit(cli.run(main, TOOL_NAME))
