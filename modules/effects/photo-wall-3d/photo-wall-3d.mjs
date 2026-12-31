import { clamp01, smoothstep } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s);
  const timeline = gsap.timeline({paused:true});
  let dead = false;
  const end = Math.max(.01, Number(duration) || 3);
  const labels=data.cards||['Research / 01','Design / 02','Storyboard / 03','Motion / 04'];
  const cols=Array.from({length:4},(_,i)=>{const el=document.createElement('div');el.className='column';
    for(let n=0;n<12;n++){const card=document.createElement('div');card.className='card';card.textContent=labels[((n+i)%4)%labels.length];card.style.background=['var(--c-focus)','var(--c-ink2)','var(--c-ink)','var(--c-info, var(--c-focus))'][(n+i)%4];for(let b=0;b<3;b++){const bar=document.createElement('div');bar.className='bar';bar.style.width=(85-b*17)+'%';card.append(bar);}el.append(card);}q('.wall').append(el);return el;});
  function seek(t) {
    if (dead) return;
    t = Math.max(0, Math.min(end, Number(t) || 0));
    const p = t / end;
    const period=4*264;
    cols.forEach((el,i)=>{const speed=Number(params.speeds?.[i]??(100+i*25));const direction=Number(params.directions?.[i]??(i%2?-1:1));const offset=((t*speed*direction)%period+period)%period;el.style.transform=`translateY(${-offset}px)`;});
  }
  const ready = document.fonts.ready.then(() => { if (!dead) seek(0); });
  return {timeline, ready, seek, destroy() { if(dead)return; dead=true;timeline.kill();root.replaceChildren(); }};
}
