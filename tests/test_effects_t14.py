"""T14: real native overlays and encoded browser previews."""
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
IDS = ('ai-tracking-box', 'lower-thirds-social', 'news-tweet-cards', 'asset-fusion-callout', 'fisheye-screen-cam')
pytestmark = pytest.mark.usefixtures('require_chrome')
spec = importlib.util.spec_from_file_location('t14_catalog', ROOT / 'scripts/module-catalog.py')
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


@pytest.mark.parametrize('name', IDS)
def test_render_preview(name, tmp_path):
    output = tmp_path / f'{name}.mp4'
    run = subprocess.run([sys.executable, str(ROOT / 'scripts/module-catalog.py'),
                          'render-preview', name, '--output', str(output),
                          '--duration', '1.2', '--fps', '10', '--size', '640x360'],
                         cwd=ROOT, capture_output=True, text=True, timeout=180)
    assert run.returncode == 0, run.stdout + run.stderr
    result = json.loads(run.stdout)
    assert all(result[k] is True for k in ('success', 'ffprobe_valid', 'deterministic', 'non_static', 'non_blank'))
    assert output.stat().st_size > 1000



@pytest.mark.parametrize('name', IDS)
def test_seek_contract(page, name):
    page.evaluate('''async name => {
      document.body.innerHTML='';
      const html=await (await fetch(`/modules/effects/${name}/${name}.html`)).text();
      const doc=new DOMParser().parseFromString(html,'text/html');
      document.body.append(doc.querySelector('template').content.cloneNode(true));
      window.root=document.querySelector('#root');
      const mod=await import(`/modules/effects/${name}/${name}.mjs`);
      window.inst=mod.init(root,{params:{},data:{},duration:3,gsap});
      await inst.ready;
    }''', name)
    assert page.evaluate('''() => {
      const snap=t=>{inst.seek(t);return [...root.querySelectorAll('*')].map(el=>[el.tagName,[...el.attributes].map(a=>[a.name,a.value]).sort(),el.childElementCount?null:el.textContent]);};
      const times=[0,.4,1.1,1.8,2.4,2.99], expected=times.map(snap);
      for(const i of [5,3,1,0,4,2]) if(JSON.stringify(snap(times[i]))!==JSON.stringify(expected[i]))return false;
      if(root.querySelector('.overlay') && root.querySelector('.overlay').textContent.includes('%'))return false;
      if(root.querySelector('.metrics') && !root.querySelector('.metrics').hidden)return false;
      inst.destroy();inst.destroy();return root.children.length===0;
    }''')

@pytest.mark.parametrize('name', IDS)
def test_recipe_contract(name):
    folder=ROOT/'modules/effects'/name
    recipe=(folder/f'{name}.md').read_text()
    assert 120 <= len(recipe.splitlines()) <= 220
    for token in ('status: verified','runtime: module','scope: scene','cases:'):
        assert token in recipe
    source='\n'.join((folder/f'{name}.{ext}').read_text() for ext in ('html','mjs'))
    for token in ('window.__timelines','repeat: -1','Math.random()','https://'):
        assert token not in source
    assert 'stroke:none' in source
