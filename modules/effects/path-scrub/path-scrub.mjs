import { clamp01 as c, smoothstep as s, finiteWave, addPathDraw } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
 const timeline=gsap.timeline({paused:true}), q=x=>root.querySelector(x), all=x=>[...root.querySelectorAll(x)];
 let dead=false;
 const ready=document.fonts.ready.then(()=>{if(dead)return;

 const path=q('.route'),cursor=q('.cursor'),len=path.getTotalLength(),labels=data.stages||['Collect inputs','Validate context','Make decision','Deliver result'];
 const count=Math.min(4,labels.length),points=Array.from({length:count},(_,i)=>path.getPointAtLength(len*i/Math.max(1,count-1)));
 points.forEach((p,i)=>{const el=document.createElement('div');el.className='stage';el.textContent=labels[i];el.style.left=`${p.x-145}px`;el.style.top=`${p.y+70}px`;q('.stages').append(el);});
 if(duration<count*.35) throw new RangeError('Each station requires at least 0.35 seconds');
 const anchors=data.anchors||points.map((_,i)=>i*(duration-.35)/Math.max(1,count-1));
 if(anchors.length!==count||anchors.some((v,i)=>!Number.isFinite(v)||v<0||(i&&v-anchors[i-1]<.35-1e-8))||anchors[count-1]+.35>duration+1e-8) throw new RangeError('Anchors must be increasing and reserve 0.35s per station');
 const render=t=>{let index=0;while(index<count-1&&t>=anchors[index+1])index++;
 const next=Math.min(count-1,index+1),hold=.35,start=anchors[index]+hold,end=anchors[next];
 const p=next===index?1:s((t-start)/Math.max(.001,end-start));const fraction=(index+(next-index)*p)/Math.max(1,count-1),point=path.getPointAtLength(len*fraction);
 cursor.setAttribute('cx',Math.round(point.x/3)*3);cursor.setAttribute('cy',Math.round(point.y/3)*3);all('.stage').forEach((el,i)=>{el.style.opacity=i===index?'1':'.32';el.style.transform=`translateY(${i===index?-9:0}px)`;});};
 const state={t:0};
 timeline.fromTo(state,{t:0},{t:duration,duration,ease:'none',immediateRender:false,onUpdate:()=>render(state.t)},0);
 render(0); timeline.seek(0,false);
 });
 return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
