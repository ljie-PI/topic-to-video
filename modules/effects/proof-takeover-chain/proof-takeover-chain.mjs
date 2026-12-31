import { buildVerticalTicker } from '../shared/kinetic-text.mjs';
import { clamp01 as c, finiteWave } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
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
