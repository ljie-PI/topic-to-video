"""T16: real-browser variants, scoped geometry, restoration and rendered artifacts."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
import chrome_cdp
from test_transitions_browser import serve_transitions_fixture, ROOT

pytestmark = pytest.mark.usefixtures('require_chrome')
MODULES = ['card-morph-anchor','squeeze','shutter','clock-wipe','gravity-drop','morph-circle','glitch-distortion','light-burn','seam-open']
VARIANTS = {
 'card-morph-anchor': [{'scope': s} for s in ['intra-scene','cross-scene']],
 'glitch-distortion': [{'mode': s} for s in ['glitch','chromatic','ripple','vhs']],
 'light-burn': [{'mode': s} for s in ['leak','overexpose','film-burn','page-burn']],
 'seam-open': [{'axis':'diagonal'}],
}

@pytest.mark.parametrize('name', MODULES)
def test_browser_contract(tmp_path, name):
    with serve_transitions_fixture(tmp_path) as url, chrome_cdp.launch_isolated() as session:
        page = session.browser.new_page(viewport={'width': 1920, 'height': 1080})
        page.goto(url)
        result = page.evaluate('''async ({name,variants}) => {
          const mod=await import(`./transitions/${name}/${name}.mjs`);
          const text=await (await fetch(`./transitions/${name}/${name}.html`)).text();
          const tpl=new DOMParser().parseFromString(text,'text/html').querySelector('template');
          const host=document.querySelector('#host');
          const parent=document.querySelector('#borrowed-origin');
          const before=parent.innerHTML;
          for (const region of [null,{x:120,y:140,width:1120,height:680}]) {
            for (const variant of variants) {
              host.replaceChildren(tpl.content.cloneNode(true));
              const root=host.querySelector('#root');
              const inst=mod.init(root,{params:{...variant,...(region?{region}:{}),duration:1},data:{from:parent.children[0],to:parent.children[1]},duration:1,gsap:window.gsap});
              await inst.ready;
              const stage=root.querySelector('.t12-stage, #so-stage');
              const r=stage.getBoundingClientRect();
              const expected=region || {x:0,y:0,width:1920,height:1080};
              for(const k of ['x','y','width','height']) if(r[k]!==expected[k]) throw Error('geometry '+k);
              if(getComputedStyle(stage).overflow!=='hidden') throw Error('unclipped');
              const snapshots=new Map();
              for(const t of [0,.23,.5,.77,1]) {inst.seek(t); snapshots.set(t,stage.innerHTML);}
              if(snapshots.get(0)===snapshots.get(.5)) throw Error('static');
              for(const t of [1,.77,.23,.5,0]) {inst.seek(t); if(stage.innerHTML!==snapshots.get(t)) throw Error('reverse mismatch '+t);}
              inst.destroy(); inst.destroy();
              if(parent.innerHTML!==before) throw Error('borrowed order not restored');
              if(root.querySelector('.t12-old, #so-halves').children.length) throw Error('owned content remains');
            }
          }
          // HTML and media descriptors use the same content adapter as borrowed nodes.
          host.replaceChildren(tpl.content.cloneNode(true));
          const inst=mod.init(host.querySelector('#root'),{data:{outgoing:{html:'<b>HTML</b>'},incoming:{src:'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/%3E'}},gsap:window.gsap});
          await inst.ready; inst.seek(.5); inst.destroy();
          return true;
        }''', {'name': name, 'variants': VARIANTS.get(name, [{}])})
        assert result


def run_cli(*args):
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts/module-catalog.py'), *args], capture_output=True, text=True, timeout=180)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return json.loads(proc.stdout)


@pytest.mark.parametrize('name', MODULES)
def test_render_preview(tmp_path, name):
    report=run_cli('render-preview',name,'--kind','transitions','--output',str(tmp_path / (name+'.mp4')),'--duration','1.5','--fps','10','--size','640x360')
    assert all(report[k] is True for k in ['success','ffprobe_valid','deterministic','non_static','non_blank']), report


def test_overlay_guardrails():
    import importlib.util
    spec=importlib.util.spec_from_file_location('composition_t16',ROOT/'scripts/check-composition.py')
    checker=importlib.util.module_from_spec(spec); spec.loader.exec_module(checker)
    regions=checker.RegionIndex({'regions':[
      {'id':'content','kind':'content','rect':{'x':0,'y':0,'width':1920,'height':900}},
      {'id':'caption','kind':'reserved','widget':'caption','rect':{'x':0,'y':900,'width':1920,'height':180}},
    ]})
    el={'selector':'.overlay','tag':'div','rect':{'x':0,'y':0,'width':1920,'height':1080},'surface':True,'ownText':False,'text':'','overlay_scope':'full-canvas'}
    assert checker.check_reserved_intrusion(el,None,regions)==[]
    assert checker.check_region_containment(el,None,regions) is None
    for changes in [{'overlay_scope':None},{'ownText':True,'text':'Readable body'},{'overlay_text':'Nested body'}]:
        bad={**el,**changes}
        assert checker.check_reserved_intrusion(bad,None,regions)
        assert checker.check_region_containment(bad,None,regions)
    # Exercise the actual browser snapshot transport, not just fabricated metadata.
    with chrome_cdp.launch_isolated() as session:
        page=session.browser.new_page(viewport={'width':1920,'height':1080})
        page.set_content('''<style>body{margin:0}.overlay{position:absolute;inset:0;background:#ffe}</style>
          <div class="overlay" id="visual" data-overlay-scope="full-canvas"></div>
          <div class="overlay" id="nested" data-overlay-scope="full-canvas"><span>Readable body</span></div>
          <div class="overlay" id="ordinary"></div>''')
        snapshots=page.evaluate(checker.load_snapshot_js(), {'checks':[{'time':0,'scene_id':'s1'}]})
        elements={el['id']:el for el in snapshots[0]['elements'] if el.get('id')}
        assert checker.check_reserved_intrusion(elements['visual'],None,regions)==[]
        assert checker.check_region_containment(elements['visual'],None,regions) is None
        for name in ['nested','ordinary']:
            assert checker.check_reserved_intrusion(elements[name],None,regions)
            assert checker.check_region_containment(elements[name],None,regions)
