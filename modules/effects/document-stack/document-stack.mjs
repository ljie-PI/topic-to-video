import {clamp01, smoothstep, addPathDraw} from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s), qa = s => [...root.querySelectorAll(s)];
  const timeline = gsap.timeline({paused:true});
  const end = Math.max(.01, Number(duration)||3);
  let dead=false;
  const stage=q('.stage');
  const size=()=>{stage.style.transform=`scale(${Math.min(root.clientWidth/1920,root.clientHeight/1080)})`;};
  size();
  const pages=(data.pages??['Operations','Capacity','Delivery']).slice(0,4);
  pages.forEach((name,i)=>{const el=document.createElement('article');el.className='paper';const h=document.createElement('h2');h.textContent=name;el.append(h);['Period 04','Records 1,282','Coverage 100%','Review passed'].forEach((text,j)=>{const row=document.createElement('div');row.className='row'+(j===2?' metric':'');row.textContent=text;el.append(row);});q('.papers').append(el);});
  addPathDraw(timeline,q('path'),{at:.95,duration:.55,ease:'none'});
  let length=q('path').getTotalLength();
  function seek(t){if(dead)return;t=Math.max(0,Math.min(end,Number(t)||0));const p=smoothstep((t-.15)/.65);
    qa('.paper').forEach((el,i)=>{const x=(i-(pages.length-1)/2)*340-30;el.style.transform=`translate(${x*p+i*8*(1-p)}px,${Math.abs(i-(pages.length-1)/2)*12*p}px) rotate(${(i-(pages.length-1)/2)*2*p}deg)`;});
    q('path').style.strokeDashoffset=String(length*(1-clamp01((t-.95)/.55)));
    q('.count').textContent=Math.round(Number(data.count??3846)*smoothstep((t-.2)/1.25)).toLocaleString('en-US');
    q('.badge').style.opacity=String(clamp01((t-1.5)/.2));
  }
  const ready=document.fonts.ready.then(()=>{if(!dead){
    size();seek(.9);
    // Measure final, rotated metric centres once, before the first rendered frame.
    const stageRect=stage.getBoundingClientRect(), scale=stageRect.width/1920||1;
    const points=qa('.metric').map(el=>{const r=el.getBoundingClientRect();return [(r.left+r.width/2-stageRect.left)/scale,(r.bottom-stageRect.top)/scale-7];});
    q('path').setAttribute('d',points.map(([x,y],i)=>`${i?'L':'M'}${x} ${y}`).join(' '));
    timeline.clear();addPathDraw(timeline,q('path'),{at:.95,duration:.55,ease:'none'});
    length=q('path').getTotalLength();seek(0);
  }});
  seek(0);
  return {timeline,ready,seek,destroy(){if(dead)return;dead=true;timeline.kill();root.replaceChildren();}};
}
