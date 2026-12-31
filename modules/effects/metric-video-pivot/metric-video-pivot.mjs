import { poseAt, applyReflowPose } from '../shared/camera.mjs';
import { smoothstep } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline=gsap.timeline({paused:true});
  const q=s=>root.querySelector(s);
  let dead=false, render=()=>{};
  const ready=document.fonts.ready.then(()=>{
    if(dead) return;
const W=params.width??1920,H=params.height??1080;
    const metric=q('.metric'), media=q('.media');
    const value=data.value===undefined?'2.4×':data.value;
    for(let i=7;i>=0;i--){const el=document.createElement('span');el.textContent=String(value??'');el.style.transform=`translate(${i*3}px,${i*3}px)`;el.style.color=i?'var(--c-focus-tint)':'var(--c-focus)';q('.depth').append(el);}
    const solo={media:{x:W/2,y:H/2,scale:1,width:1160,height:620},metric:null};
    const pair={media:{x:620,y:H/2,scale:.76,width:1160,height:620},metric:{x:1470,y:H/2,scale:1,width:570,height:380}};
    const cue=params.cue??duration*.27, shift=duration*.18, closingAt=duration*.7;
    const statement=data.statement??'Less friction. More possibility.';
    render=t=>{const pose=poseAt(t,cue,shift,solo,value===null?null:pair);applyReflowPose({media,metric,metricContainer:q('.metric-layer')},pose);const end=value!==null?smoothstep((t-closingAt)/.22):0;media.style.opacity=String(1-end);metric.style.opacity=String((pose.metric ? (pose.metric.opacity??1) : 0)*(1-end));q('.closing').style.display=end>0?'grid':'none';q('.closing').style.opacity=String(end);q('.statement').textContent=statement.slice(0,Math.floor(smoothstep((t-closingAt-.12)/Math.max(.1,duration*.12))*statement.length));q('.media .bar b').style.width=`${45+40*smoothstep(t/duration)}%`;};
    render(0);
    const clock={t:0};
    timeline.fromTo(clock,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(clock.t)},0);
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
