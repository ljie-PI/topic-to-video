import { buildDiscreteTyping } from '../shared/kinetic-text.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s);
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    const frames = data.keyframes || [
      { at: 0, text: 'MAKE ' }, { at: .15, text: 'MAKE IT' },
      { at: .3, text: 'MAKE IT RAEL', accentRange: [8, 12] },
      { at: .5, text: 'MAKE IT R', accentRange: [8, 9] },
      { at: .7, text: 'MAKE IT REAL', accentRange: [8, 12] },
      { at: 1.05, text: 'MAKE IT REAL\nNOT JUST LOUD.', accentRange: [21, 26] },
      { at: 1.65, text: 'LESS NOISE.', accentRange: [5, 11] },
      { at: 2.15, text: 'MORE SIGNAL.', accentRange: [5, 12] }
    ];
    buildDiscreteTyping(timeline, q('.typed'), frames, { cursorEl: q('.cursor'), cursorColors: { main: 'var(--c-ink)', accent: 'var(--c-focus)' }, blinkHz: 1.5, totalDuration: duration });
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
