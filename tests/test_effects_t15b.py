"""T15B actual video gates and zero-width inline-slot regression."""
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
IDS = ('inline-slot-expand', 'document-stack', 'illustration-scene', 'pixel-scene', 'tracked-scroll')
pytestmark = pytest.mark.usefixtures('require_chrome')


@pytest.mark.parametrize('ident', IDS)
def test_render_preview(ident, tmp_path):
    output = tmp_path / f'{ident}.mp4'
    result = subprocess.run(
        [sys.executable, str(ROOT / 'scripts/module-catalog.py'),
         'render-preview', ident, '--output', str(output),
         '--duration', '1.2', '--fps', '10', '--size', '640x360'],
        capture_output=True, text=True, timeout=180, cwd=ROOT)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    for gate in ('success', 'ffprobe_valid', 'deterministic', 'non_static', 'non_blank'):
        assert report[gate] is True, report
    assert output.stat().st_size > 1000


@pytest.mark.parametrize('ident', IDS)
def test_recipe_contract(ident):
    folder = ROOT / 'modules/effects' / ident
    recipe = (folder / f'{ident}.md').read_text()
    assert 120 <= len(recipe.splitlines()) <= 220
    for token in ('status: verified', 'runtime: module', 'cases:'):
        assert token in recipe
    assert any(f'scope: {s}' in recipe for s in ('technique', 'block', 'scene'))
    source = '\n'.join((folder / f'{ident}.{ext}').read_text() for ext in ('html', 'mjs'))
    for token in ('window.__timelines', 'repeat: -1', 'Math.random()', 'Date.now()', 'https://'):
        assert token not in source
    assert 'destroy()' in source


def test_inline_first_frame_has_no_reserved_space():
    spec = importlib.util.spec_from_file_location('t15b_catalog', ROOT / 'scripts/module-catalog.py')
    catalog = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(catalog)
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with chrome_cdp.launch_isolated() as session:
            page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.evaluate(catalog.GSAP_PREVIEW_SHIM)
            result = page.evaluate('''async () => {
              document.body.style.cssText='margin:0;width:1920px;height:1080px';
              const base='/modules/effects/inline-slot-expand/inline-slot-expand';
              const doc=new DOMParser().parseFromString(await (await fetch(base+'.html')).text(),'text/html');
              document.body.replaceChildren(doc.querySelector('template').content.cloneNode(true));
              const root=document.querySelector('#root');
              const mod=await import(base+'.mjs');
              const inst=mod.init(root,{params:{width:1920,height:1080},duration:3.5,gsap});
              await inst.ready;
              const snap=()=>{inst.seek(0);const slot=root.querySelector('.slot'),left=root.querySelector('.left').getBoundingClientRect(),right=root.querySelector('.right').getBoundingClientRect();return {width:slot.getBoundingClientRect().width,gap:right.left-left.right,baseline:left.bottom-right.bottom};};
              const first=snap();inst.seek(.5);
              const expanded=root.querySelector('.slot').getBoundingClientRect().width;
              const back=snap();inst.destroy();
              return {first,back,expanded,clean:root.childElementCount===0};
            }''')
            assert result['first'] == result['back']
            assert result['first']['width'] == 0
            assert result['first']['gap'] == pytest.approx(0)
            assert result['first']['baseline'] == pytest.approx(0)
            assert result['expanded'] > 0
            assert result['clean']
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
