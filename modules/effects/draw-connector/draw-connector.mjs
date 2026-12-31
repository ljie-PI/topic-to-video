import {clamp01 as c, smoothstep as s, addPathDraw} from '../shared/deterministic.mjs';
import {poseAt, applyReflowPose} from '../shared/camera.mjs';
// All geometry is in the 1920 × 1080 local stage; time is in seconds.
export function init(root, {params={}, data={}, duration=3, gsap}) {
 const timeline=gsap.timeline({paused:true}),q=x=>root.querySelector(x),all=x=>[...root.querySelectorAll(x)];
 let dead=false,render=()=>{};
 const ready=document.fonts.ready.then(()=>{
  if(dead)return;
  all('.route').forEach((path,i)=>addPathDraw(timeline,path,{at:duration*(.15+i*.12),duration:duration*.42}));
  render=t=>{const u=c(t/duration);all('.node').forEach(el=>el.style.opacity=s(u/.10));all('.target').forEach((el,i)=>el.style.background=`rgb(${36+Math.round(65*s((u-.7-i*.06)/.15))} ${55+Math.round(105*s((u-.7-i*.06)/.15))} ${74+Math.round(70*s((u-.7-i*.06)/.15))})`);};
  render(0);
 });
 return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
