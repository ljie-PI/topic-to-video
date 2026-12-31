import { buildTargetZoom, measureTargetOffset } from '../shared/camera.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const timeline=gsap.timeline({paused:true}),q=s=>root.querySelector(s);
  let dead=false;
  const ready=document.fonts.ready.then(async()=>{
    if(dead)return;
    const offset=measureTargetOffset(q('.target'),q('.viewport'),{width:1680,height:680});
    buildTargetZoom(timeline,{outerEl:q('.camera'),innerEl:q('.pan'),offsetX:offset.offsetX,offsetY:offset.offsetY,scale:Math.min(Number(params.zoom)||1.22,1.4),at:duration*.1,duration:duration*.55});
    timeline.fromTo(q('.emphasis'),{x:-620},{x:0,duration:duration*.22,ease:'power3.out',immediateRender:false},duration*.48);
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
