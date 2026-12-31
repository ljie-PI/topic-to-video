import {clamp01, smoothstep, addPathDraw} from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s), qa = s => [...root.querySelectorAll(s)];
  const timeline = gsap.timeline({paused:true});
  const end = Math.max(.01, Number(duration)||3);
  let dead=false;
  const stage=q('.stage');
  const size=()=>{stage.style.transform=`scale(${Math.min(root.clientWidth/1920,root.clientHeight/1080)})`;};
  size();
  const ns='http://www.w3.org/2000/svg';
  const svg=(tag,attrs,parent)=>{const e=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>e.setAttribute(k,v));parent.append(e);return e;};
  // 180 * tan(30 degrees) = 103.923; all faces are solid polygons.
  [0,1,2].forEach(i=>{const x=760+i*115,y=410+i*66.395;
    svg('polygon',{points:`${x},${y} ${x+180},${y-103.923} ${x+300},${y-34.641} ${x+120},${y+69.282}`,class:'top'},q('.hardware'));
    svg('polygon',{points:`${x},${y} ${x+120},${y+69.282} ${x+120},${y+339.282} ${x},${y+270}`,class:'body'},q('.hardware'));
    svg('polygon',{points:`${x+120},${y+69.282} ${x+300},${y-34.641} ${x+300},${y+235.359} ${x+120},${y+339.282}`,class:'side'},q('.hardware'));
    for(let j=0;j<4;j++)svg('polygon',{points:`${x+18},${y+45+j*48} ${x+100},${y+92+j*48} ${x+100},${y+108+j*48} ${x+18},${y+61+j*48}`,class:'top'},q('.hardware'));
  });
  const notes=data.notes??['Compute modules','Cooling channel','Power distribution','Service access'];
  const positions=[[750,440,440,320],[1080,430,1320,310],[800,690,440,750],[1170,730,1320,760]];
  const paths=[];
  notes.slice(0,4).forEach((text,i)=>{const [x,y,lx,ly]=positions[i];const target=lx<800?lx+320:lx;
    const path=svg('path',{d:`M${x} ${y} L${target} ${y} L${target} ${ly+30}`,class:'leader'},q('.annotations'));paths.push(path);
    const pin=svg('g',{class:'pin'},q('.annotations'));svg('circle',{cx:x,cy:y,r:25},pin);svg('text',{x,y},pin).textContent=i+1;
    const label=document.createElement('div');label.className='label card';label.style.left=lx+'px';label.style.top=ly+'px';label.textContent=text;q('.labels').append(label);
    addPathDraw(timeline,path,{at:.35+i*.4,duration:.25,ease:'none'});
  });
  const lengths=paths.map(p=>p.getTotalLength());
  function seek(t){if(dead)return;t=Math.max(0,Math.min(end,Number(t)||0));
    qa('.pin').forEach((pin,i)=>{const p=smoothstep((t-.2-i*.4)/.15);pin.style.opacity=String(p);pin.style.transformOrigin=`${positions[i][0]}px ${positions[i][1]}px`;pin.style.transform=`scale(${p})`;paths[i].style.strokeDashoffset=String(lengths[i]*(1-clamp01((t-.35-i*.4)/.25)));const a=smoothstep((t-.6-i*.4)/.2);qa('.label')[i].style.opacity=String(a);qa('.label')[i].style.transform=`translateY(${12*(1-a)}px)`;});
  }
  const ready=document.fonts.ready.then(()=>{if(!dead){size();seek(0);}});
  seek(0);
  return {timeline,ready,seek,destroy(){if(dead)return;dead=true;timeline.kill();root.replaceChildren();}};
}
