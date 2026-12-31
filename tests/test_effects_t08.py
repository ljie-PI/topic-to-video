"""T8 cameras: real Chrome geometry, reversible playback and encoded previews."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import threading

import chrome_cdp
import pytest

ROOT = Path(__file__).resolve().parents[1]
IDS = ('target-zoom', 'multi-phase-camera', 'cursor-follow-camera')
pytestmark = pytest.mark.usefixtures('require_chrome')
spec = importlib.util.spec_from_file_location('t8_catalog', ROOT / 'scripts/module-catalog.py')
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
            p = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
            p.goto(f'http://127.0.0.1:{server.server_port}/')
            p.evaluate(catalog.GSAP_PREVIEW_SHIM)
            yield p
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def mount(page, name, params=None):
    page.evaluate('''async ({name, params}) => {
      document.body.innerHTML = '';
      const html = await (await fetch(`/modules/effects/${name}/${name}.html`)).text();
      const doc = new DOMParser().parseFromString(html, 'text/html');
      document.body.append(doc.querySelector('template').content.cloneNode(true));
      window.root = document.querySelector('#root');
      window.original = root.innerHTML;
      const mod = await import(`/modules/effects/${name}/${name}.mjs`);
      window.inst = mod.init(root, {params, data:{}, duration:4, gsap:window.gsap});
      await inst.ready;
    }''', {'name': name, 'params': params or {}})


@pytest.mark.parametrize('name', IDS)
def test_seek_and_destroy(page, name):
    mount(page, name, {'drift': True})
    assert page.evaluate('''() => {
      const snap = t => { inst.seek(t); return root.innerHTML; };
      const early = snap(.2), middle = snap(2.5), late = snap(3.9);
      const backwards = snap(2.5), start = snap(.2);
      if (middle !== backwards || early !== start || early === late) return false;
      inst.destroy(); inst.destroy();
      return root.innerHTML === original && !root.hasAttribute('style');
    }''')


@pytest.mark.parametrize('mode', ['target', 'viewport'])
def test_asymmetric_target_centred(page, mode):
    mount(page, 'target-zoom', {'mode': mode})
    result = page.evaluate('''mode => {
      inst.seek(mode === 'viewport' ? 2.8 : 2);
      const s=root.getBoundingClientRect(), r=root.querySelector('.target').getBoundingClientRect();
      return [r.left+r.width/2-s.left-s.width/2,r.top+r.height/2-s.top-s.height/2];
    }''', mode)
    assert result == pytest.approx([0, 0], abs=1)


def test_cursor_stays_in_frame(page):
    mount(page, 'cursor-follow-camera')
    positions = page.evaluate('''() => [0, 1, 2, 2.5, 3, 3.8].map(t => {
      inst.seek(t);
      const s=root.getBoundingClientRect(), c=root.querySelector('.cursor').getBoundingClientRect();
      return c.right-s.left;
    })''')
    assert all(0 < x < 1920 for x in positions), positions


def test_cursor_failed_measurement_uses_static_camera(page):
    page.evaluate('''() => {
      window.savedRect = Element.prototype.getBoundingClientRect;
      Element.prototype.getBoundingClientRect = function() {
        return {width:0,height:0,left:0,top:0,right:0,bottom:0};
      };
    }''')
    try:
        mount(page, 'cursor-follow-camera')
    finally:
        page.evaluate('() => { Element.prototype.getBoundingClientRect = window.savedRect; }')
    assert page.evaluate('''() => {
      inst.seek(3.9);
      return root.querySelector('.world').style.transform === '' &&
        root.querySelector('.typed').textContent.length > 10 &&
        !root.querySelector('[style*="visibility: hidden"]');
    }''')


@pytest.mark.parametrize('name', IDS)
def test_real_mp4(tmp_path, name):
    output = tmp_path / f'{name}.mp4'
    run = subprocess.run([sys.executable, str(ROOT / 'scripts/module-catalog.py'),
                          'render-preview', name, '--kind', 'effects', '--output', str(output),
                          '--duration', '1.2', '--fps', '10', '--size', '640x360'],
                         cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert run.returncode == 0, run.stdout + run.stderr
    result = json.loads(run.stdout)
    assert all(result[k] is True for k in ('ffprobe_valid', 'deterministic', 'non_static', 'non_blank'))
    assert output.stat().st_size > 1000
