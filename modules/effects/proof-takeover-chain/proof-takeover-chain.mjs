import { buildVerticalTicker } from '../shared/kinetic-text.mjs';
import { clamp01 as c, finiteWave } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  if(params.mode==='logo-chain') return initLogoChain(root,{params,data,duration,gsap});
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s), all = s => [...root.querySelectorAll(s)];
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    q('.badge').textContent = data.logo || 'ONE';
    buildVerticalTicker(timeline, q('.ticker'), { items: data.items || ['switching','waiting','busywork'], at: 0, holdDuration: duration*.12, stepDuration: duration*.08 });
    const render = t => {
      const u=t/duration, p=c((u-.50)/.25);
      // Contact: hero left edge meets the measured 1300px victim footprint.
      // 1550 * (1-p)^2 - 180 = 650. Ejection lasts 45% of entry.
      const contact = 1-Math.sqrt(830/1550);
      const entry=1-(1-p)*(1-p);
      const hit=c((p-contact)/.45), eject=hit*hit;
      q('.hero').style.transform=`translateX(${1550*(1-entry)}px)`;
      q('.victim').style.transform=`translateX(${-2100*eject}px) rotate(${-12*eject}deg)`;
      q('.victim').style.opacity=String(1-eject);
      const wave=finiteWave(t,{ start:duration*.78,duration:duration*.22,cycles:1,amplitude:.025 });
      q('.badge').style.transform=`scale(${1+wave})`;
    };
    const state = { t: 0 };
    timeline.fromTo(state, { t: 0 }, { t: duration, duration, ease: 'none', immediateRender: false, onUpdate: () => render(state.t) }, 0);
    render(0);
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}

function initLogoChain(root,{params,data,duration,gsap}) {
 const timeline=gsap.timeline({paused:true});let dead=false;
 const ready=document.fonts.ready.then(()=>{if(dead)return;
 const heading=root.querySelector('.heading'),note=root.querySelector('.note'),center=root.querySelector('.center');
 center.replaceChildren();const hub=document.createElement('div');hub.className='badge solid';hub.textContent=data.logo||'ONE';center.append(hub);hub.style.overflow='hidden';const word=document.createElement('span');hub.replaceChildren(word);
 const metric=document.createElement('div');Object.assign(metric.style,{position:'absolute',top:'710px',width:'100%',textAlign:'center',fontSize:'32px',fontWeight:'700'});metric.textContent=data.metric||'DEMO · community signal';root.append(metric);
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','-960 -550 1920 1080');Object.assign(svg.style,{position:'absolute',left:'-960px',top:'-550px',width:'1920px',height:'1080px',pointerEvents:'none'});center.prepend(svg);
 const names=data.avatars||['AL','BO','CY','DE','EL','FI'];names.slice(0,8).forEach((_,i)=>{const a=i/Math.min(8,names.length)*Math.PI*2,path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',`M0 0 Q0 ${260*Math.sin(a)} ${620*Math.cos(a)} ${260*Math.sin(a)}`);path.style.cssText='fill:none;stroke:var(--c-focus);stroke-width:5;opacity:.3';svg.append(path);});const nodes=names.slice(0,8).map(name=>{const el=document.createElement('div');el.className='icon solid';el.textContent=name;center.append(el);return el;});
 const partners=document.createElement('div');Object.assign(partners.style,{position:'absolute',top:'800px',width:'100%',textAlign:'center',fontSize:'32px'});partners.textContent=(data.partners||['Studio A','Team B','Lab C']).join('     ·     ');root.append(partners);
 note.textContent=data.source||'DEMO ONLY · partner identities and metrics require sources';
 const title=data.title||'Proof through people',items=data.items||['Ideas','Teams','Together'];
 const render=t=>{const u=t/duration,k=Math.floor(c(u/.18)*title.length);heading.textContent=title.slice(0,k)+Array.from({length:title.length-k},(_,i)=>'01X'[ (i+Math.floor(u*80))%3]).join('');
 word.textContent=u<.4?items[Math.min(items.length-1,Math.floor(u/.4*items.length))]:data.logo||'ONE';word.style.transform=`translateY(${u<.4?-110*((u/.4*items.length)%1):0}px)`;metric.style.opacity=c((u-.55)/.2);metric.style.transform=`scale(${1+finiteWave(t,{start:duration*.55,duration:duration*.4,cycles:2,amplitude:.04})})`;hub.style.transform=`scale(${.65+.35*c(u/.5)+finiteWave(t,{start:duration*.5,duration:duration*.45,cycles:2,amplitude:.03})})`;
 nodes.forEach((el,i)=>{const a=i/nodes.length*Math.PI*2,p=c((u-.4-i*.025)/.2);el.style.left=`${620*Math.cos(a)}px`;el.style.top=`${260*Math.sin(a)}px`;el.style.opacity=p;el.style.transform=`scale(${p})`;});svg.style.opacity=c((u-.45)/.2);partners.style.opacity=c((u-.8)/.15);};
 const state={t:0};timeline.fromTo(state,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(state.t)},0);render(0);
 });return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
