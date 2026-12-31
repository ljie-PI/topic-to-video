import { buildMultiPhaseCamera } from '../shared/camera.mjs';
import { finiteWave } from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 4, gsap }) {
  const original = root.innerHTML;
  const d = Math.max(.2, Number(duration) || 4);
  root.style.width = `${params.width || 1920}px`;
  root.style.height = `${params.height || 1080}px`;
  const timeline = gsap.timeline({ paused: true });
  let dead = false, render = () => {};
  const ready = (async () => {
    await document.fonts.ready;
    if (dead) return;
    buildMultiPhaseCamera(timeline, root.querySelector('.camera'), [
      { at:0, duration:d*.28, scale:.78 },
      { at:d*.34, duration:d*.24, scale:1 },
      { at:d*.66, duration:d*.30, scale:1.48, y:-45 },
    ]);
    const drift = root.querySelector('.drift');
    render = t => {
      const x = params.drift ? finiteWave(t, { duration:d, cycles:1, amplitude:7 }) : 0;
      drift.style.transform = `translate(${x}px,0px)`;
    };
  })();
  return { timeline, ready, seek(t) { if (!dead) { timeline.seek(t, false); render(t); } },
    destroy() { dead = true; timeline.kill(); root.innerHTML = original; root.removeAttribute('style'); } };
}
