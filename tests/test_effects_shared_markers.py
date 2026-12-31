"""Offline Chrome tests of finite text/annotation timelines and reverse seeks."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

import chrome_cdp
import pytest

ROOT = Path(__file__).resolve().parent.parent
pytestmark = pytest.mark.usefixtures('require_chrome')

# Small paused GSAP-contract driver: numeric proxy tweens, DOM y tweens and
# onUpdate. Each seek restores the original values before evaluating all ops.
TIMELINE = r"""
window.timeline = () => ({
 ops: [],
 fromTo(el, from, to, at) { this.ops.push({el,from,to,at}); return this; },
 seek(t) {
  const restored = new Map();
  for (const {el,from} of this.ops) for (const [k,v] of Object.entries(from)) {
   const keys = restored.get(el) || new Set(); restored.set(el,keys);
   if(keys.has(k)) continue; keys.add(k);
   if (el.nodeType) {if(k==='y') el.style.transform=`translateY(${v}px)`;}
   else el[k]=v;
  }
  for (const {el,from,to,at} of this.ops) {
   const p=Math.max(0,Math.min(1,(t-at)/to.duration));
   if (t<at) continue;
   for(const [k,v] of Object.entries(from)) {
    const value=v+(to[k]-v)*p;
    if(el.nodeType) {if(k==='y') el.style.transform=`translateY(${value}px)`;}
    else el[k]=value;
   }
  }
  for(const {to} of this.ops) to.onUpdate?.();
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
            page = session.browser.new_page(viewport={'width': 1200, 'height': 800})
            page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='domcontentloaded')
            page.evaluate(TIMELINE)
            page.evaluate("""async () => {
              window.k=await import('/modules/effects/shared/kinetic-text.mjs');
              window.m=await import('/modules/effects/shared/markers.mjs');
              await document.fonts.ready;
            }""")
            yield page
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_typing_typo_backspace_retype_random_seek(page):
    result = page.evaluate("""() => {
      document.body.innerHTML='<div id="text"></div><span id="cursor"></span>';
      const target=document.querySelector('#text'),cursor=document.querySelector('#cursor'),tl=timeline();
      k.buildDiscreteTyping(tl,target,[{at:0,text:'helo'},{at:1,text:'hel'},{at:2,text:'hello',accentRange:[3,5]},{at:3,text:'hello world'}],{cursorEl:cursor,cursorColors:{main:'black',accent:'red'},totalDuration:4});
      const snap=t=>{tl.seek(t);return [target.textContent,cursor.style.color,cursor.style.opacity]};
      const times=[0,.3,1,1.7,2,2.4,3,4], expected=times.map(snap);
      return {expected,back:[...times].reverse().map(snap).reverse(),random:[2.4,0,4,1,2].map(t=>[t,snap(t)])};
    }""")
    assert result['expected'] == result['back']
    assert [s[0] for s in result['expected']] == ['helo', 'helo', 'hel', 'hel', 'hello', 'hello', 'hello world', 'hello world']
    assert result['expected'][4][1] == 'red'
    assert result['expected'][6][1] == 'black'
    for t, snap in result['random']:
        assert snap == result['expected'][[0, .3, 1, 1.7, 2, 2.4, 3, 4].index(t)]


def test_flip_fixed_hash_and_final_lock(page):
    result = page.evaluate("""() => {
      const run=()=>{const el=document.createElement('div');document.body.append(el);const tl=timeline();
        k.buildHackerFlip3d(tl,el,{text:'HELLO WORLD',duration:1,stagger:.035});
        const snap=t=>{tl.seek(t);return [el.textContent,el.innerHTML]};
        return {mid:snap(.4),end:snap(2),back:snap(.4)};};return [run(),run()];
    }""")
    assert result[0]['mid'] == result[0]['back'] == result[1]['mid']
    assert result[0]['end'][0] == 'HELLO WORLD'
    assert result[0]['mid'][0] != 'HELLO WORLD'
    assert 'rotateX(0deg)' in result[0]['end'][1]


def test_ticker_locked_width_and_positions(page):
    result = page.evaluate("""() => {
      const el=document.createElement('span');document.body.append(el); const tl=timeline();
      const {track,rows,height}=k.buildVerticalTicker(tl,el,{items:['A','LONGEST WORD','BB'],holdDuration:.8,stepDuration:.35});
      return [0,1.15,2.3,0].map(t=>{tl.seek(t);return {width:el.getBoundingClientRect().width,y:new DOMMatrix(getComputedStyle(track).transform).m42,height};});
    }""")
    assert len({r['width'] for r in result}) == 1
    assert result[0]['width'] > 50
    assert [r['y'] for r in result] == pytest.approx([0, -result[0]['height'], -2*result[0]['height'], 0])


@pytest.mark.parametrize('kind', ['highlighter', 'circle', 'burst', 'underline', 'frame'])
def test_all_markers_render_and_reverse_to_zero(page, kind):
    result = page.evaluate("""kind => {
      document.body.innerHTML='<svg width="400" height="200"></svg>';
      const tl=timeline(),el=m.addHandDrawnMarker(tl,document.querySelector('svg'),{kind,rect:{x:40,y:40,width:160,height:60},at:1});
      const snap=t=>{tl.seek(t);return {visible:getComputedStyle(el).visibility,html:el.outerHTML,box:el.getBBox().width}};
      return {initial:snap(0),end:snap(2),back:snap(0)};
    }""", kind)
    assert result['initial'] == result['back']
    assert result['initial']['visible'] == 'hidden'
    assert result['end']['visible'] == 'visible'
    assert result['end']['box'] > 100


def test_tracking_exact_keyframes_no_fabricated_confidence(page):
    result = page.evaluate("""() => {
      const tl=timeline(),el=m.addAiTrackingBox(tl,document.body,{keyframes:[{at:0,x:10,y:20,width:100,height:50},{at:2,x:110,y:80,width:200,height:100}]});
      const snap=t=>{tl.seek(t);return [el.style.left,el.style.top,el.style.width,el.textContent]};
      const states=[0,1,2,0].map(snap);
      const tl2=timeline(),other=m.addAiTrackingBox(tl2,document.body,{keyframes:[{at:0,x:0,y:0,width:20,height:30}],confidence:.93});
      return {states,confidence:other.textContent,corners:el.children.length};
    }""")
    assert result['states'][0] == result['states'][3] == ['10px', '20px', '100px', 'TARGET']
    assert result['states'][1] == ['60px', '50px', '150px', 'TARGET']
    assert result['states'][2][:3] == ['110px', '80px', '200px']
    assert result['confidence'] == 'TARGET 93%'
    assert result['corners'] == 5


def test_click_compression_rebound_ripple_and_reverse(page):
    result = page.evaluate("""() => {
      const target=document.createElement('button');document.body.append(target);target.style.setProperty('--action-depth','8px');
      const tl=timeline(),{cursor,ripple}=m.addCursorClickRipple(tl,document.body,{from:{x:0,y:0},to:{x:100,y:50},targetEl:target});
      const snap=t=>{tl.seek(t);return {cursor:cursor.style.transform,target:target.style.transform,depth:target.style.getPropertyValue('--action-depth'),opacity:+ripple.style.opacity}};
      return {start:snap(0),pressed:snap(.64),wave:snap(.8),end:snap(2),back:snap(.2)};
    }""")
    assert 'scale(0.9)' in result['pressed']['target']
    assert 'scale(0.9)' in result['pressed']['cursor']
    assert result['wave']['opacity'] > 0
    assert result['end']['opacity'] == result['back']['opacity'] == 0
    assert result['end']['target'].strip() == 'scale(1)'
    assert result['start']['depth'] != result['pressed']['depth']


def test_shared_morph_baseline_and_reverse(page):
    result = page.evaluate("""() => {
      const el=document.createElement('div');el.style.width='600px';document.body.append(el);const tl=timeline();
      const {old,next,dx}=k.buildSharedTextMorph(tl,el,{fromParts:{before:'old ',shared:'CORE',after:' item'},toParts:{before:'much longer ',shared:'CORE',after:'!'},at:1});
      const snap=t=>{tl.seek(t);const r=old.shared.getBoundingClientRect();return [r.x,r.y,old.before.style.clipPath,next.before.style.clipPath]};
      return {dx,start:snap(0),end:snap(2),back:snap(0),destination:next.shared.getBoundingClientRect().x};
    }""")
    assert result['start'] == result['back']
    assert result['start'][1] == result['end'][1]
    assert result['end'][0] == pytest.approx(result['destination'], abs=.01)
