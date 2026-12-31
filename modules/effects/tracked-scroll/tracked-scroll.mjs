import {clamp01, smoothstep, addPathDraw} from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s), qa = s => [...root.querySelectorAll(s)];
  const timeline = gsap.timeline({paused:true});
  const end = Math.max(.01, Number(duration)||3);
  let dead=false;
  const stage=q('.stage');
  const size=()=>{stage.style.transform=`scale(${Math.min(root.clientWidth/1920,root.clientHeight/1080)})`;};
  size();
  const rows=data.rows??['Scope and definitions','Eligibility requirements','Submission schedule','Evidence and attribution','Review procedure','Appeal window','Publication conditions','Data retention','Contact and support','Revision history','Effective date','Related notices'];
  rows.forEach((text,i)=>{const e=document.createElement('div');e.className='entry';const n=document.createElement('span');n.className='rank';n.textContent=String(i+1).padStart(2,'0');const name=document.createElement('span');name.className='name';name.textContent=typeof text==='string'?text:text.text;e.append(n,name);q('.content').append(e);});
  const maxY=Math.max(0,rows.length*100-640);
  const stops=(data.stops??[{y:0,at:0,hold:.8,row:2},{y:200,at:1.6,hold:.8,row:4},{y:400,at:3.2,hold:.8,row:6}]).map(s=>({...s,y:Math.max(0,Math.min(maxY,Number(s.y)||0)),hold:Math.max(.6,Math.min(1.2,Number(s.hold)||.8))})).sort((a,b)=>a.at-b.at);
  function seek(t){if(dead)return;t=Math.max(0,Math.min(end,Number(t)||0));let y=stops[0]?.y??0,current=stops[0]?.row??0;
    for(let i=0;i<stops.length;i++){const a=stops[i],b=stops[i+1];if(t<a.at)break;y=a.y;current=a.row??Math.round(y/100)+2;if(b&&t>a.at+a.hold&&t<b.at){const p=clamp01((t-a.at-a.hold)/Math.max(.001,b.at-a.at-a.hold));y=a.y+(b.y-a.y)*p;current=-1;} }
    q('.content').style.transform=`translateY(${-y}px)`;
    qa('.entry').forEach((e,i)=>e.classList.toggle('active',i===current));
    q('.thumb').style.transform=`translateY(${maxY?y/maxY*442:0}px)`;
  }
  const ready=document.fonts.ready.then(()=>{if(!dead){size();seek(0);}});
  seek(0);
  return {timeline,ready,seek,destroy(){if(dead)return;dead=true;timeline.kill();root.replaceChildren();}};
}
