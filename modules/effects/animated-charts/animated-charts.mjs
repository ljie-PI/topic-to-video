import { clamp01 as c, smoothstep as s, finiteWave, addPathDraw } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
 const timeline=gsap.timeline({paused:true}), q=x=>root.querySelector(x), all=x=>[...root.querySelectorAll(x)];
 let dead=false;
 const ready=document.fonts.ready.then(()=>{if(dead)return;

 const variant=params.variant||'bars',rows=data.values||[{label:'Research',value:42},{label:'Design',value:76},{label:'Delivery',value:91},{label:'Support',value:63}];
 const plot=q('.plot'),nodes=[], count=Math.min(6,rows.length), pitch=Math.min(130,550/Math.max(1,count));
 rows.slice(0,6).forEach((r,i)=>{const el=document.createElement('div');el.className='bar';el.style.height=`${Math.min(92,pitch-40)}px`;const name=document.createElement('span');name.textContent=r.label;const value=document.createElement('b');el.append(name,value);plot.append(el);nodes.push(el);});
 const donut=document.createElement('div');donut.className='donut';plot.append(donut);
 const stars=document.createElement('div');stars.className='stars';stars.textContent='★★★★★';plot.append(stars);
 const score=Math.max(0,Math.min(5,Number(data.rating??3.7))),max=Math.max(1,...rows.map(r=>Number(r.value)||0));
 const render=t=>{const u=t/duration,p=s((u-.08)/.72);
 nodes.forEach((el,i)=>{el.style.display=['bars','racing'].includes(variant)?'block':'none';
 const value=Math.max(0,Number(rows[i].value)||0)*s((u-.05-i*.04)/.65);
 el.style.width=`${Math.max(3,Math.round(1100*value/max/3)*3)}px`;el.querySelector('b').textContent=value.toFixed(0);
 const rank=variant==='racing'?rows.filter((r,j)=>(Number(r.value)||0)*s((u-.05-j*.04)/.65)>value).length:i;
 el.style.transform=`translateY(${rank*pitch}px)`;});
 donut.style.display=variant==='donut'?'grid':'none'; const percentage=c(Number(data.progress??.76))*p;
 donut.style.background=`conic-gradient(from 0deg,var(--c-focus) ${Math.round(percentage*360)}deg,var(--c-ink2) 0deg)`;donut.textContent=`${Math.round(percentage*100)}%`;
 stars.style.display=variant==='rating'?'block':'none';stars.style.clipPath=`inset(0 ${100-score/5*p*100}% 0 0)`;
 }; const state={t:0};
 timeline.fromTo(state,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(state.t)},0);
 render(0); timeline.seek(0,false);
 });
 return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
