import { buildMultiPhaseCamera } from '../shared/camera.mjs';
import { clamp01 as c, smoothstep as s, finiteWave, addPathDraw } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
 const timeline=gsap.timeline({paused:true}), q=x=>root.querySelector(x), all=x=>[...root.querySelectorAll(x)];
 let dead=false;
 const ready=document.fonts.ready.then(()=>{if(dead)return;

 q('.brand').textContent=data.logo||'FORM';q('.copy').textContent=data.copy||'Ideas become momentum.';q('.tagline').textContent=data.tagline||'One clear direction.';q('.url').textContent=data.url||'example.org';
 buildMultiPhaseCamera(timeline,q('.camera'),[{at:0,duration:duration*.3,scale:.8},{at:duration*.3,duration:duration*.4,scale:1.08},{at:duration*.7,duration:duration*.3,scale:1}]);
 const render=t=>{const u=t/duration,outro=params.mode==='outro',p=s((u-.1)/.5);
 q('.copy').style.opacity=outro?0:1-s((u-.25)/.2);q('.hub').style.opacity=s(u/.22);
 all('.hub i').forEach((el,i)=>{const x=i%2?1:-1,y=i<2?-1:1;el.style.transform=`translate(${x*400*(1-p)}px,${y*300*(1-p)}px)`;el.style.opacity=outro?1-p:0;});
 q('.brand').style.opacity=outro?p:1;q('.hub').style.transform=`translateY(${finiteWave(t,{start:duration*.65,duration:duration*.35,cycles:1,amplitude:9})}px)`;
 q('.tagline').style.opacity=s((u-.58)/.2);q('.url').style.opacity=s((u-.7)/.2);};
 const state={t:0};
 timeline.fromTo(state,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(state.t)},0);
 render(0); timeline.seek(0,false);
 });
 return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
