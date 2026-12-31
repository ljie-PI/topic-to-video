import { addAiTrackingBox, addHandDrawnMarker } from '../shared/markers.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const timeline=gsap.timeline({paused:true}),q=s=>root.querySelector(s);
  let dead=false;
  const ready=document.fonts.ready.then(async()=>{
    if(dead)return;
    if(data.src){const img=q('img');img.src=data.src;img.hidden=false;q('.building').hidden=true;await img.decode();}if(data.sampledColor)q('.asset').style.setProperty('--asset-sampled',data.sampledColor);
    const e=data.edge||{x:640,y:100,height:450};const svg=q('.annotations'),ns='http://www.w3.org/2000/svg';for(let i=0;i<=10;i++){const r=document.createElementNS(ns,'rect');r.setAttribute('x',e.x);r.setAttribute('y',e.y+e.height*i/10);r.setAttribute('width',i%5===0?55:28);r.setAttribute('height',4);r.setAttribute('fill','var(--c-focus)');svg.append(r);}const axis=document.createElementNS(ns,'rect');for(const [k,v]of Object.entries({x:e.x,y:e.y,width:5,height:e.height,fill:'var(--c-focus)'}))axis.setAttribute(k,v);svg.append(axis);
    const ring=addHandDrawnMarker(timeline,svg,{kind:'circle',rect:{x:e.x-85,y:e.y-35,width:170,height:110},at:duration*.35,duration:duration*.24,opacity:.8});
    // Convert helper centreline strokes to filled outlines, preserving the seeded contour.
    for(const path of ring.querySelectorAll('path')){const L=path.getTotalLength(),outer=[],inner=[];for(let i=0;i<=160;i++){const p=path.getPointAtLength(L*i/160),a=path.getPointAtLength(Math.max(0,L*i/160-.5)),b=path.getPointAtLength(Math.min(L,L*i/160+.5)),dx=b.x-a.x,dy=b.y-a.y,n=Math.hypot(dx,dy)||1;outer.push(`${p.x-dy/n*2},${p.y+dx/n*2}`);inner.unshift(`${p.x+dy/n*2},${p.y-dx/n*2}`);}path.setAttribute('d',`M${outer.join('L')}L${inner.join('L')}Z`);path.setAttribute('fill','var(--c-focus)');path.style.stroke='none';const filled=document.createElementNS(ns,'path');filled.setAttribute('d',path.getAttribute('d'));filled.setAttribute('fill','var(--c-focus)');filled.style.stroke='none';filled.setAttribute('shape-rendering','crispEdges');ring.append(filled);path.remove();}
    timeline.fromTo(q('.scan'),{y:0},{y:490,duration:duration*.65,ease:'none',immediateRender:false},duration*.05);timeline.fromTo(q('.label'),{x:120,opacity:0},{x:0,opacity:1,duration:duration*.22,immediateRender:false},duration*.35);
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
