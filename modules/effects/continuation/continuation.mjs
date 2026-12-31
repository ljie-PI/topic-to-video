import { buildMultiPhaseCamera } from '../shared/camera.mjs';
export function init(root,{params={},data={},duration=3,gsap}) {
 const timeline=gsap.timeline({paused:true}), q=s=>root.querySelector(s), kind="continuation";
 let dead=false,video=null;const clamp=v=>Math.max(0,Math.min(1,v));
 const ready=document.fonts.ready.then(async()=>{
 if(dead)return;
 if(params.height>params.width){root.style.width=`${params.width}px`;root.style.height=`${params.height}px`;Object.assign(q('.view').style,{left:'5%',top:'24%',width:'90%',height:'45%'});Object.assign(q('.note').style,{left:'5%',top:'72%',width:'90%'});q('.connector').style.display='none';q('header').style.left='5%';q('header').style.width='90%';q('h1').style.fontSize='54px';q('.track').style.top='94%';q('.track').style.width='90%';q('.track').style.left='5%';if(q('.pair'))q('.pair').style.flexDirection='column';}
 const load=async(parent,src)=>{const img=new Image();img.className='art';img.src=src;await img.decode();parent.replaceChildren(img);};
 if(data.imageSrc) await load(q(kind==='viewport-reveal'?'.strip':'.inner'),data.imageSrc);
 if(kind==='comparison'&&data.images)await Promise.all([...q('.pair').children].map((e,i)=>load(e,data.images[i])));
 if(kind==='video-first'&&data.videoSrc){video=document.createElement('video');video.muted=true;video.playsInline=true;video.preload='auto';video.className='art';video.src=data.videoSrc;q('.inner').replaceChildren(video);await new Promise((ok,no)=>{video.onloadedmetadata=ok;video.onerror=no;});}
 buildMultiPhaseCamera(timeline,q('.camera'),[{at:duration*.12,duration:duration*.36,scale:1.65,x:210,y:100},{at:duration*.53,duration:duration*.36,scale:1.65,x:-210,y:-90}]);
 render(0);
 });
 function render(t){if(dead)return;const p=clamp(t/duration),stage=Math.min(2,Math.floor(p*3));q('.track b').style.transform=`scaleX(${.03+.97*p})`;q('.phase').textContent=['01 / OVERVIEW','02 / DETAIL A','03 / DETAIL B'][stage];q('.note h2').textContent=['Follow the evidence','Inspect the mechanism','Confirm the outcome'][stage];
 if(kind==='band'){q('.inner').style.clipPath=`inset(0 ${Math.max(0,65-100*p)}% 0 0)`;[...root.querySelectorAll('svg g')].forEach((e,i)=>e.style.opacity=i===Math.floor(p*6)?'1':'.65');}
 if(kind==='comparison'){const items=[...q('.pair').children];items.forEach((e,i)=>{e.style.transform=`translateY(${(1-clamp(p*3))*30}px)`;e.style.display=params.mode==='sequence'?(stage%2===i?'block':'none'):'block';e.style.width=params.mode==='sequence'?'100%':'50%';});}
 if(kind==='media-first')q('.inner').style.transform=`scale(${1+.1*clamp((p-.2)*2)})`;
 if(kind==='logo-lockup')[...q('.lock').children].forEach((e,i)=>{const a=clamp((p-i*.07)*5);e.style.transform=`translateY(${(1-a)*22}px)`;e.style.opacity=String(.3+.7*a);});
 if(kind==='viewport-reveal'){const s=q('.strip'),axis=params.axis==='x'?'x':'y';if(axis==='x'){s.style.display='flex';s.style.width='3600px';s.style.height='100%';}const travel=axis==='x'?s.scrollWidth-q('.view').clientWidth:s.scrollHeight-q('.view').clientHeight;const f=p<.1?0:p<.45?(p-.1)/.7:p<.55?.5:p<.9?.5+(p-.55)/.7:1;s.style.transform=axis==='x'?`translateX(${-travel*f}px)`:`translateY(${-travel*f}px)`;}
 if(kind==='video-first'&&!video){[...root.querySelectorAll('svg g')].forEach((e,i)=>{e.style.transform=`translateY(${Math.sin(p*12+i)*14}px)`;e.style.opacity=i%3===stage?'1':'.55';});q('svg text').textContent=['SIMULATED / CAPTURE','SIMULATED / REVIEW','SIMULATED / DELIVER'][stage];}
 }
 return {timeline,ready,async seek(t){const time=Math.max(0,Math.min(duration,t));timeline.seek(time,false);render(time);if(video&&Number.isFinite(video.duration)){const target=Math.min(time,Math.max(0,video.duration-.01));if(Math.abs(video.currentTime-target)>.001)await new Promise(resolve=>{video.addEventListener('seeked',resolve,{once:true});video.currentTime=target;});}},destroy(){dead=true;timeline.kill();if(video){video.pause();video.removeAttribute('src');video.load();}root.replaceChildren();}};
}
