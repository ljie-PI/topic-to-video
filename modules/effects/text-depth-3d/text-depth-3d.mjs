
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s);
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    const n = Math.max(3, Math.min(12, Math.round(params.layers ?? 7)));
    const dx = params.dx ?? 3, dy = params.dy ?? 3;
    const text = data.text || 'BEYOND THE FLAT';
    const layers = [];
    for (let i = n - 1; i >= 0; i--) {
      const el = document.createElement('div'); el.className = 'depth-layer' + (i === 0 ? ' front' : '');
      el.textContent = text; if (i) el.setAttribute('aria-hidden', 'true'); q('.depth').append(el); layers.push({ el, i });
    }
    const state = { t: 0 };
    const draw = () => layers.forEach(({ el, i }) => {
      const p = Math.max(0, Math.min(1, (state.t - (n-1-i) * .045) / .7));
      const eased = 1 - (1-p)**3;
      el.style.transform = `translate(${i*dx*eased}px, ${i*dy*eased + (1-eased)*65}px)`;
      el.style.opacity = String((i === 0 ? 1 : Math.max(.12, .8-i*.09)) * eased);
      el.style.clipPath = `inset(0 ${(1-eased)*100}% 0 0)`;
    }); draw();
    timeline.fromTo(state, { t: 0 }, { t: duration, duration, ease: 'none', onUpdate: draw }, 0);
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
