import { buildHackerFlip3d, buildDiscreteTyping } from '../shared/kinetic-text.mjs';
import { buildMultiPhaseCamera } from '../shared/camera.mjs';

function initCli(root, {params, data, duration, gsap}) {
  const timeline=gsap.timeline({paused:true});
  const strip=root.querySelector('.strip'), terminal=root.querySelector('.terminal');
  root.querySelector('.concept').remove();
  strip.style.perspective='1800px';
  terminal.style.left='260px'; terminal.style.top='260px';
  terminal.style.transformOrigin='center';
  const typed=root.querySelector('.typed'), cursor=root.querySelector('.cursor'), output=root.querySelector('.output');
  const command=String(data.prompt||data.command||'$ assistant plan a local three-scene explainer');
  const result=String(data.output||'✓ Read local brief\n✓ Draft storyboard\n✓ Ready for human review');
  output.style.whiteSpace='pre-line';
  let dead=false;
  function seek(t){
    if(dead)return;
    const p=Math.max(0,Math.min(1,t/Math.max(.01,duration)));
    const count=Math.floor(Math.min(1,p/.62)*command.length);
    typed.textContent=command.slice(0,count);
    cursor.style.opacity=String(Math.floor(t*4)%2===0?1:0);
    output.textContent=result.slice(0,Math.floor(Math.max(0,Math.min(1,(p-.66)/.26))*result.length));
    output.style.opacity='1';
    terminal.style.transform=`rotateX(${5-2*p}deg) rotateY(${-8+3*p}deg) translateY(${10*Math.sin(p*Math.PI)}px)`;
  }
  const ready=document.fonts.ready.then(()=>{if(!dead)seek(0);});
  return {timeline,ready,seek,destroy(){if(dead)return;dead=true;timeline.kill();root.replaceChildren();}};
}

export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  if (params.mode === 'cli-tilt') return initCli(root, {params, data, duration, gsap});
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
