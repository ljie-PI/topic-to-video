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
incoming.style.opacity='1';
    const angle=p*Math.PI*2-Math.PI/2, dx=Math.cos(angle), dy=Math.sin(angle);
    const scale=50/Math.max(Math.abs(dx),Math.abs(dy));
    const end=[50+dx*scale,50+dy*scale];
    const corners=[[100,0],[100,100],[0,100],[0,0]];
    const pts=[[50,50],[50,0],...corners.filter((_,i)=>p>=(1+2*i)/8),end];
    while(pts.length<9) pts.push(end);
    incoming.style.clipPath=p===1?'none':`polygon(${pts.map(e=>e[0]+'% '+e[1]+'%').join(',')})`;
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
