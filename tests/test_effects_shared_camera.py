"""Real Chrome geometry/SVG checks for the dependency-free shared helpers.

The small injected paused timeline implements the helpers' fromTo contract,
replaying from original inline styles on every seek (including backward seeks).
No CDN, wall clock, or animation ticker is involved.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

import pytest
import chrome_cdp

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.usefixtures('require_chrome')

TIMELINE = r"""
window.timeline = () => ({
  ops: [], initial: new Map(),
  fromTo(el, from, to, at) {
    if (!this.initial.has(el)) this.initial.set(el, el.style.cssText);
    this.ops.push({el, from, to, at}); return this;
  },
  seek(t) {
    const transforms = new Map();
    for (const [el, style] of this.initial) el.style.cssText = style;
    for (const {el, from, to, at} of this.ops) {
      if (t < at) continue;
      const p = to.duration ? Math.max(0, Math.min(1, (t-at)/to.duration)) : 1;
      for (const k of Object.keys(from)) {
        const v = from[k] + (to[k]-from[k])*p;
        if (['x','y','scale'].includes(k)) {
          const tr = transforms.get(el) || {x:0,y:0,scale:1};
          tr[k] = v; transforms.set(el,tr);
          el.style.transform = `translate(${tr.x}px,${tr.y}px) scale(${tr.scale})`;
        } else el.style[k] = String(v);
      }
    }
    return this;
  }
});
"""


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


@pytest.fixture
def page():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with chrome_cdp.launch_isolated() as session:
            browser_page = session.browser.new_page(viewport={'width': 1200, 'height': 800})
            browser_page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='domcontentloaded')
            browser_page.evaluate(TIMELINE)
            browser_page.evaluate("""async () => {
              window.cam = await import('/modules/effects/shared/camera.mjs');
              window.det = await import('/modules/effects/shared/deterministic.mjs');
              await document.fonts.ready;
            }""")
            yield browser_page
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_target_zoom_geometry_reset_and_preview_scale(page):
    result = page.evaluate(r"""() => {
      document.body.innerHTML = `<div id="stage" style="position:absolute;left:45px;top:33px;width:800px;height:500px;transform:scale(.8);transform-origin:0 0">
        <div id="outer" style="position:absolute;inset:0"><div id="inner" style="position:absolute;inset:0">
        <div id="target" style="position:absolute;left:510px;top:95px;width:150px;height:80px">Asymmetric</div>
        </div></div></div>`;
      const [stage,outer,inner,target] = ['stage','outer','inner','target'].map(id=>document.getElementById(id));
      let calls = 0;
      const original = target.getBoundingClientRect.bind(target);
      target.getBoundingClientRect = () => { calls++; return original(); };
      const measured = cam.measureTargetOffset(target,stage,{width:800,height:500});
      const tl = timeline();
      cam.buildTargetZoom(tl,{outerEl:outer,innerEl:inner,...measured,scale:measured.maxScale,at:1,duration:1,ease:'none',resetAt:3,resetDuration:1});
      const snap = t => {
        tl.seek(t);
        const r=original(), s=stage.getBoundingClientRect();
        return {cx:r.x+r.width/2-(s.x+s.width/2),cy:r.y+r.height/2-(s.y+s.height/2),w:r.width/s.width,h:r.height/s.height,style:outer.style.cssText+inner.style.cssText};
      };
      const initial=snap(0), focused=snap(2), reset=snap(4), back=snap(0), again=snap(2);
      return {measured,calls,initial,focused,reset,back,again};
    }""")
    assert result['calls'] == 1
    assert result['measured']['offsetX'] == pytest.approx(185)
    assert abs(result['focused']['cx']) <= 2
    assert abs(result['focused']['cy']) <= 2
    assert max(result['focused']['w'], result['focused']['h']) == pytest.approx(.88)
    assert result['back'] == result['initial']
    assert result['again'] == result['focused']
    assert result['reset']['cx'] == pytest.approx(result['initial']['cx'])
    assert result['reset']['cy'] == pytest.approx(result['initial']['cy'])


def test_reflow_full_state_random_seek(page):
    result = page.evaluate(r"""() => {
      document.body.innerHTML='<div id="m"></div><div id="c"><div id="n"></div></div>';
      const els={media:document.querySelector('#m'),metric:document.querySelector('#n'),metricContainer:document.querySelector('#c')};
      const solo={media:{x:400,y:250,scale:1,width:400,height:240}};
      const pair={media:{x:240,y:250,scale:.7,width:400,height:240},metric:{x:620,y:250,scale:1,width:160,height:90}};
      const snap=t=>{
        const pose=cam.poseAt(t,2,2,solo,pair); cam.applyReflowPose(els,pose);
        const r=els.media.getBoundingClientRect();
        return {pose,cx:r.x+r.width/2,w:r.width,styles:Object.values(els).map(e=>e.style.cssText),hidden:getComputedStyle(els.metricContainer).display};
      };
      const first=snap(0), before=snap(1.9), mid=snap(3), end=snap(4);
      snap(2.7); snap(6); const back=snap(0), midAgain=snap(3);
      return {first,before,mid,end,back,midAgain};
    }""")
    assert result['first'] == result['before'] == result['back']
    assert result['first']['cx'] == pytest.approx(400)
    assert result['first']['hidden'] == 'none'
    assert result['mid']['cx'] == pytest.approx(320)
    assert result['mid']['w'] == pytest.approx(340)
    assert result['mid']['pose']['metric']['opacity'] == .5
    assert result['end']['cx'] == pytest.approx(240)
    assert result['end']['w'] == pytest.approx(280)
    assert result['end']['hidden'] == 'block'
    assert result['midAgain'] == result['mid']


def test_prng_hash_and_finite_wave(page):
    result = page.evaluate(r"""() => {
      const a=det.createPrng(42),b=det.createPrng(42),c=det.createPrng(43);
      const aa=Array.from({length:100},()=>a()),bb=Array.from({length:100},()=>b()),cc=Array.from({length:100},()=>c());
      const options={start:2,duration:4,cycles:2,amplitude:3};
      return {aa,bb,cc,hashes:[det.hashString('文本abc'),det.hashString('文本abc'),det.hashString('文本abc',1)],
        outside:[-2,0,2,6,9].map(t=>det.finiteWave(t,options)),
        sums:[2.01,2.4,3.3,4.2,5.99].map(t=>det.finiteWave(t,options)+det.finiteWave(t,{...options,phase:Math.PI})),
        edge:det.finiteWave(2.00001,options),
        math:[det.clamp01(-1),det.clamp01(2),det.lerp(2,6,.5),det.smoothstep(.5)]};
    }""")
    assert result['aa'] == result['bb'] != result['cc']
    assert all(0 <= x < 1 for x in result['aa'])
    assert result['hashes'][0] == result['hashes'][1] != result['hashes'][2]
    assert result['outside'] == [0] * 5
    assert result['sums'] == pytest.approx([0] * 5, abs=1e-14)
    assert abs(result['edge']) < 1e-10
    assert result['math'] == [0, 1, 4, .5]


def test_svg_path_draw_forward_backward_and_reverse(page):
    result = page.evaluate(r"""() => {
      document.body.innerHTML='<svg><path d="M 10 10 L 110 10 L 110 110 Z" fill="none" stroke="black"/></svg>';
      const path=document.querySelector('path'), length=det.preparePathDraw(path);
      const prepared=[parseFloat(path.style.strokeDasharray),parseFloat(path.style.strokeDashoffset)];
      const samples=[];
      for (const reverse of [false,true]) {
        const tl=timeline(); det.addPathDraw(tl,path,{at:1,duration:2,ease:'none',reverse});
        samples.push([0,1,2,3,2,1,0].map(t=>{tl.seek(t);return parseFloat(getComputedStyle(path).strokeDashoffset)/length;}));
      }
      return {length,prepared,samples};
    }""")
    assert result['length'] > 300
    # Chrome serializes CSS numbers to six significant digits.
    assert result['prepared'] == pytest.approx([result['length']] * 2, rel=1e-5)
    assert result['samples'][0] == pytest.approx([1, 1, .5, 0, .5, 1, 1], abs=1e-5)
    assert result['samples'][1] == pytest.approx([-1, -1, -.5, 0, -.5, -1, -1], abs=1e-5)


def test_multiphase_and_cursor_only_touch_content(page):
    result = page.evaluate(r"""() => {
      document.body.innerHTML='<div id="viewport"><div id="camera"></div><div class="vignette" style="opacity:.4"></div></div>';
      const el=document.querySelector('#camera'),overlay=document.querySelector('.vignette');
      const before=overlay.style.cssText,tl=timeline();
      cam.buildMultiPhaseCamera(tl,el,[{duration:1,scale:.8},{duration:1,scale:1},{duration:1,scale:1.2,x:30,y:-20}]);
      tl.seek(3);const end=el.style.transform;tl.seek(0);const initial=el.style.transform;
      el.style.transform='';const follow=timeline();
      cam.buildCursorFollowCamera(follow,el,[{at:4,x:100,y:20,duration:1},{at:6,x:150,y:30,duration:1}]);
      follow.seek(3);const still=el.style.transform;follow.seek(7);const tracked=el.style.transform;follow.seek(3);
      return {before,after:overlay.style.cssText,end,initial,still,tracked,back:el.style.transform,overflow:el.parentElement.style.overflow};
    }""")
    assert result['before'] == result['after']
    assert result['overflow'] == 'hidden'
    assert result['end'] == 'translate(30px, -20px) scale(1.2)'
    assert result['initial'] == 'translate(0px, 0px) scale(1)'
    assert result['still'] == result['back'] == ''
    assert result['tracked'] == 'translate(-150px, -30px) scale(1)'
