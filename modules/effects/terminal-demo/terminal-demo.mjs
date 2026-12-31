import { buildHackerFlip3d, buildDiscreteTyping } from '../shared/kinetic-text.mjs';
import { buildMultiPhaseCamera } from '../shared/camera.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s), all = s => [...root.querySelectorAll(s)];
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    const text=String(data.concept || 'AUTOMATE');
    buildHackerFlip3d(timeline,q('.decode'),{text,at:duration*.02,duration:duration*.14,stagger:duration*.013,seed:42});
    const command=String(data.command || '$ studio render --local --scenes 3');
    const frames=[{at:0,text:'$ '}];
    for(let i=2;i<=command.length;i++) frames.push({at:duration*(.60+.27*(i-2)/Math.max(1,command.length-2)),text:command.slice(0,i)});
    buildDiscreteTyping(timeline,q('.typed'),frames,{cursorEl:q('.cursor'),totalDuration:duration,blinkHz:2});
    // Measure font advance once; pan and tracking share the same strip transform.
    const probe=document.createElement('span');probe.textContent=command;probe.style.font=getComputedStyle(q('.typed')).font;q('.terminal').append(probe);
    const advance=probe.getBoundingClientRect().width;probe.remove();
    const tracking=Math.min(180,Math.max(0,advance-650));
    buildMultiPhaseCamera(timeline,q('.strip'),[
      {at:duration*.34,duration:duration*.22,x:-1920,ease:'power3.inOut'},
      {at:duration*.62,duration:duration*.25,x:-1920-tracking,ease:'none'}
    ]);
    timeline.fromTo(q('.concept'),{x:0},{x:120,duration:duration*.22,ease:'power3.inOut',immediateRender:false},duration*.34);
    timeline.fromTo(q('.output'),{opacity:0},{opacity:1,duration:duration*.06,immediateRender:false},duration*.88);
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
