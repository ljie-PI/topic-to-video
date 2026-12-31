import {clamp01 as c, smoothstep as s, addPathDraw} from '../shared/deterministic.mjs';
import {poseAt, applyReflowPose} from '../shared/camera.mjs';
// All geometry is in the 1920 × 1080 local stage; time is in seconds.
export function init(root, {params={}, data={}, duration=3, gsap}) {
 const timeline=gsap.timeline({paused:true}),q=x=>root.querySelector(x),all=x=>[...root.querySelectorAll(x)];
 let dead=false,render=()=>{};
 const ready=document.fonts.ready.then(()=>{
  if(dead)return;
  
  render=t=>{const u=c(t/duration);const solo={media:{x:960,y:550,width:1600,height:650,scale:1},metric:null},pair={media:{x:650,y:550,width:1600,height:650,scale:.60},metric:{x:1470,y:550,width:490,height:390,opacity:1}};applyReflowPose({media:q('.media'),metric:q('.metric')},poseAt(t,duration*.20,duration*.40,solo,pair));all('.secondary').forEach((el,i)=>{const p=s((u-.38-i*.10)/.18);el.style.opacity=p;el.style.transform=`translateY(${12*(1-p)}px)`});};
  render(0);
 });
 return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
