"""T11A public MP4 gates and real-browser no-reserved-space regression."""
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
IDS = ('split-tilt-compare', 'webpage-3d-spotlight',
       'workflow-approval', 'metric-video-pivot')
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
    for token in ('status: verified', 'runtime: module', 'scope: scene', 'cases:'):
        assert token in recipe
    source = '\n'.join((folder / f'{ident}.{ext}').read_text() for ext in ('html', 'mjs'))
    for token in ('window.__timelines', 'repeat: -1', 'Math.random()', 'Date.now()', 'https://'):
        assert token not in source
    assert 'tabular-nums' in source
    assert 'destroy()' in source


def test_metric_first_frame_has_no_reserved_space():
    spec = importlib.util.spec_from_file_location('t11_catalog', ROOT / 'scripts/module-catalog.py')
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
              document.body.style.margin='0';
              const base='/modules/effects/metric-video-pivot/metric-video-pivot';
              const doc=new DOMParser().parseFromString(await (await fetch(base+'.html')).text(),'text/html');
              document.body.replaceChildren(doc.querySelector('template').content.cloneNode(true));
              const root=document.querySelector('#root');
              const mod=await import(base+'.mjs');
              const inst=mod.init(root,{params:{width:1920,height:1080},duration:3.5,gsap});
              await inst.ready;
              const snap=()=>{inst.seek(0);const r=root.querySelector('.media').getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,w:r.width,hidden:getComputedStyle(root.querySelector('.metric-layer')).display};};
              const first=snap();inst.seek(2);
              const metric=root.querySelector('.metric');
              const revealed={opacity:Number(getComputedStyle(metric).opacity),display:getComputedStyle(metric.parentElement).display};
              const back=snap();inst.destroy();
              return {first,back,revealed,clean:root.childElementCount===0};
            }''')
            assert result['first'] == result['back']
            assert result['first']['x'] == pytest.approx(960)
            assert result['first']['y'] == pytest.approx(540)
            assert result['first']['w'] == pytest.approx(1160)
            assert result['first']['hidden'] == 'none'
            assert result['revealed']['opacity'] == pytest.approx(1)
            assert result['revealed']['display'] == 'block'
            assert result['clean']
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
