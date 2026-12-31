import { smoothstep } from '../shared/deterministic.mjs';
import { addHandDrawnMarker } from '../shared/markers.mjs';
import voice from './voice-anchors.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline=gsap.timeline({paused:true});
  const q=s=>root.querySelector(s);
  let dead=false, render=()=>{};
  const ready=document.fonts.ready.then(()=>{
    if(dead) return;
const content=q('.scroll'), page=q('.page'), feature=q('.feature');
    if(data.html) throw new TypeError('Supply structured text, not untrusted HTML');
    if(data.title) q('.scroll h1').textContent=data.title;
    if(data.body) q('.scroll p').textContent=data.body;
    const anchors=data.anchors ?? voice.anchors;
    const measured=content.getBoundingClientRect();
    const travel=Math.max(0,content.scrollHeight-page.clientHeight);
    const anchor=anchors.find(a=>a.key==='review');
    const at=anchor?.start ?? duration*.42;
    addHandDrawnMarker(timeline,q('svg'),{kind:'highlighter',rect:{x:28,y:28,width:650,height:66},at,duration:.32,color:'var(--c-highlight)',opacity:.35});
    root.dataset.measuredWidth=String(measured.width);
    root.dataset.voiceSource=voice.src;
    render=t=>{const p=smoothstep((t-.35)/Math.max(.2,duration*.65));content.style.transform=`translateY(${-travel*p}px)`;q('.page-pos').style.transform=`scale(${.96+.04*smoothstep(t/.6)})`;page.style.transform=params.mode==='flat'?'none':'rotateY(-10deg) rotateX(5deg)';const focus=smoothstep((t-at)/.5);feature.style.transform=`translateZ(${60*focus}px) scale(${1+.035*focus})`;q('.spotlight').style.opacity=String(.34*focus);};
    render(0);
    const clock={t:0};
    timeline.fromTo(clock,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(clock.t)},0);
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);}},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
