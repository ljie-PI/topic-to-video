import { clamp01, smoothstep } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s);
  const timeline = gsap.timeline({paused:true});
  let dead = false;
  const end = Math.max(.01, Number(duration) || 3);
  const start=Number(params.start??0),finish=Number(params.end??100);
  const steps=data.stages||['Prepare','Measure','Review','Complete'];
  for(let n=-30;n<=150;n++){const el=document.createElement('div');el.className='tick'+(n%5===0?' major':'');el.textContent=n%5===0?String(n):'';q('.scale').append(el);}
  function seek(t) {
    if (dead) return;
    t = Math.max(0, Math.min(end, Number(t) || 0));
    const p = t / end;
    const value=start+(finish-start)*p;
    q('.reading').textContent=value.toFixed(Number(params.decimals??0))+(params.unit??'%');
    q('.stage').textContent=steps[Math.min(steps.length-1,Math.floor(p*steps.length))];
    q('.scale').style.transform=`translateX(${-(value+30)*36}px)`;
  }
  const ready = document.fonts.ready.then(() => { if (!dead) seek(0); });
  return {timeline, ready, seek, destroy() { if(dead)return; dead=true;timeline.kill();root.replaceChildren(); }};
}
