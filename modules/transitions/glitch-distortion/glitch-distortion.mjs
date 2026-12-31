import { applyRegionBox, buildLayerContent, clamp, num, resolveRegion } from '../shared/transition-region.mjs';

export function init(root, { params = {}, data = {}, duration = 1, gsap } = {}) {
  if (!gsap) throw new Error('Caller-provided GSAP is required');
  const region = resolveRegion(root, params);
  const stage = root.querySelector('.t12-stage');
  const old = stage.querySelector('.t12-old');
  const incoming = stage.querySelector('.t12-new');
  applyRegionBox(stage, region);
  stage.style.perspective = `${Math.max(region.width,region.height)*1.3}px`;
  const mediaReady = [], cleanups = [];
  const payload = data || {};
  old.appendChild(buildLayerContent(payload.outgoing ?? payload.from ?? { html: '<div class="t12-card"><small>01 / OVERVIEW</small><strong>See the whole picture</strong><span>Context becomes a clear next step.</span></div>' }, { mediaReady, cleanups }));
  incoming.appendChild(buildLayerContent(payload.incoming ?? payload.to ?? { html: '<div class="t12-card"><small>02 / NEXT CHAPTER</small><strong>Discover the detail</strong><span>A new perspective, precisely in focus.</span></div>' }, { mediaReady, cleanups }));
  const blocks = [];
  const fx=document.createElement('div'), extra=document.createElement('div');
  for(const el of [fx,extra]) {Object.assign(el.style,{position:'absolute',inset:'0',pointerEvents:'none',zIndex:'3'}); stage.appendChild(el); blocks.push(el);}


  const third=fx.cloneNode(); stage.appendChild(third); blocks.push(third);
  // Spectral copies are owned snapshots, never additional borrowed originals.
  for (const [i,b] of blocks.entries()) {
    for (const source of [old,incoming]) {
      const copy=source.cloneNode(true);
      copy.removeAttribute('id'); copy.querySelectorAll('[id]').forEach(n=>n.removeAttribute('id'));
      b.appendChild(copy);
    }
    b.style.filter=`sepia(1) saturate(8) hue-rotate(${[310,70,190][i]}deg)`;
  }
  const at = Math.max(0,num(params.at,0));
  const seconds = Math.max(.08,num(params.duration,duration > 0 ? duration : 1));
  const state = { p: 0 };
  let dead = false;
  function draw() {
    if (dead) return;
    const p0 = clamp(state.p);
    const p = p0*p0*(3-2*p0);
    for (const layer of [old,incoming]) {
      layer.style.transform = 'none'; layer.style.filter = 'none';
      layer.style.clipPath = 'none'; layer.style.zIndex = '';
    }
    old.style.opacity = '1'; incoming.style.opacity = '0';
    for(const b of blocks) b.style.opacity='1';
const mode=params.mode || 'glitch', env=Math.sin(p*Math.PI), seq=[0,7,-4,9,-8,3,-6,5];
    const j=seq[Math.min(7,Math.floor(p*8))]*region.width*.004*env;
    old.style.opacity=p<.5?'1':'0'; incoming.style.opacity=p>=.5?'1':'0';
    const active=p<.5?old:incoming;
    active.style.transform=mode==='ripple'?`translateX(${Math.sin(p*40)*region.width*.015*env}px) scale(${1+.04*env*Math.sin(p*32)})`:`translate(${j}px,${mode==='vhs'?j*.15:0}px)`;
    active.style.filter=mode==='ripple'?`blur(${env*3}px)`:'none';
    for (const [i,b] of blocks.entries()) {const shift=mode==='chromatic'?(i-1)*region.width*.04*env:j*(i%2?1:-1); b.children[0].style.opacity=p<.5?'1':'0'; b.children[1].style.opacity=p>=.5?'1':'0'; b.style.opacity=String(env*.3); b.style.transform=`translateX(${shift}px)`; b.style.background=`var(--c-${['focus','chrome','surface'][i%3]})`; b.style.clipPath=mode==='vhs'?`inset(${i*5}% 0 ${95-i*5}% 0)`:`inset(${i*30}% 0 ${60-i*30}% 0)`;}
    if (p===1) { old.style.opacity='0'; incoming.style.opacity='1'; incoming.style.filter='none'; }
  }
  const timeline = gsap.timeline({ paused: true });
  timeline.fromTo(state, { p: 0 }, { p: 1, duration: seconds, ease: 'none', onUpdate: draw }, at);
  draw();
  return {
    timeline,
    ready: Promise.all([document.fonts.ready,...mediaReady]).then(() => undefined),
    seek(t) { if (!dead) { timeline.seek(Math.max(0,num(t,0)),false); state.p=clamp((num(t,0)-at)/seconds); draw(); } },
    destroy() { if (dead) return; dead=true; timeline.kill(); cleanups.forEach(fn=>fn()); old.replaceChildren(); incoming.replaceChildren(); blocks.forEach(b=>b.remove()); }
  };
}
export default init;
