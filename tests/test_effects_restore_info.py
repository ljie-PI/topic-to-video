"""Restored information blocks must pass the real Chrome / H.264 gates."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import threading
import chrome_cdp
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
IDS = ('data-table', 'leaderboard', 'list-grid', 'callout-quote',
       'code-terminal', 'comparison-matrix', 'product-card')
pytestmark = pytest.mark.usefixtures('require_chrome')


@pytest.mark.parametrize('ident', IDS)
def test_render_preview(ident, tmp_path):
    output = tmp_path / f'{ident}.mp4'
    run = subprocess.run([
        sys.executable, str(ROOT / 'scripts/module-catalog.py'),
        'render-preview', ident, '--kind', 'effects', '--output', str(output),
        '--duration', '1.2', '--fps', '10', '--size', '640x360',
    ], capture_output=True, text=True, cwd=ROOT, timeout=180)
    assert run.returncode == 0, run.stdout + run.stderr
    result = json.loads(run.stdout)
    for gate in ('success', 'ffprobe_valid', 'deterministic', 'non_static', 'non_blank'):
        assert result[gate] is True, result
    assert output.stat().st_size > 1000
    assert result['video']['codec_name'] == 'h264'
    assert (result['video']['width'], result['video']['height']) == (640, 360)


@pytest.fixture(scope='module')
def page():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with chrome_cdp.launch_isolated() as session:
            browser_page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
            browser_page.goto(f'http://127.0.0.1:{server.server_port}/')
            yield browser_page
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


@pytest.mark.parametrize('ident,mode', [(ident, '') for ident in IDS] + [
    ('list-grid', 'wall'), ('list-grid', 'pricing'),
    ('callout-quote', 'qa'), ('callout-quote', 'quote'),
    ('code-terminal', 'tree'), ('code-terminal', 'code'),
    ('comparison-matrix', 'support'), ('comparison-matrix', 'cards'),
])
def test_reverse_seek_and_bounds(page, ident, mode):
    page.set_viewport_size({'width': 1920, 'height': 1080})
    page.evaluate('''async ({ident,mode}) => {
      document.body.replaceChildren();
      const text=await (await fetch(`/modules/effects/${ident}/${ident}.html`)).text();
      const doc=new DOMParser().parseFromString(text,'text/html');
      document.body.append(doc.querySelector('template').content.cloneNode(true));
      window.root=document.querySelector('#root');
      const mod=await import(`/modules/effects/${ident}/${ident}.mjs`);
      window.inst=mod.init(root,{params:{mode},duration:3}); await inst.ready;
    }''', {'ident': ident, 'mode': mode})
    assert page.evaluate('''() => {
      const snap=t=>{inst.seek(t);return root.innerHTML};
      const expected=[0,.4,1.3,2.9].map(snap);
      return [3,0,2,1].every(i=>snap([0,.4,1.3,2.9][i])===expected[i]);
    }''')
    assert page.evaluate('''() => {
      const r=root.getBoundingClientRect();
      return r.width===1920 && r.height===1080 && [...root.querySelectorAll('.panel,.terminal,.grid')].every(el=>{
        const b=el.getBoundingClientRect();return b.right<=r.right && b.bottom<=r.bottom;
      });
    }''')
    page.set_viewport_size({'width': 1080, 'height': 1920})
    assert page.evaluate('root.getBoundingClientRect().width === 1080')
    assert page.evaluate('''() => {inst.destroy();inst.destroy();inst.seek(1);return root.children.length===0;}''')
