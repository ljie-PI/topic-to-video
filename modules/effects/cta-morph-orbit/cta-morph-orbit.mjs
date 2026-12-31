import { addCursorClickRipple } from '../shared/markers.mjs';
import { clamp01 as c, smoothstep as s, finiteWave } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s), all = s => [...root.querySelectorAll(s)];
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    const orbit = params.mode === 'orbit-collapse';
    q('.button').textContent = data.cta || 'Try the demo';
    q('.badge').textContent = data.logo || 'GO';
    const click=duration*.62, moveAt=duration*.40, moveDuration=click-moveAt;
    addCursorClickRipple(timeline,q('.overlay'),{ from:{x:1700,y:900},to:{x:1040,y:570}, moveAt,moveDuration,pressAt:click,pressDuration:duration*.05,targetEl:q('.button') });
    const render = t => {
      const u=t/duration, swap=s((u-.25)/.17), collapse=s((u-.67)/.16);
      const wave=finiteWave(t,{start:0,duration:duration*.25,cycles:1,amplitude:8});
      q('.hero').style.opacity=String(orbit?0:1-swap);
      q('.hero').style.transform=`translateY(${wave}px) scale(${1-.8*swap})`;
      q('.cta').style.opacity=String(orbit?1:swap);
      q('.cta').style.transform=`scale(${orbit?1:.2+.8*swap})`;
      if(orbit) q('.cta').style.opacity=String(1-collapse);
      all('.icon-pos').forEach((el,i)=>{
        const a=i*Math.PI/3+u*1.6, z=Math.sin(a), r=1-collapse;
        el.style.transform=`perspective(1400px) translate3d(${Math.cos(a)*610*r}px,${z*240*r}px,${z*160*r}px) scale(${(.8+.2*z)*r})`;
        el.style.zIndex=String(Math.round(5+z*4));
        el.style.opacity=String(orbit?1-collapse:0);
      });
      const demo=orbit?s((u-.80)/.14):0;
      q('.demo').style.opacity=String(demo);
      q('.demo').style.transform=`scale(${.3+.7*demo})`;
    };
    const state = { t: 0 };
    timeline.fromTo(state, { t: 0 }, { t: duration, duration, ease: 'none', immediateRender: false, onUpdate: () => render(state.t) }, 0);
    render(0);
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
