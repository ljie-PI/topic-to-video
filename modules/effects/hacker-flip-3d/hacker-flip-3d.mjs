import { buildHackerFlip3d } from '../shared/kinetic-text.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s);
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    buildHackerFlip3d(timeline, q('.decode'), { text: data.text || 'IDEAS UNLOCKED', at: .08, duration: .8, stagger: .045, seed: params.seed ?? 42 });
    q('.label').textContent = data.label || 'A new perspective starts here.';
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
