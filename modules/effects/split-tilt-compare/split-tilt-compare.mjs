import { finiteWave, smoothstep } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline=gsap.timeline({paused:true});
  const q=s=>root.querySelector(s);
  let dead=false, render=()=>{};
  const ready=document.fonts.ready.then(()=>{
    if(dead) return;
root.dataset.portrait = String(params.layout === 'portrait' || params.height > params.width);
    const cards = [...root.querySelectorAll('.pos')];
    if (data.cards) cards.forEach((c,i) => { if(data.cards[i]) {c.querySelector('h2').textContent=data.cards[i].title;c.querySelector('p').textContent=data.cards[i].body;} });
    render = t => {
      const p=smoothstep(t/.55);
      q('.heading').style.transform=`translateY(${-24*(1-p)}px)`;
      cards.forEach((c,i)=>{const s=i===0?1:-1;const a=smoothstep((t-.1-i*.04)/.6);const y=finiteWave(t,{start:.65,duration:Math.max(.1,duration-.65),cycles:1,amplitude:9,phase:i ? Math.PI : 0}); c.style.transform=`translate(${s*-70*(1-a)}px,${y}px) scale(${.96+.04*a})`;c.querySelector('.tilt').style.transform=`rotateY(${params.mode==='flat'?0:s*12}deg)`;});
      root.querySelectorAll('.badge').forEach(b=>b.style.transform=`scale(${.8+.2*smoothstep((t-.85)/.3)})`);
    };
    render(0);
    const clock={t:0};
    timeline.fromTo(clock,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(clock.t)},0);
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
