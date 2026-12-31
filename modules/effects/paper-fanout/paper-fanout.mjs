import {clamp01 as c, smoothstep as s, addPathDraw} from '../shared/deterministic.mjs';
import {poseAt, applyReflowPose} from '../shared/camera.mjs';
// All geometry is in the 1920 × 1080 local stage; time is in seconds.
export function init(root, {params={}, data={}, duration=3, gsap}) {
 const timeline=gsap.timeline({paused:true}),q=x=>root.querySelector(x),all=x=>[...root.querySelectorAll(x)];
 let dead=false,render=()=>{};
 const ready=document.fonts.ready.then(()=>{
  if(dead)return;
  
  render=t=>{const u=c(t/duration);const p=s((u-.10)/.44);all('.page').forEach((el,i)=>{const x=780+(i-1)*440*p,y=330+(i-1)*8*(1-p),r=(i-1)*3*p;el.style.transform=`translate(${x}px,${y}px) rotate(${r}deg)`;el.style.zIndex=String(i+1)});const path=q('.route'),l=path.getTotalLength();path.style.zIndex=10;path.parentElement.style.zIndex=10;path.style.strokeDasharray=l;path.style.strokeDashoffset=l*(1-s((u-.62)/.20));};
  render(0);
 });
 return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
