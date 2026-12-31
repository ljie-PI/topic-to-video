import { addAiTrackingBox, addHandDrawnMarker } from '../shared/markers.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const timeline=gsap.timeline({paused:true}),q=s=>root.querySelector(s);
  let dead=false;
  const ready=document.fonts.ready.then(async()=>{
    if(dead)return;
    const archived=Boolean(data.archive?.source && data.archive?.author && data.archive?.text);const post=archived?data.archive:{author:'Archive input preview',handle:'NO POST LOADED',text:'Bring the original words.\nKeep the source beside them.',source:'Demonstration copy · not a real social post'};
    q('h2').textContent=post.author;q('small').textContent=post.handle||'';q('blockquote').textContent=post.text;q('.source').textContent=post.source;
    timeline.fromTo(q('.post'),{y:180,scale:.94},{y:0,scale:1,duration:duration*.32,ease:'back.out(1.25)',immediateRender:false},0);
    const range=document.createRange();const text=q('blockquote').firstChild;const phrase=String(post.highlight||post.text.split('\n')[0]);const index=post.text.indexOf(phrase);if(index>=0){range.setStart(text,index);range.setEnd(text,index+phrase.length);const r=range.getBoundingClientRect(),b=q('.quote').getBoundingClientRect();q('.quote svg').setAttribute('viewBox',`0 0 ${b.width} ${b.height}`);addHandDrawnMarker(timeline,q('.quote svg'),{kind:'highlighter',rect:{x:r.x-b.x,y:r.y-b.y,width:Math.min(r.width,b.width),height:r.height},at:duration*.32,duration:duration*.25,color:'var(--c-highlight)',opacity:.28});}
    if(archived && post.metricsVerified===true && post.metrics){for(const [key,value] of Object.entries(post.metrics)){if(!Number.isFinite(value)||value<0)continue;const el=document.createElement('span');q('.metrics').append(el);const n={v:0};const draw=()=>el.textContent=`${key} ${Math.round(n.v).toLocaleString('en-US')}`;draw();timeline.fromTo(n,{v:0},{v:value,duration:duration*.28,ease:'none',onUpdate:draw},duration*.36);}}else q('.metrics').hidden=true;
    timeline.seek(0,false);
  });
  return {timeline,ready,seek(t){if(!dead)timeline.seek(Math.max(0,Math.min(duration,t)),false);},destroy(){dead=true;timeline.kill();root.replaceChildren();}};
}
