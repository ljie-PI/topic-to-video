import {clamp01 as c, smoothstep as s, addPathDraw} from '../shared/deterministic.mjs';
import {poseAt, applyReflowPose} from '../shared/camera.mjs';
// All geometry is in the 1920 × 1080 local stage; time is in seconds.
export function init(root, {params={}, data={}, duration=3, gsap}) {
 const timeline=gsap.timeline({paused:true}),q=x=>root.querySelector(x),all=x=>[...root.querySelectorAll(x)];
 let dead=false,render=()=>{};
 const ready=document.fonts.ready.then(()=>{
  if(dead)return;
  
  render=t=>{const u=c(t/duration);const ctx=q('canvas').getContext('2d');ctx.imageSmoothingEnabled=false;ctx.clearRect(0,0,1920,1080);ctx.fillStyle='#31465a';ctx.fillRect(144,744,1632,24);const step=Math.min(24,Math.floor(Math.max(0,t-duration*.10)*30/2)),x=240+step*24,frame=step%4;ctx.fillStyle='#72ddbb';ctx.fillRect(x,528,120,96);ctx.fillRect(x-12,636,144,72);ctx.fillRect(x+(frame%2?12:0),708,36,36);ctx.fillRect(x+84-(frame%2?12:0),708,36,36);ctx.fillStyle='#101d2b';ctx.fillRect(x+24,552,24,24);ctx.fillRect(x+72,552,24,24);ctx.fillStyle=step===24?'#72ddbb':'#43566a';ctx.fillRect(1032,480,192,192);ctx.fillStyle='#edf3f5';ctx.font='24px monospace';ctx.fillText(step===24?'AWAKE':'STANDBY',1056,600);};
  render(0);
 });
 return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
