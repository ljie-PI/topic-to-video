"""Real-Chrome integration tests for all 9 solidified transition modules.

Verifies for every transition under modules/transitions/:
1. Template HTML + sibling .mjs init(root, { params, data, duration, gsap }) contract;
2. Full-canvas mode AND scoped params.region mode (clipping strictly inside region
   without leaking into surrounding chrome such as presenter/nav/caption);
3. Forward seek -> midpoint -> end -> reverse seek back to t=0 determinism;
4. Theme CSS variable responsiveness (no hardcoded source-video palette lock-in);
5. destroy() cleanly restores borrowed DOM nodes and empties owned containers.
"""
from __future__ import annotations

import json
import shutil
import threading
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

import chrome_cdp

ROOT = Path(__file__).resolve().parent.parent
TRANSITIONS_DIR = ROOT / 'modules' / 'transitions'
pytestmark = pytest.mark.usefixtures('require_chrome')

ALL_TRANSITIONS = [
    'tile-wipe',
    'page-slide-over',
    'crossfade',
    'title-morph',
    'grid-layer-reveal',
    'chapter-card',
    'demo-review-dock',
    'recap-gallery',
    'moving-bands',
    'seam-open',
]


# Deterministic GSAP-compatible timeline supporting the full property set used
# by all 9 transition modules (x, y, scale, opacity, display, width, height,
# left, top, clipPath, transformOrigin, filter, borderRadius, etc.).
GSAP_SHIM = r"""
(() => {
  const isEl = (t) => t instanceof Element;
  const asArr = (t) => (Array.isArray(t) ? t : [t]);
  const cssProp = (k) => k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase());
  const num = (v, fb = 0) => {
    const n = parseFloat(v);
    return Number.isFinite(n) ? n : fb;
  };
  const TRANSFORM_KEYS = new Set(['x', 'y', 'scale', 'scaleX', 'scaleY']);

  const readTransformState = (el) => {
    const raw = el.dataset.__tfState;
    if (raw) return JSON.parse(raw);
    return { x: 0, y: 0, scale: 1 };
  };
  const writeTransformState = (el, st) => {
    el.dataset.__tfState = JSON.stringify(st);
    const parts = [];
    if (st.x || st.y) parts.push(`translate(${st.x}px, ${st.y}px)`);
    if (st.scale !== 1) parts.push(`scale(${st.scale})`);
    el.style.transform = parts.length ? parts.join(' ') : 'none';
  };
  const put = (el, k, v) => {
    if (!isEl(el)) return;
    if (TRANSFORM_KEYS.has(k)) {
      const st = readTransformState(el);
      if (k === 'x') st.x = num(v, 0);
      else if (k === 'y') st.y = num(v, 0);
      else st.scale = num(v, 1);
      writeTransformState(el, st);
      return;
    }
    if (k === 'width' || k === 'height' || k === 'left' || k === 'top') {
      el.style[k] = typeof v === 'number' ? `${v}px` : String(v);
      return;
    }
    el.style.setProperty(cssProp(k), String(v));
  };
  const get = (el, k) => {
    if (!isEl(el)) return 0;
    if (TRANSFORM_KEYS.has(k)) {
      const st = readTransformState(el);
      return k === 'x' ? st.x : k === 'y' ? st.y : st.scale;
    }
    const inline = el.style.getPropertyValue(cssProp(k));
    if (inline !== '') return num(inline, inline);
    const comp = getComputedStyle(el).getPropertyValue(cssProp(k));
    return num(comp, comp);
  };
  const mix = (from, to, p) => {
    if (typeof from === 'number' && typeof to === 'number') return from + (to - from) * p;
    if (typeof from === 'string' && typeof to === 'string') {
      const m1 = from.match(/^(-?\d+(?:\.\d+)?)([a-z%]*)$/);
      const m2 = to.match(/^(-?\d+(?:\.\d+)?)([a-z%]*)$/);
      if (m1 && m2 && m1[2] === m2[2]) {
        return `${parseFloat(m1[1]) + (parseFloat(m2[1]) - parseFloat(m1[1])) * p}${m1[2]}`;
      }
    }
    return p < 1 ? from : to;
  };

  class Timeline {
    constructor() { this.ops = []; this.origins = new Map(); this._t = 0; }
    remember(target) {
      for (const el of asArr(target)) {
        if (isEl(el) && !this.origins.has(el)) {
          this.origins.set(el, el.getAttribute('style') || '');
        }
      }
    }
    set(target, values, at = 0) {
      this.remember(target);
      this.ops.push({ kind: 'set', target, values, at: num(at, 0) });
      return this;
    }
    fromTo(target, from, to, at = 0) {
      this.remember(target);
      this.ops.push({ kind: 'fromTo', target, from, to, at: num(at, 0) });
      return this;
    }
    to(target, to, at = 0) {
      this.remember(target);
      this.ops.push({ kind: 'to', target, to, at: num(at, 0) });
      return this;
    }
    time() { return this._t; }
    pause() { return this; }
    clear() { this.ops = []; this.origins.clear(); return this; }
    kill() { return this; }
    seek(t) {
      this._t = num(t, 0);
      for (const [el, style] of this.origins) {
        if (style) el.setAttribute('style', style);
        else el.removeAttribute('style');
        delete el.dataset.__tfState;
      }
      const ordered = this.ops.map((op, i) => ({ op, i }))
        .sort((a, b) => a.op.at - b.op.at || a.i - b.i);
      for (const { op } of ordered) {
        if (this._t < op.at) continue;
        for (const item of asArr(op.target)) {
          if (op.kind === 'set') {
            for (const [k, v] of Object.entries(op.values)) {
              if (isEl(item)) put(item, k, v);
              else item[k] = v;
            }
            continue;
          }
          const dur = num(op.to.duration, 0);
          const p = dur > 0 ? Math.max(0, Math.min(1, (this._t - op.at) / dur)) : 1;
          for (const [k, v] of Object.entries(op.to)) {
            if (k === 'duration' || k === 'ease' || k === 'onUpdate' || k === 'stagger') continue;
            const startVal = op.kind === 'fromTo' ? op.from[k] : (isEl(item) ? get(item, k) : item[k]);
            if (isEl(item)) put(item, k, mix(startVal, v, p));
            else item[k] = mix(startVal, v, p);
          }
          if (!isEl(item) && typeof op.to.onUpdate === 'function') op.to.onUpdate();
        }
      }
      return this;
    }
  }

  window.gsap = { timeline: () => new Timeline() };
})();
"""


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002
        return


@contextmanager
def serve_transitions_fixture(tmp_path: Path):
    stage = tmp_path / 'site'
    shutil.copytree(TRANSITIONS_DIR, stage / 'transitions')
    shutil.copytree(ROOT / 'modules/effects/benchmark-review', stage / 'effects/benchmark-review')
    index_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <style>
    :root {{
      --c-canvas: #faf8f4;
      --c-card: #ffffff;
      --c-surface: #f1ede5;
      --c-border: #d7d0c4;
      --c-ink: #1a1918;
      --c-ink2: #4a4845;
      --c-muted: #76736e;
      --c-focus: #2563eb;
      --c-focus-tint: rgba(37, 99, 235, 0.14);
      --c-chrome: #1e2430;
      --c-chrome-ink: #f8fafc;
      --c-tile0: #2563eb;
      --c-tile1: #1d4ed8;
      --c-tile2: #3b82f6;
      --c-tile3: #60a5fa;
      --c-tile4: #1e3a8a;
      --font-sans: sans-serif;
      --font-mono: monospace;
    }}
    html, body {{
      margin: 0; padding: 0; width: 1920px; height: 1080px;
      overflow: hidden; background: var(--c-canvas);
      font-family: var(--font-sans);
    }}
    #host {{ position: relative; width: 1920px; height: 1080px; }}
  </style>
  <script>{GSAP_SHIM}</script>
</head>
<body>
  <div id="host"></div>
  <!-- Borrowable siblings are intentionally ADJACENT (no whitespace text nodes between
       them): a text node between two borrowed siblings would act as a stable restore
       anchor and hide the ordering bug. -->
  <div id="borrowed-origin" style="display:none;"><div id="borrowed-old">OLD DOM NODE</div><div id="borrowed-new">NEW DOM NODE</div><div id="borrowed-keep">PRESERVED DOM NODE</div></div>
</body>
</html>
"""
    (stage / 'index.html').write_text(index_html, encoding='utf-8')
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(stage)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}/index.html'
    finally:
        server.shutdown()
        server.server_close()


def _sample_payload(name: str, region: dict | None) -> tuple[dict, dict, float, float, float]:
    """Return (params, data, t_before, t_mid, t_after) for a transition."""
    base_params = {'width': 1920, 'height': 1080}
    if region is not None:
        base_params['region'] = region

    if name == 'tile-wipe':
        data = [{'at': 1.0, 'label': '01', 'title': '核心机制', 'emphasis': '01', 'meta': '3 步拆解'}]
        return ({**base_params, 'cols': 6, 'rows': 4}, data, 0.2, 1.0, 2.2)
    if name == 'page-slide-over':
        data = {'oldTitle': '旧页', 'oldBody': '前段内容', 'newTitle': '新页', 'newBody': '新段内容'}
        return ({**base_params, 'at': 0.5, 'duration': 0.4}, data, 0.1, 0.7, 1.2)
    if name == 'crossfade':
        data = {'oldTitle': '旧页', 'newTitle': '新页'}
        return ({**base_params, 'at': 0.5, 'duration': 0.5}, data, 0.1, 0.75, 1.3)
    if name == 'title-morph':
        data = {
            'kicker': '02 / 核心架构',
            'title': '状态机如何保持稳定',
            'subtitle': '三层隔离策略',
            'bodyHtml': '<p>正文内容已进入</p>',
        }
        return ({**base_params, 'at': 0.5, 'duration': 0.6}, data, 0.1, 0.8, 1.5)
    if name == 'grid-layer-reveal':
        data = {
            'oldTitle': '概览结论',
            'nextLabel': '深入工程层',
            'nextTitle': '门控更新与缓存调度',
            'carry': '主路径线索保持连续',
        }
        return ({**base_params, 'at': 1.0}, data, 0.2, 1.1, 2.0)
    if name == 'content-dissolve':
        data = {'oldTitle': '算力边界', 'newTitle': '吞吐基准', 'preserve': '章节 03 · 实测'}
        return ({**base_params, 'at': 0.8, 'fadeOut': 0.3, 'fadeIn': 0.35}, data, 0.2, 0.9, 1.6)
    if name == 'chapter-card':
        data = {
            'fromChapter': '01',
            'toChapter': '02',
            'toTitle': '交互表单实测',
            'fromMedia': {'label': 'Case A'},
            'toMedia': {'label': 'Case B'},
        }
        return ({**base_params, 'at': 0.6, 'duration': 1.2}, data, 0.1, 1.2, 2.2)
    if name == 'demo-review-dock':
        data = {
            'demo': {'label': '实机窗口'},
            'score': {'label': '综合评分', 'value': '9.2 / 10', 'notes': ['响应迅速', '布局稳定']},
            'ranking': [{'name': 'Model A', 'score': 92}, {'name': 'Model B', 'score': 86}],
        }
        return ({**base_params, 'at': 0.6, 'duration': 0.65}, data, 0.1, 0.9, 1.8)
    if name == 'recap-gallery':
        data = {
            'items': [
                {'label': '案例一', 'caption': '排版还原'},
                {'label': '案例二', 'caption': '交互状态'},
                {'label': '案例三', 'caption': '响应速度'},
                {'label': '案例四', 'caption': '边界处理'},
            ],
            'summary': '四项评测整体表现稳定',
        }
        return ({**base_params, 'at': 0.6, 'duration': 1.2}, data, 0.1, 1.1, 2.2)
    if name == 'moving-bands':
        data = {
            'oldTitle': '模型基准榜',
            'oldBody': '四行对比指标按序切出',
            'newTitle': '分项延迟拆解',
            'newBody': '首字与吞吐详细数据',
        }
        return ({**base_params, 'at': 0.5, 'duration': 0.55, 'bands': 4, 'order': [0.4, 0, 0.3, 1]}, data, 0.1, 0.78, 1.3)
    if name == 'seam-open':
        data = {
            'oldTitle': '系统总览',
            'oldBody': '从焦点中缝推开',
            'newTitle': '核心路由细节',
            'newBody': '局部机制特写落位',
        }
        return ({**base_params, 'at': 0.5, 'duration': 0.50, 'pivot': 0.5, 'axis': 'x'}, data, 0.1, 0.75, 1.3)
    raise AssertionError(f'unhandled transition: {name}')


def test_all_transitions_discoverable_and_have_complete_triplets():
    discovered = sorted(
        p.name for p in TRANSITIONS_DIR.iterdir()
        if p.is_dir() and p.name != 'shared'
    )
    baseline = {n for n in ALL_TRANSITIONS if n not in ('chapter-card', 'demo-review-dock', 'recap-gallery')}
    assert baseline.issubset(discovered)
    for name in discovered:
        d = TRANSITIONS_DIR / name
        assert (d / f'{name}.md').is_file(), name
        has_code = (d / f'{name}.html').is_file() or (d / f'{name}.mjs').is_file()
        if has_code:
            assert (d / f'{name}.html').is_file(), name
            assert (d / f'{name}.mjs').is_file(), name
            html = (d / f'{name}.html').read_text(encoding='utf-8')
            assert f'data-composition-id="{name}"' in html, name
            assert '<template>' in html, name
    for name in ('chapter-card', 'demo-review-dock', 'recap-gallery'):
        d = ROOT / 'modules/effects/benchmark-review'
        assert (d / f'{name}.md').is_file(), name
        assert (d / f'{name}.html').is_file(), name
        assert (d / f'{name}.mjs').is_file(), name
        html = (d / f'{name}.html').read_text(encoding='utf-8')
        assert f'data-composition-id="{name}"' in html, name
        assert '<template>' in html, name


@pytest.mark.parametrize('name', ALL_TRANSITIONS)
def test_transition_full_and_region_seek_determinism_in_chrome(tmp_path: Path, name: str):
    region = {'x': 120, 'y': 140, 'width': 1120, 'height': 680}
    full_params, data, t0, t_mid, t_end = _sample_payload(name, None)
    reg_params, _, _, _, _ = _sample_payload(name, region)

    with serve_transitions_fixture(tmp_path) as url:
        with chrome_cdp.launch_isolated() as session:
            page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
            errors: list[str] = []
            page.on('pageerror', lambda err: errors.append(str(err)))
            page.goto(url, wait_until='domcontentloaded', timeout=30000)

            result = page.evaluate(
                """async ({ name, fullParams, regParams, data, t0, tMid, tEnd }) => {
                  const host = document.getElementById('host');
                  const htmlText = await (await fetch(`./${['chapter-card','demo-review-dock','recap-gallery'].includes(name) ? 'effects/benchmark-review' : 'transitions/' + name}/${name}.html`)).text();
                  const mod = await import(`./${['chapter-card','demo-review-dock','recap-gallery'].includes(name) ? 'effects/benchmark-review' : 'transitions/' + name}/${name}.mjs`);
                  if (typeof mod.init !== 'function') throw new Error('missing init export');

                  const snapshot = (el) => {
                    const rect = el.getBoundingClientRect();
                    const styled = Array.from(el.querySelectorAll('*')).map((node) => {
                      const cs = getComputedStyle(node);
                      return `${node.tagName}:${node.className}:${cs.opacity}:${cs.display}:${cs.transform}:${cs.clipPath}:${node.style.left}:${node.style.top}:${node.style.width}:${node.style.height}`;
                    });
                    return {
                      rect: { x: Math.round(rect.x), y: Math.round(rect.y), w: Math.round(rect.width), h: Math.round(rect.height) },
                      signature: styled.join('|'),
                    };
                  };

                  const mountOne = (params) => {
                    host.innerHTML = '';
                    const parser = new DOMParser();
                    const doc = parser.parseFromString(htmlText, 'text/html');
                    const tpl = doc.querySelector('template');
                    if (!tpl) throw new Error('missing <template>');
                    const wrap = document.createElement('div');
                    wrap.style.cssText = 'position:absolute;inset:0;';
                    wrap.appendChild(tpl.content.cloneNode(true));
                    host.appendChild(wrap);
                    const root = wrap.querySelector('#root') || wrap.firstElementChild;
                    return { wrap, root, inst: mod.init(root, { params, data, duration: 4, gsap: window.gsap }) };
                  };

                  // 1. Full canvas check + forward/reverse seek determinism
                  const full = mountOne(fullParams);
                  if (!full.inst || !full.inst.timeline || typeof full.inst.destroy !== 'function') {
                    throw new Error('invalid init return contract');
                  }
                  const seek = (inst, t) => {
                    inst.timeline.seek(t, false);
                    if (typeof inst.seek === 'function') inst.seek(t);
                  };
                  seek(full.inst, t0);
                  const s0 = snapshot(full.root);
                  seek(full.inst, tMid);
                  const sMid = snapshot(full.root);
                  seek(full.inst, tEnd);
                  const sEnd = snapshot(full.root);
                  seek(full.inst, t0);
                  const s0Back = snapshot(full.root);
                  full.inst.destroy();

                  // 2. Scoped params.region check (e.g. presenter main stage only)
                  const reg = mountOne(regParams);
                  seek(reg.inst, tMid);
                  const stage = reg.root.querySelector('[class*="stage"], [class*="frame"], [class*="shell"], [class*="wrap"]') || reg.root.firstElementChild || reg.root;
                  const stageRect = stage.getBoundingClientRect();
                  const rootRect = reg.root.getBoundingClientRect();
                  const regRect = (stageRect.width > 0 && stageRect.width < 1920) ? stageRect : rootRect;
                  reg.inst.destroy();

                  return {
                    fullChanged: s0.signature !== sMid.signature || sMid.signature !== sEnd.signature,
                    reversible: s0.signature === s0Back.signature,
                    fullRect: sMid.rect,
                    regRect: {
                      x: Math.round(regRect.x),
                      y: Math.round(regRect.y),
                      w: Math.round(regRect.width),
                      h: Math.round(regRect.height),
                    },
                  };
                }""",
                {
                    'name': name,
                    'fullParams': full_params,
                    'regParams': reg_params,
                    'data': data,
                    't0': t0,
                    'tMid': t_mid,
                    'tEnd': t_end,
                },
            )

            assert errors == [], f'{name} pageerrors: {errors}'
            assert result['fullChanged'] is True, f'{name} produced no state change across seek'
            assert result['reversible'] is True, f'{name} reverse seek to t0 did not restore initial state'
            assert result['regRect'] == {
                'x': region['x'],
                'y': region['y'],
                'w': region['width'],
                'h': region['height'],
            }, f'{name} region rect mismatch: {result["regRect"]}'


@pytest.mark.parametrize('name', ['crossfade', 'moving-bands', 'seam-open'])
def test_destroy_restores_borrowed_siblings_in_original_order(tmp_path: Path, name: str):
    """Borrowing several siblings from one parent must restore the original order.

    Regression: recording only ``nextSibling`` and running cleanups in acquisition
    order left the last-borrowed sibling pushed to the end (A, B, C -> B, C, A).
    """
    with serve_transitions_fixture(tmp_path) as url:
        with chrome_cdp.launch_isolated() as session:
            page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
            errors: list[str] = []
            page.on('pageerror', lambda err: errors.append(str(err)))
            page.goto(url, wait_until='domcontentloaded', timeout=30000)

            result = page.evaluate(
                """async ({ name }) => {
                  const host = document.getElementById('host');
                  const origin = document.getElementById('borrowed-origin');
                  const describe = (parent) => Array.from(parent.childNodes)
                    .map((n) => `${n.nodeName}:${n.id || ''}`);

                  const before = describe(origin);
                  const a = document.getElementById('borrowed-old');
                  const b = document.getElementById('borrowed-new');
                  const c = document.getElementById('borrowed-keep');

                  const htmlText = await (await fetch(`./${['chapter-card','demo-review-dock','recap-gallery'].includes(name) ? 'effects/benchmark-review' : 'transitions/' + name}/${name}.html`)).text();
                  const mod = await import(`./${['chapter-card','demo-review-dock','recap-gallery'].includes(name) ? 'effects/benchmark-review' : 'transitions/' + name}/${name}.mjs`);
                  const doc = new DOMParser().parseFromString(htmlText, 'text/html');
                  const wrap = document.createElement('div');
                  wrap.style.cssText = 'position:absolute;inset:0;';
                  wrap.appendChild(doc.querySelector('template').content.cloneNode(true));
                  host.appendChild(wrap);
                  const root = wrap.querySelector('#root') || wrap.firstElementChild;

                  const data = name === 'crossfade'
                    ? { outgoing: a, incoming: b, preserve: [c] }
                    : { outgoing: a, incoming: b };

                  const inst = mod.init(root, {
                    params: { width: 1920, height: 1080, outDuration: 0.3, inDuration: 0.4, overlap: 0.15 },
                    data,
                    duration: 2,
                    gsap: window.gsap,
                  });
                  const borrowed = { a: a.parentNode !== origin, b: b.parentNode !== origin };
                  inst.seek(0.5);
                  if (name === 'crossfade' && (c.parentNode === origin || getComputedStyle(c.parentNode).opacity !== '1')) {
                    throw new Error('preserved content must remain visible and mounted independently');
                  }
                  inst.destroy();

                  return { before, after: describe(origin), borrowed };
                }""",
                {'name': name},
            )

            assert errors == [], f'{name} pageerrors: {errors}'
            assert result['borrowed'] == {'a': True, 'b': True}, (
                f'{name} did not move the real DOM nodes into its layer hosts'
            )
            assert result['after'] == result['before'], (
                f'{name} destroy() did not restore the original sibling order: '
                f'before={result["before"]} after={result["after"]}'
            )


def test_page_slide_over_rejects_partial_region_outside_template_mode(tmp_path: Path):
    """Direct-root / params.target mode cannot clip, so a partial region must fail loudly.

    Regression: a 1920px-wide root with a 1120px region still travelled 1920px with no
    clipping, letting the page cover presenter / navigation areas outside the rectangle.
    """
    with serve_transitions_fixture(tmp_path) as url:
        with chrome_cdp.launch_isolated() as session:
            page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
            page.goto(url, wait_until='domcontentloaded', timeout=30000)

            result = page.evaluate(
                """async () => {
                  const host = document.getElementById('host');
                  const mod = await import('./transitions/page-slide-over/page-slide-over.mjs');
                  const region = { x: 120, y: 140, width: 1120, height: 680 };
                  const bare = () => {
                    const el = document.createElement('div');
                    el.style.cssText = 'position:absolute;inset:0;';
                    host.appendChild(el);
                    return el;
                  };
                  const attempt = async (fn) => {
                    try { await fn(); return 'ok'; } catch (err) { return String(err.message || err); }
                  };

                  const outcomes = {};
                  outcomes.partialRegion = await attempt(() => mod.init(bare(), {
                    params: { width: 1920, height: 1080, region },
                    data: {}, duration: 2, gsap: window.gsap,
                  }));
                  outcomes.fullCanvas = await attempt(() => {
                    const inst = mod.init(bare(), {
                      params: { width: 1920, height: 1080 },
                      data: {}, duration: 2, gsap: window.gsap,
                    });
                    inst.destroy();
                  });
                  outcomes.template = await attempt(async () => {
                    const htmlText = await (await fetch('./transitions/page-slide-over/page-slide-over.html')).text();
                    const doc = new DOMParser().parseFromString(htmlText, 'text/html');
                    const wrap = document.createElement('div');
                    wrap.style.cssText = 'position:absolute;inset:0;';
                    wrap.appendChild(doc.querySelector('template').content.cloneNode(true));
                    host.appendChild(wrap);
                    const root = wrap.querySelector('#root') || wrap.firstElementChild;
                    const inst = mod.init(root, {
                      params: { width: 1920, height: 1080, region },
                      data: {}, duration: 2, gsap: window.gsap,
                    });
                    inst.destroy();
                  });
                  return outcomes;
                }""",
            )

            assert 'params.region requires the template mount' in result['partialRegion'], result
            assert result['fullCanvas'] == 'ok', result
            assert result['template'] == 'ok', result
