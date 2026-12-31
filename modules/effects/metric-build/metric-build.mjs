import {clamp01 as c, smoothstep as s, addPathDraw} from '../shared/deterministic.mjs';
import {poseAt, applyReflowPose} from '../shared/camera.mjs';
// All geometry is in the 1920 × 1080 local stage; time is in seconds.
export function init(root, {params={}, data={}, duration=3, gsap}) {
 const timeline=gsap.timeline({paused:true}),q=x=>root.querySelector(x),all=x=>[...root.querySelectorAll(x)];
 let dead=false,render=()=>{};
 const ready=document.fonts.ready.then(()=>{
  if(dead)return;
  
  render=t=>{const u=c(t/duration);const p=s((u-.10)/.60);q('.read').textContent=(92*p).toFixed(1);all('.bar').forEach((el,i)=>el.style.transform=`scaleX(${p*(i?.72:.92)})`);all('.gauge').forEach((el,i)=>{const v=p*(i?.92:.72),l=el.getTotalLength();el.style.strokeDasharray=l;el.style.strokeDashoffset=l*(1-v);});all('.needle').forEach((el,i)=>el.setAttribute('transform',`rotate(${180*p*(i?.92:.72)} ${i?1570:1120} 620)`));};
  render(0);
 });
 return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
