import { clamp01, smoothstep } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s);
  const timeline = gsap.timeline({paused:true});
  let dead = false;
  const end = Math.max(.01, Number(duration) || 3);
  const messages = data.messages || [
    {text:'Can we tell the story without a remote service?',speaker:'A',at:0},
    {text:'Yes. Start with a clear local timeline.',speaker:'B',side:'right',at:end*.18},
    {text:'Show me the sequence.',speaker:'A',at:end*.36},
    {text:'Here is a storyboard preview.',speaker:'B',side:'right',video:true,at:end*.54},
    {text:'One idea per beat. Keep it readable.',speaker:'A',at:end*.74}
  ];
  const rows=messages.map((m,i)=>{const el=document.createElement('div');el.className='message '+(m.side==='right'?'right':'');
    const avatar=document.createElement('div');avatar.className='avatar';avatar.textContent=m.speaker||String(i+1);
    const bubble=document.createElement('div');bubble.className='bubble';bubble.textContent=m.text||'';
    if(m.video){const card=document.createElement('div');card.className='video';card.textContent='▶  Storyboard · illustrative';bubble.append(card);}
    el.append(avatar,bubble);q('.chat').append(el);return {el,at:Number(m.at)||0};});
  let heights=[];
  const measure=document.fonts.ready.then(()=>{if(!dead)heights=rows.map(r=>r.el.offsetHeight);});
  function seek(t) {
    if (dead) return;
    t = Math.max(0, Math.min(end, Number(t) || 0));
    const p = t / end;
    // Only arrived rows consume space; their spring height pushes older rows up.
    let total=0;const state=rows.map((r,i)=>{const u=clamp01((t-r.at)/(end*.13));const ease=1-Math.pow(1-u,3);const h=(heights[i]||110)+24;const item={u,ease,y:total};total+=h*ease;return item;});
    const lift=Math.max(0,total-620);
    rows.forEach((r,i)=>{const s=state[i];r.el.style.opacity=String(s.ease);r.el.style.transform=`translate3d(0,${s.y-lift+28*(1-s.ease)}px,0) scale(${1-.12*Math.exp(-6*s.u)*Math.cos(10*s.u)})`;});
  }
  const ready = document.fonts.ready.then(() => { if (!dead) seek(0); });
  return {timeline, ready, seek, destroy() { if(dead)return; dead=true;timeline.kill();root.replaceChildren(); }};
}
