import { buildVerticalTicker, buildSharedTextMorph } from '../shared/kinetic-text.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s);
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    q('.prefix').textContent = data.prefix || 'MAKE IT';
    buildVerticalTicker(timeline, q('.ticker'), { items: data.items || ['CLEAR', 'USEFUL', 'HUMAN', 'MATTER'], at: .05, stepDuration: .4, holdDuration: .3 });
    buildSharedTextMorph(timeline, q('.morph'), { fromParts: { before: 'One ', shared: 'idea', after: ' changes a frame.' }, toParts: { before: 'A better ', shared: 'idea', after: ' changes everything.' }, at: 1.8, duration: .6 });
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
