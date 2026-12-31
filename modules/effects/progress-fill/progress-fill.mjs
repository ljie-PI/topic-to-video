import {clamp01 as c, smoothstep as s, addPathDraw} from '../shared/deterministic.mjs';
import {poseAt, applyReflowPose} from '../shared/camera.mjs';
// All geometry is in the 1920 × 1080 local stage; time is in seconds.
export function init(root, {params={}, data={}, duration=3, gsap}) {
 const timeline=gsap.timeline({paused:true}),q=x=>root.querySelector(x),all=x=>[...root.querySelectorAll(x)];
 let dead=false,render=()=>{};
 const ready=document.fonts.ready.then(()=>{
  if(dead)return;
  
  render=t=>{const u=c(t/duration);const p=s((u-.12)/.58),v=100*p;q('.fill').style.transform=`scaleX(${p})`;q('.read').textContent=`${Math.round(v)}%`;q('.ring').style.strokeDasharray=`${2*Math.PI*165}`;q('.ring').style.strokeDashoffset=2*Math.PI*165*(1-p);};
  render(0);
 });
 return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
