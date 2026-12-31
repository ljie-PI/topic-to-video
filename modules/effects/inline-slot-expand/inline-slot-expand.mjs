import {clamp01, smoothstep, addPathDraw} from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s), qa = s => [...root.querySelectorAll(s)];
  const timeline = gsap.timeline({paused:true});
  const end = Math.max(.01, Number(duration)||3);
  let dead=false;
  const stage=q('.stage');
  const size=()=>{stage.style.transform=`scale(${Math.min(root.clientWidth/1920,root.clientHeight/1080)})`;};
  size();
  q('.left').textContent=data.left??'Make'; q('.right').textContent=data.right??'room';
  q('.evidence').firstChild.textContent=data.value??'84%';
  const opening=Math.max(.25,Math.min(.4,Number(params.openDuration)||.35));
  function seek(t){if(dead)return;t=Math.max(0,Math.min(end,Number(t)||0));
    const p=smoothstep((t-.18)/opening), width=Number(params.slotWidth??390)*p;
    q('.slot').style.width=`${width}px`;
    const a=clamp01((p-.6)/.4), takeover=params.takeover?smoothstep((t-1.6)/.7):0;
    q('.evidence').style.opacity=String(a);
    q('.evidence').style.transform=`translateX(-50%) translateY(${(1-a)*18}px) scale(${.88+.12*a+takeover*.6})`;
    q('.left').style.opacity=q('.right').style.opacity=String(1-takeover);
  }
  const ready=document.fonts.ready.then(()=>{if(!dead){size();seek(0);}});
  seek(0);
  return {timeline,ready,seek,destroy(){if(dead)return;dead=true;timeline.kill();root.replaceChildren();}};
}
