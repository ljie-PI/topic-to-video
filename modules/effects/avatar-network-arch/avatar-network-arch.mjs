import { clamp01 as c, smoothstep as s, finiteWave, addPathDraw } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
 const timeline=gsap.timeline({paused:true}), q=x=>root.querySelector(x), all=x=>[...root.querySelectorAll(x)];
 let dead=false;
 const ready=document.fonts.ready.then(()=>{if(dead)return;

 const names=data.avatars||['AL','BO','CY','DE','EL','FI','GI','HA'];
 q('.hub').textContent=data.logo||'CORE';
 const nodes=[],paths=[];
 names.slice(0,10).forEach((name,i)=>{
  const a=i/Math.min(10,names.length)*Math.PI*2, x=960+620*Math.cos(a),y=550+290*Math.sin(a);
  const n=document.createElement('div');n.className='node';n.textContent=name; q('.avatars').append(n);nodes.push(n);
  const path=document.createElementNS('http://www.w3.org/2000/svg','path');
  path.setAttribute('d',`M960 550 Q${960+(x-960)*.2} ${y} ${x} ${y}`);
  path.style.cssText='fill:none;stroke:var(--c-focus);stroke-width:5;opacity:.35';q('.links').append(path);paths.push(path);
  addPathDraw(timeline,path,{at:duration*(.16+i*.035),duration:duration*.3});
 });
 const render=t=>{const u=t/duration;
 nodes.forEach((n,i)=>{const entry=s((u-.04-i*.035)/.24),orbit=params.mode==='orbit-3d'?c((u-.35)/.65)*Math.PI*.75:0;
 const a=i/nodes.length*Math.PI*2+orbit;
 n.style.left=`${960+620*Math.cos(a)}px`;n.style.top=`${550+290*Math.sin(a)}px`;
 n.style.opacity=entry;n.style.transform=`perspective(900px) rotateY(${(1-entry)*100}deg) scale(${entry})`;
 if(params.mode==='orbit-3d')paths[i].setAttribute('d',`M960 550 Q960 ${550+290*Math.sin(a)} ${960+620*Math.cos(a)} ${550+290*Math.sin(a)}`);
 });q('.hub').style.transform=`scale(${.85+.15*s(u/.25)})`;};
 const state={t:0};
 timeline.fromTo(state,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(state.t)},0);
 render(0); timeline.seek(0,false);
 });
 return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
