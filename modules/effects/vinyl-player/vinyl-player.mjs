import { clamp01, smoothstep } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s);
  const timeline = gsap.timeline({paused:true});
  let dead = false;
  const end = Math.max(.01, Number(duration) || 3);
  for(let r=100;r<245;r+=9){const ring=document.createElementNS('http://www.w3.org/2000/svg','path');ring.setAttribute('d',`M${260-r} 260 a${r} ${r} 0 1 0 ${2*r} 0 a${r} ${r} 0 1 0 ${-2*r} 0 M${262-r} 260 a${r-2} ${r-2} 0 1 1 ${2*r-4} 0 a${r-2} ${r-2} 0 1 1 ${4-2*r} 0`);ring.setAttribute('fill','var(--c-ink2)');ring.setAttribute('fill-rule','evenodd');q('.grooves').append(ring);}
  root.querySelectorAll('.marquee span').forEach(el=>el.textContent=data.title||'Field notes — a quiet afternoon');
  let width=900;document.fonts.ready.then(()=>{if(!dead)width=q('.marquee span').getBoundingClientRect().width;});
  function seek(t) {
    if (dead) return;
    t = Math.max(0, Math.min(end, Number(t) || 0));
    const p = t / end;
    q('.disc').style.transformOrigin='260px 260px';q('.disc').style.transform=`rotate(${t*Number(params.rpm||33.333)*6}deg)`;
    q('.marquee').style.transform=`translateX(${-((t*Number(params.marqueeSpeed||110))%width)}px)`;
    q('.fill').style.transform=`scaleX(${p})`;q('.time').textContent=`${t.toFixed(1)} / ${end.toFixed(1)} s`;
  }
  const ready = document.fonts.ready.then(() => { if (!dead) seek(0); });
  return {timeline, ready, seek, destroy() { if(dead)return; dead=true;timeline.kill();root.replaceChildren(); }};
}
