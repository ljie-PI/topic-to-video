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
qa('.blob').forEach((el,i)=>{const x=finiteWave(t,{duration:12,amplitude:65,phase:i*Math.PI,fadeEdge:0});const y=finiteWave(t,{duration:15,amplitude:55,phase:i*Math.PI,fadeEdge:0});el.style.transform=`translate(${x}px,${y}px)`;});
  }
  seek(0);
  return {timeline, ready:document.fonts.ready, seek, destroy(){if(dead)return;dead=true;timeline?.kill();root.replaceChildren();}};
}
