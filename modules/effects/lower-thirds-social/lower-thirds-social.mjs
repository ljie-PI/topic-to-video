
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const timeline=gsap.timeline({paused:true}),q=s=>root.querySelector(s);
  let dead=false;
  const ready=document.fonts.ready.then(async()=>{
    if(dead)return;
    const variant=['lower-third','callout-pin','social-card','macos-toast'].includes(params.variant)?params.variant:'lower-third';
    q('.card').classList.add(variant);if(variant==='social-card')q('.mask').style.height='240px';q('h2').textContent=data.name||'Alex Rivera';q('.card p').textContent=data.role||'Field researcher · demonstration';q('small').textContent=data.handle||'LOCAL OVERLAY / NOT A QUOTED POST';
    const reserved=Math.min(380,Math.max(0,Number(params.reservedBottom??150)));q('.caption').style.height=`${reserved}px`;q('.mask').style.bottom=`${reserved+32}px`;
    timeline.fromTo(q('.card'),{x:-740},{x:0,duration:duration*.28,ease:'power3.out',immediateRender:false},0);
    timeline.fromTo(q('.badge'),{scale:.5},{scale:1,duration:duration*.28,ease:'back.out(1.3)',immediateRender:false},0);
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
