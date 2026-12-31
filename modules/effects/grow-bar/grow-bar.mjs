import {clamp01, smoothstep, finiteWave} from '../shared/deterministic.mjs';
// All rendered state is recomputed from local seconds, including backward seeks.
export function init(root, {params = {}, data = {}, duration = 3, gsap} = {}) {
  const q = s => root.querySelector(s), qa = s => [...root.querySelectorAll(s)];
  const stage = q('.stage');
  stage.style.transform = `scale(${Math.min((root.clientWidth || 1920)/1920, (root.clientHeight || 1080)/1080)})`;
  const end = Math.max(.01, Number(duration) || 3);
  const timeline = gsap?.timeline({paused:true});
  let dead = false;
  const out = p => 1 - (1-clamp01(p))**3;
  const back = p => {const x=clamp01(p)-1; return 1+2.6*x*x*x+1.6*x*x;};
  const reveal = (el,t,at,span=.32,dy=50) => {const u=clamp01((t-at)/span),p=1-(1-u)**4;el.style.opacity=String(p);el.style.transform=`translateY(${dy*(1-p)}px)`;};
  function seek(t) {
    if(dead)return;
    t=Math.max(0,Math.min(end,Number(t)||0));
qa('.bar').forEach((el,i)=>{const target=[44,72,96][i],p=out((t-.08-i*.06)/.42);el.style.width=`${Math.round(1100*target*p/100)}px`;el.style.background=i===2?'#c9ec93':'#6dada7';qa('.value')[i].textContent=`${Math.round(target*p)}%`;});
  }
  seek(0);
  return {timeline, ready:document.fonts.ready, seek, destroy(){if(dead)return;dead=true;timeline?.kill();root.replaceChildren();}};
}
