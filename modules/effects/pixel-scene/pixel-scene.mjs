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
  const patterns=[['011110','111111','102201','111111','011110','010010','110011'],['011110','111111','102201','111111','011110','110010','000011'],['011110','111111','102201','111111','011110','010011','110000']];
  const poses=patterns.map(pattern=>{const group=document.createElementNS(ns,'g');pattern.forEach((row,y)=>[...row].forEach((v,x)=>{if(v==='0')return;const r=document.createElementNS(ns,'rect');for(const [k,val] of Object.entries({x:x*12,y:y*12,width:12,height:12,class:v==='2'?'eye':'sprite'}))r.setAttribute(k,val);group.append(r);}));q('.actor').append(group);return group;});
  function seek(t){if(dead)return;t=Math.max(0,Math.min(end,Number(t)||0));
    const step=Math.min(36,Math.floor(Math.max(0,t-.3)/.055));
    const walking=t>=.3&&step<36, pose=walking?1+step%2:0;
    q('.actor').setAttribute('transform',`translate(${288+step*24} 396)`);
    poses.forEach((p,i)=>p.style.display=i===pose?'inline':'none');
    q('.status').textContent=walking?'PROCESSING · one discrete step at a time':step===36?'STANDBY · work complete':'READY · waiting for an event';
  }
  const ready=document.fonts.ready.then(()=>{if(!dead){size();seek(0);}});
  seek(0);
  return {timeline,ready,seek,destroy(){if(dead)return;dead=true;timeline.kill();root.replaceChildren();}};
}
