"""T12: real-browser variants, scoped geometry, restoration and rendered artifacts."""
import json
import subprocess
import sys
from pathlib import Path

import pytest
import chrome_cdp
from test_transitions_browser import serve_transitions_fixture, ROOT

pytestmark = pytest.mark.usefixtures('require_chrome')
MODULES = ['push', 'iris', 'zoom-transition', 'color-blocks', 'card-flip-3d', 'blur-whip', 'blur-dissolve']
VARIANTS = {
    'push': [{'direction': d, 'elastic': e} for d in ['left', 'right', 'up', 'down'] for e in [False, True]],
    'iris': [{'shape': s} for s in ['circle', 'diamond']],
    'zoom-transition': [{'mode': s} for s in ['through', 'out']],
    'blur-whip': [{'mode': s} for s in ['through', 'directional']],
    'blur-dissolve': [{'mode': s} for s in ['blur-scale', 'focus-pull', 'color-dip']],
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
              const stage=root.querySelector('.t12-stage');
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
              if(root.querySelector('.t12-old').children.length) throw Error('owned content remains');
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
def test_real_mp4_and_preview_strip(tmp_path: Path, name):
    report = run_cli('render-preview', name, '--kind', 'transitions', '--output', str(tmp_path / f'{name}.mp4'), '--duration', '1.0', '--fps', '10', '--size', '640x360')
    assert all(report[k] is True for k in ['ffprobe_valid', 'deterministic', 'non_static', 'non_blank']), report
    output = tmp_path / f'{name}.png'
    run_cli('preview-transition', name, '--output', str(output), '--steps', '6', '--cell-width', '320')
    from PIL import Image, ImageChops
    with Image.open(output) as image:
        assert image.format == 'PNG'
        assert image.width == 3 * 320 + 4 * 6
        # Contact sheet uses three columns, six-pixel gutters and timestamp bars.
        cell_h = 180
        row_pitch = (image.height - 6) // 2
        cells = [image.crop((6 + (i % 3)*326, 6 + (i // 3)*row_pitch + 28,
                             326 + (i % 3)*326, 6 + (i // 3)*row_pitch + 28 + cell_h)).convert('RGB') for i in range(6)]
        assert any(ImageChops.difference(cells[0], c).getbbox() for c in cells[1:])
