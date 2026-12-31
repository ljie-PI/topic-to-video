import { addCursorClickRipple } from '../shared/markers.mjs';
import { smoothstep } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline=gsap.timeline({paused:true});
  const q=s=>root.querySelector(s);
  let dead=false, render=()=>{};
  const ready=document.fonts.ready.then(()=>{
    if(dead) return;
const pressAt=duration*.62, pressDuration=.14, complete=pressAt+pressDuration;
    addCursorClickRipple(timeline,q('.overlay'),{from:{x:1250,y:790},to:{x:1600,y:550},moveAt:pressAt-.5,moveDuration:.45,pressAt,pressDuration,targetEl:q('button')});
    const labels=data.steps??['Draft','Review','Approve'];
    render=t=>{q('.editor').style.transform=`scale(${.94+.06*smoothstep(t/.55)})`;q('.bar b').style.width=`${30+70*smoothstep(t/complete)}%`;root.querySelectorAll('.step').forEach((el,i)=>{const done=t>=[duration*.22,duration*.43,complete][i];el.dataset.state=done?'done':t>=i*duration*.2?'active':'pending';el.textContent=`${done?'✓':i+1} · ${labels[i]??''}`;});const done=t>=complete;q('button').textContent=done?'✓ Approved':data.action??'Approve release';q('button').style.background=done?'var(--c-positive)':'var(--c-focus)';q('.status').textContent=done?'Confirmed by you. Ready to deliver.':'Your decision stays final.';};
    render(0);
    const clock={t:0};
    timeline.fromTo(clock,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(clock.t)},0);
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
