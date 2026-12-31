import { clamp01, smoothstep } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s);
  const timeline = gsap.timeline({paused:true});
  let dead = false;
  const end = Math.max(.01, Number(duration) || 3);
  const ns='http://www.w3.org/2000/svg';const bubbles=Array.from({length:18},(_,i)=>{const el=document.createElementNS(ns,'circle');el.setAttribute('class','water');el.setAttribute('r',String(8+i%4*5));q('.bubbles').append(el);return el;});
  function seek(t) {
    if (dead) return;
    t = Math.max(0, Math.min(end, Number(t) || 0));
    const p = t / end;
    const frequency=Number(params.frequency||1.3),amplitude=Number(params.amplitude||45);
    const center=330+55*Math.sin(t*.8);const head=1120+80*Math.sin(t*.6);
    const spine=Array.from({length:32},(_,i)=>{const u=i/31;return {x:head-u*620,y:center+amplitude*u*u*Math.sin(t*frequency*Math.PI*2-u*9),r:Math.max(7,95*Math.sin(Math.PI*(.18+.82*u))*(1-u*.7))};});
    const upper=spine.map(s=>`${s.x},${s.y-s.r}`),lower=[...spine].reverse().map(s=>`${s.x},${s.y+s.r}`);
    q('.body').setAttribute('d','M'+upper.join(' L')+' L'+lower.join(' L')+'Z');
    const tail=spine.at(-1);q('.fin').setAttribute('d',`M${tail.x+18},${tail.y} L${tail.x-110},${tail.y-80} Q${tail.x-70},${tail.y} ${tail.x-110},${tail.y+80}Z M${head-200},${center+20} l-80,95 l-40,-120Z`);
    q('.eye').setAttribute('cx',String(head-30));q('.eye').setAttribute('cy',String(center-28));
    bubbles.forEach((el,i)=>{el.setAttribute('cx',String((i*137+30)%1640));el.setAttribute('cy',String(((i*97-t*(22+i))%660+660)%660));});
  }
  const ready = document.fonts.ready.then(() => { if (!dead) seek(0); });
  return {timeline, ready, seek, destroy() { if(dead)return; dead=true;timeline.kill();root.replaceChildren(); }};
}
