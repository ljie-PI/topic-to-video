import { clamp01 as c, smoothstep as s, finiteWave, addPathDraw } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
 const timeline=gsap.timeline({paused:true}), q=x=>root.querySelector(x), all=x=>[...root.querySelectorAll(x)];
 let dead=false;
 const ready=document.fonts.ready.then(()=>{if(dead)return;

 const path=q('.route'),dot=q('.signal'),length=path.getTotalLength();
 addPathDraw(timeline,path,{at:0,duration:duration*.55});
 const labels=data.labels||['Pass 1','Pass 2'];all('.node').forEach((n,i)=>n.textContent=labels[i]||`P${i+1}`);
 const render=t=>{const u=t/duration,point=path.getPointAtLength(length*c((u-.15)/.85));dot.setAttribute('cx',point.x);dot.setAttribute('cy',point.y);dot.style.opacity=s(u/.15);all('.node').forEach((n,i)=>n.style.transform=`scale(${1+.1*Math.exp(-Math.pow((u-(i?.57:.22))/.12,2))})`);};
 const state={t:0};
 timeline.fromTo(state,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(state.t)},0);
 render(0); timeline.seek(0,false);
 });
 return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
