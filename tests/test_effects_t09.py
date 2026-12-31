"""T09: real offline browser, every variant, reversible pixels and HD MP4."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import threading
from io import BytesIO
from PIL import Image, ImageChops, ImageStat

import chrome_cdp
import pytest

ROOT = Path(__file__).resolve().parents[1]
PYTHON = Path('/data/worktrees/orca/topic-to-video/cabezon/.venv/bin/python')
RENDERS = Path('/data/worktrees/orca/topic-to-video/cabezon/plans/effect-renders')
pytestmark = pytest.mark.usefixtures('require_chrome')
spec = importlib.util.spec_from_file_location('t09_catalog', ROOT / 'scripts/module-catalog.py')
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


@pytest.fixture
def page():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with chrome_cdp.launch_isolated() as session:
            page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.evaluate(catalog.GSAP_PREVIEW_SHIM)
            page.evaluate("""() => {
              document.head.insertAdjacentHTML('beforeend', `<style>
              :root{--c-canvas:#f3f1ec;--c-ink:#25232a;--c-ink2:#58545f;--c-muted:#878290;
              --c-focus:#5e559e;--c-positive-solid:#4a8261;--c-chrome-ink:#fbfaf7;
              --font-sans:sans-serif;--font-mono:monospace;--action-depth:9px;--action-shadow-color:#25232a}
              body{margin:0}</style>`);
            }""")
            yield page
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


VARIANTS = [('hand-drawn-markers', v) for v in ['all', 'highlighter', 'circle', 'burst', 'underline', 'frame']]
VARIANTS += [('cursor-press-spring', v) for v in ['ripple', 'press', 'spring-burst']]


@pytest.mark.parametrize('ident,variant', VARIANTS)
def test_seek_pixels_and_destroy(page, ident, variant):
    page.evaluate("""async ({ident,variant}) => {
      const base='/modules/effects/'+ident+'/'+ident;
      const doc=new DOMParser().parseFromString(await (await fetch(base+'.html')).text(),'text/html');
      document.body.replaceChildren(doc.querySelector('template').content.cloneNode(true));
      const mod=await import(base+'.mjs');
      window.inst=mod.init(document.querySelector('#root'),{params:{variant},data:{},duration:3.5,gsap});
      await inst.ready;
    }""", dict(ident=ident, variant=variant))
    times = [0, .35, .9, 1.15, 1.23, 1.4, 1.65, 2.4, 3.4]

    def snap(t):
        page.evaluate('t=>inst.seek(t)', t)
        return page.screenshot(type='png')

    expected, states = {}, {}
    for t in times:
        expected[t] = snap(t)
        states[t] = page.evaluate("document.querySelector('#root').outerHTML")

    def assert_same(actual, reference, t):
        assert page.evaluate("document.querySelector('#root').outerHTML") == states[t]
        # Overlapping silhouettes accumulate a few 8-bit AA edge levels in Chrome.
        # Geometry and all DOM state must still be exactly identical.
        diff = ImageStat.Stat(ImageChops.difference(Image.open(BytesIO(actual)), Image.open(BytesIO(reference))))
        assert max(hi for _, hi in diff.extrema) <= 32
        assert sum(diff.mean) < .03

    for t in reversed(times):
        assert_same(snap(t), expected[t], t)
    for t in [1.4, 0, 3.4, .9, 1.15]:
        assert_same(snap(t), expected[t], t)
    assert len(set(expected.values())) > 3
    if ident == 'hand-drawn-markers':
        assert page.evaluate("() => [...document.querySelectorAll('svg path')].every(p=>getComputedStyle(p).stroke==='none')")
        assert page.evaluate("() => [...document.querySelectorAll('[data-marker]')].map(e=>e.dataset.marker)") == (['highlighter','circle','burst','underline','frame'] if variant == 'all' else [variant]*5)
    else:
        page.evaluate('()=>inst.seek(1.23)')
        assert 'scale(0.9)' in page.evaluate("() => document.querySelector('button').style.transform")
        page.evaluate('()=>inst.seek(0)')
        assert page.evaluate("() => [...document.querySelectorAll('.ripple,.particle')].every(e=>+e.style.opacity===0)")
        assert page.evaluate("() => document.querySelectorAll('.particle').length") == (18 if variant == 'spring-burst' else 0)
    page.evaluate('()=>{inst.destroy();inst.seek(1);}')
    assert page.evaluate("() => document.querySelector('#root').childNodes.length") == 0


@pytest.mark.parametrize('ident,duration', [('hand-drawn-markers', 3.5), ('cursor-press-spring', 3.0)])
def test_real_hd_render(ident, duration):
    output = RENDERS / f'{ident}.mp4'
    run = subprocess.run([str(PYTHON), str(ROOT/'scripts/module-catalog.py'), 'render-preview', ident,
                          '--output', str(output), '--duration', str(duration), '--fps', '30', '--size', '1920x1080'],
                         cwd=ROOT, capture_output=True, text=True, timeout=300)
    assert run.returncode == 0, run.stderr + run.stdout
    result = json.loads(run.stdout)
    assert all(result[key] is True for key in ['ffprobe_valid', 'deterministic', 'non_static', 'non_blank'])
    assert result['video']['width'] == 1920 and result['video']['height'] == 1080
    assert result['video']['r_frame_rate'] == '30/1'
    assert output.stat().st_size > 10000
    print(f'{ident}: ffprobe_valid=True deterministic=True non_static=True non_blank=True {output}')
