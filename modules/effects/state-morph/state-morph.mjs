import {clamp01 as c, smoothstep as s, addPathDraw} from '../shared/deterministic.mjs';
import {poseAt, applyReflowPose} from '../shared/camera.mjs';
// All geometry is in the 1920 × 1080 local stage; time is in seconds.
export function init(root, {params={}, data={}, duration=3, gsap}) {
 const timeline=gsap.timeline({paused:true}),q=x=>root.querySelector(x),all=x=>[...root.querySelectorAll(x)];
 let dead=false,render=()=>{};
 const ready=document.fonts.ready.then(()=>{
  if(dead)return;
  
  render=t=>{const u=c(t/duration);all('.node').forEach((el,i)=>{const a=s((u-i*.20)/.10),b=s((u-i*.20-.20)/.10),f=a-b;el.style.background=`rgb(${36+Math.round(65*f)} ${55+Math.round(150*f)} ${74+Math.round(90*f)})`;el.style.color=f>.5?'#101d2b':'#edf3f5';});const p=s((u-.55)/.18);q('.currency').textContent=p<.5?'USD':'CNY';q('.price').textContent=p<.5?'$12.00':'¥86.40';q('.currency').style.opacity=q('.price').style.opacity=String(Math.abs(2*p-1));};
  render(0);
 });
 return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
