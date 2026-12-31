import { clamp01 as c, smoothstep as s } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s), all = s => [...root.querySelectorAll(s)];
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    const windows = all('.window'), icons = all('.scatter'), pills = all('.pill');
    const tasks = data.tasks || ['Reply','Review','Schedule','Publish','Approve','Upload','Follow up','Report'];
    pills.forEach((el,i) => el.textContent = tasks[i % tasks.length] || 'Task');
    const render = t => {
      const u = t / duration, morph = s((u-.48)/.2);
      windows.forEach((el,i) => {
        const p = i === 1 ? 1 : s((u-.03-i*.04)/.16);
        const x = (i-1)*355*(1-morph), y = -165+(i===1?0:65);
        const central = i === 1;
        const sx = central ? 1-(1-230/570)*morph : 1-.64*morph;
        const sy = central ? 1-(1-230/330)*morph : 1-.64*morph;
        el.style.transformOrigin = '50% 50%';
        el.style.transform = `translate(${x-285}px,${y}px) scale(${p*sx},${p*sy})`;
        el.style.borderRadius = `${28+137*morph}px`;
        el.style.opacity = String(1-morph);
      });
      q('.avatar').style.opacity = String(morph);
      q('.avatar').style.transform = `scale(${.45+.55*morph})`;
      icons.forEach((el,i) => {
        const p=s((u-.22-i*.015)/.16), a=i*Math.PI/3;
        el.style.transform=`translate(${Math.cos(a)*660*p}px,${Math.sin(a)*290*p}px) scale(${p})`;
        el.style.opacity=String(p*(1-morph));
      });
      pills.forEach((el,i) => {
        const p=s((u-.68-i*.014)/.16), a=i*Math.PI/4;
        el.style.transform=`translate(${Math.cos(a)*560*p}px,${Math.sin(a)*280*p}px) scale(${p})`;
        el.style.opacity=String(p);
      });
    };
    const state = { t: 0 };
    timeline.fromTo(state, { t: 0 }, { t: duration, duration, ease: 'none', immediateRender: false, onUpdate: () => render(state.t) }, 0);
    render(0);
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
