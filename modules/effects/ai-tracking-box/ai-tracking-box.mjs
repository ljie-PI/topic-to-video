import { addAiTrackingBox, addHandDrawnMarker } from '../shared/markers.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const timeline=gsap.timeline({paused:true}),q=s=>root.querySelector(s);
  let dead=false;
  const ready=document.fonts.ready.then(async()=>{
    if(dead)return;
    const frames=(data.keyframes?.length ? data.keyframes : [{at:0,x:160,y:170,width:260,height:320},{at:duration*.45,x:640,y:90,width:260,height:320},{at:duration,x:1060,y:140,width:260,height:320}]).map(f=>({...f}));
    const box=addAiTrackingBox(timeline,q('.overlay'),{keyframes:frames,label:data.label||'OBJECT',confidence:Number.isFinite(data.confidence)?data.confidence:null});
    const state={t:0}; const draw=()=>{let i=Math.max(0,frames.findLastIndex(f=>f.at<=state.t));const a=frames[i],b=frames[i+1]||a,p=b.at>a.at?Math.min(1,(state.t-a.at)/(b.at-a.at)):0; q('.object').style.transform=`translate(${a.x+(b.x-a.x)*p+20}px,${a.y+(b.y-a.y)*p+20}px)`;q('.object').style.width=`${a.width+(b.width-a.width)*p-40}px`;q('.object').style.height=`${a.height+(b.height-a.height)*p-40}px`;};
    timeline.fromTo(state,{t:0},{t:duration,duration,ease:'none',onUpdate:draw},0);draw();
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
