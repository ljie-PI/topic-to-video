"""Wave 3 hard gate: real Chrome pixels, seekable reflow, and encoded MP4s.

Set T7C_ARTIFACT_DIR to retain the review films/contact sheets outside git.
All scenes use local modules and parsed design contracts, with no network fonts.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import threading

import pytest
from PIL import Image, ImageChops, ImageFilter, ImageStat
import chrome_cdp
from video_contract import load_design_preset

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.usefixtures('require_chrome')
SPEC = importlib.util.spec_from_file_location('t7c_catalog', ROOT / 'scripts/module-catalog.py')
CATALOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CATALOG)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture
def page():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with chrome_cdp.launch_isolated() as session:
            p = session.browser.new_page(viewport={'width': 960, 'height': 540})
            p.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='domcontentloaded')
            p.evaluate(CATALOG.GSAP_PREVIEW_SHIM)
            p.evaluate("""async () => {
              window.cam = await import('/modules/effects/shared/camera.mjs');
              window.det = await import('/modules/effects/shared/deterministic.mjs');
              window.kinetic = await import('/modules/effects/shared/kinetic-text.mjs');
              window.markers = await import('/modules/effects/shared/markers.mjs');
              window.flow = await import('/modules/effects/flow-path/flow-path.mjs');
            }""")
            yield p
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


@pytest.fixture
def artifacts(tmp_path):
    path = Path(os.environ.get('T7C_ARTIFACT_DIR', tmp_path))
    path.mkdir(parents=True, exist_ok=True)
    return path


def pixels(page):
    return Image.open(io.BytesIO(page.screenshot())).convert('RGB')


def probe(path):
    result = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)],
                            capture_output=True, text=True, check=True)
    stream = json.loads(result.stdout)['streams'][0]
    assert stream['codec_type'] == 'video'
    assert int(stream['nb_frames']) >= 8
    assert float(stream['duration']) > 0
    return stream


REFLOW = r"""({w,h}) => {
  document.head.querySelectorAll('style').forEach(e=>e.remove());
  document.body.innerHTML = `<style>
    *{box-sizing:border-box} body{margin:0;background:#f1eee8;font-family:Arial;overflow:hidden}
    #media{background:#202b39;color:white;border:0;border-radius:28px;overflow:hidden}
    header{padding:28px;background:#33475d;font-size:30px}
    article{padding:38px;font-size:38px} .bar{height:28px;margin:26px 0;background:#75c5b4;border-radius:9px}
    #metric{color:#202b39;font-size:116px;font-weight:800;border:0;background:transparent;line-height:1.15}
    small{display:block;font-size:36px;font-weight:400}
  </style><div id="media"><header>LOCAL DEVICE · EXPORT</header><article>
    <div id="typing"></div><div class="bar" style="width:86%"></div>
    <div class="bar" style="width:68%"></div><div class="bar" style="width:94%"></div>
    <p>Ready to publish</p></article></div><div id="container"><div id="metric">0.8<small>seconds / export</small></div></div>`;
  const portrait=h>w, mw=portrait?840:1120, mh=portrait?800:680;
  window.els={media:document.querySelector('#media'),metric:document.querySelector('#metric'),metricContainer:document.querySelector('#container')};
  window.solo={media:{x:w/2,y:h/2,width:mw,height:mh,scale:1}};
  window.pair={media:{x:portrait?w/2:650,y:portrait?650:h/2,width:mw,height:mh,scale:portrait?.82:.8},
    metric:{x:portrait?w/2:1600,y:portrait?1390:h/2,width:portrait?650:430,height:230,scale:1}};
  window.cue={at:1,duration:1};
  const tl=gsap.timeline();
  kinetic.buildDiscreteTyping(tl,document.querySelector('#typing'),[{at:0,text:'Export complete'}],{totalDuration:3});
  window.seek=t=>{tl.seek(t);cam.applyReflowPose(els,cam.poseAt(t,cue.at,cue.duration,solo,pair));};
  window.geometry=()=>{
    const rect=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height};};
    return {media:rect(els.media),metric:rect(els.metric),hidden:getComputedStyle(els.metricContainer).display,
      opacity:getComputedStyle(els.metric).opacity};
  };
  seek(0);
}"""


@pytest.mark.parametrize('size,name', [((1920, 1080), 'landscape'), ((1080, 1920), 'portrait')])
def test_reflow_five_frames_and_random_seek(page, artifacts, tmp_path, size, name):
    w, h = size
    page.set_viewport_size({'width': w, 'height': h})
    page.evaluate(REFLOW, {'w': w, 'h': h})
    page.evaluate('document.fonts.ready')
    frames, states = [], []
    for t in (0, 1 - 1 / 30, 1.5, 2.2, 3):
        page.evaluate('t=>seek(t)', t)
        states.append(page.evaluate('geometry()'))
        frames.append(pixels(page))
    for index in (0, 1):
        s = states[index]
        assert s['media']['x'] + s['media']['w'] / 2 == pytest.approx(w / 2)
        assert s['hidden'] == 'none'
        assert float(s['opacity']) == 0
    assert ImageChops.difference(frames[0], frames[1]).getbbox() is None
    page.evaluate('seek(0)')
    removed = page.evaluate('''() => {const e=els.metricContainer, next=e.nextSibling;
      e.remove(); const r=geometry().media; document.body.insertBefore(e,next); return r;}''')
    assert removed == states[0]['media']
    # Hidden container and child pixels are absent, not merely transparent slots.
    page.evaluate('els.metricContainer.remove()')
    assert ImageChops.difference(frames[0], pixels(page)).getbbox() is None
    page.evaluate('document.body.append(els.metricContainer)')
    axis = 'x' if w > h else 'y'
    assert states[3]['media'][axis] < states[2]['media'][axis] < states[0]['media'][axis]
    assert states[3]['media']['w'] < states[2]['media']['w'] < states[0]['media']['w']
    for s in states[3:]:
        a, b = s['media'], s['metric']
        for r in (a, b):
            assert r['x'] >= w * .05 and r['y'] >= h * .05
            assert r['x'] + r['w'] <= w * .95 and r['y'] + r['h'] <= h * .95
        assert a['x'] + a['w'] <= b['x'] or a['y'] + a['h'] <= b['y']
        assert s['hidden'] == 'block' and float(s['opacity']) == 1
    baseline = {}
    for t in (0, .2, .5, 1.5, 2.5):
        page.evaluate('t=>seek(t)', t)
        baseline[t] = (page.evaluate('geometry()'), pixels(page))
    for t in (0, .5, 2.5, 1.5, .2):
        page.evaluate('t=>seek(t)', t)
        assert page.evaluate('geometry()') == baseline[t][0]
        assert ImageChops.difference(pixels(page), baseline[t][1]).getbbox() is None
    sheet = Image.new('RGB', (480 * 5, round(h * 480 / w)))
    for i, frame in enumerate(frames):
        sheet.paste(frame.resize((480, sheet.height)), (i * 480, 0))
    sheet.save(artifacts / f'reflow-{name}-5frames.png')
    # Both orientations share the requested overview, with no dependency on test order.
    sheets = [Image.open(p).convert('RGB') for p in sorted(artifacts.glob('reflow-*-5frames.png'))]
    overview = Image.new('RGB', (2400, sum(s.height for s in sheets)), 'white')
    y = 0
    for s in sheets:
        overview.paste(s, (0, y)); y += s.height
    overview.save(artifacts / 'reflow-5frames.png')
    if os.environ.get('T7C_ARTIFACT_DIR'):
        frame_dir = tmp_path / 'frames'
        frame_dir.mkdir()
        for i in range(31):
            page.evaluate('t=>seek(t)', i / 10)
            pixels(page).save(frame_dir / f'{i:04d}.png')
        output = artifacts / f'reflow-{name}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '10', '-i', str(frame_dir / '%04d.png'),
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(output)], check=True)
        probe(output)


def test_mechanism_grayscale_structure(page, artifacts):
    images = []
    for name in ('default', 'producthunt', 'editorial-paper'):
        tokens = load_design_preset(ROOT, name)['tokens']
        css = ':root{' + ';'.join(f'{k}:{v}' for k, v in tokens.items()) + '}'
        page.evaluate('''async css => {
          document.head.querySelectorAll('style').forEach(e=>e.remove());
          const style=document.createElement('style'); style.textContent=css+`
          body{margin:0;background:var(--c-canvas);color:var(--c-ink);font-family:Arial}
          #root{position:absolute;left:40px;top:50px;width:880px;height:300px}
          #conclusion{position:absolute;left:100px;top:390px;width:760px;padding:20px;
            font-size:32px;font-weight:700;background:var(--c-card);border:0;
            border-radius:var(--el-radius);box-shadow:var(--el-shadow);border-top:var(--el-rule,0)}
          #marks{position:absolute;inset:0;pointer-events:none}`;
          document.head.append(style);
          document.body.innerHTML='<div id="host"></div><div id="conclusion">Result: one deterministic export</div><svg id="marks" width="960" height="540"></svg>';
          const template=document.createElement('template');
          template.innerHTML=await (await fetch('/modules/effects/flow-path/flow-path.html')).text();
          document.querySelector('#host').append(template.content.querySelector('template').content.cloneNode(true));
          document.querySelector('#root').style.cssText='position:absolute;inset:auto;left:40px;top:50px;width:880px;height:300px';
          window.inst=flow.init(document.querySelector('#root'),{params:{width:880,height:300},
            data:{nodes:[{id:'a',label:'Capture',at:0},{id:'b',label:'Transform',at:.1},{id:'c',label:'Export',at:.2}]},duration:3,gsap});
          inst.timeline.seek(3);
          // Composition-level theme treatment, using parsed shape tokens rather than colors.
          document.querySelectorAll('.fp-node > rect').forEach(e=>{
            e.style.rx='var(--el-radius)';
            e.style.filter='drop-shadow(0 var(--action-depth, 0px) 0 var(--c-ink))';
          });
          const tl=gsap.timeline(); markers.addHandDrawnMarker(tl,document.querySelector('#marks'),
            {kind:'underline',rect:{x:120,y:402,width:670,height:34},at:0,duration:.4,seed:det.hashString('mechanism')}); tl.seek(3);
        }''', css)
        page.evaluate('document.fonts.ready')
        strokes = page.evaluate('''() => [...document.querySelectorAll('.fp-node > rect, .fp-badge rect')].map(e=>({
          stroke:getComputedStyle(e).stroke,width:parseFloat(getComputedStyle(e).strokeWidth)}))''')
        assert strokes
        assert all(s['stroke'] == 'none' or s['width'] == 0 for s in strokes)
        assert page.evaluate("getComputedStyle(document.querySelector('#conclusion')).borderLeftWidth") == '0px'
        images.append(pixels(page))
    gray = [im.convert('L') for im in images]
    for i, j in ((0, 1), (0, 2), (1, 2)):
        # Edge maps reject a mere global luminance shift; >500 changed edge pixels
        # at >24 intensity makes shadows/rules/contours materially distinguishable.
        edge_diff = ImageChops.difference(gray[i].filter(ImageFilter.FIND_EDGES), gray[j].filter(ImageFilter.FIND_EDGES))
        edge_diff = edge_diff.crop((2, 2, edge_diff.width - 2, edge_diff.height - 2))
        assert sum(count for value, count in enumerate(edge_diff.histogram()) if value > 24) > 500
        assert ImageStat.Stat(ImageChops.difference(gray[i], gray[j])).mean[0] > 1
    sheet = Image.new('RGB', (960 * 3, 1080))
    for i in range(3):
        sheet.paste(images[i], (960 * i, 0)); sheet.paste(gray[i].convert('RGB'), (960 * i, 540))
    sheet.save(artifacts / 'grayscale-3themes.png')


@pytest.mark.parametrize('ident,kind,duration', [('flow-path', 'effects', '1.0'), ('crossfade', 'transitions', '0.8')])
def test_real_catalog_mp4(artifacts, ident, kind, duration):
    output = artifacts / f'{ident}-preview.mp4'
    result = subprocess.run([sys.executable, str(ROOT / 'scripts/module-catalog.py'), 'render-preview', ident,
                             '--kind', kind, '--output', str(output), '--duration', duration,
                             '--fps', '10', '--size', '960x540'], capture_output=True, text=True, timeout=180)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    assert all(report[k] is True for k in ('ffprobe_valid', 'deterministic', 'non_static', 'non_blank')), report
    stream = probe(output)
    assert (stream['width'], stream['height']) == (960, 540)
    decoded = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(output), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                             capture_output=True, check=True).stdout
    chunks = [decoded[i:i + 960 * 540] for i in range(0, len(decoded), 960 * 540)]
    assert len(set(chunks)) > 1
