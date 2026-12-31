import { finiteWave, clamp01 } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s);
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    const text = data.text || 'FIND THE SPARK';
    const chars = Array.from(text).map(c => {
      const slot = document.createElement('span'); slot.style.whiteSpace = 'pre';
      const dim = document.createElement('span'); dim.textContent = c; dim.style.opacity = '.15';
      const lit = document.createElement('span'); lit.className = 'lit'; lit.textContent = c;
      slot.append(dim, lit); q('.words').append(slot); return { slot, lit };
    });
    const bounds = q('.words').getBoundingClientRect();
    const centers = chars.map(({ slot }) => {
      const r = slot.getBoundingClientRect();
      return (r.left + r.width / 2 - bounds.left) - bounds.width / 2;
    });
    const clock = { t: 0 };
    const draw = () => {
      const t = clock.t;
      const angle = finiteWave(t, { duration: 2.8, cycles: 1.25, amplitude: 38, phase: -1.57, fadeEdge: .03 });
      q('.lamp').style.transform = `rotate(${angle}deg)`;
      chars.forEach(({ lit }, i) => {
        // Recompute coverage from local time, not previous frames: reverse seeks
        // produce exactly the same accumulated light exposure.
        let exposure = 0;
        for (let k = 0; k <= Math.floor(Math.min(t, 2.8) * 90); k++) {
          const a = finiteWave(k / 90, { duration: 2.8, cycles: 1.25, amplitude: 38, phase: -1.57, fadeEdge: .03 });
          const beamX = -Math.tan(a * Math.PI / 180) * 530;
          exposure += clamp01(1 - Math.abs(centers[i] - beamX) / 210) / 18;
        }
        const p = clamp01(exposure);
        lit.style.clipPath = `inset(0 ${(1-p)*100}% 0 0)`;
        lit.style.opacity = String(.7 + .3 * Math.max(0, Math.cos(angle / 38 + i * .2)));
      });
    }; draw();
    timeline.fromTo(clock, { t: 0 }, { t: duration, duration, ease: 'none', onUpdate: draw }, 0);
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
