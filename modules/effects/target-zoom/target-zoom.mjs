import { measureTargetOffset, buildTargetZoom, buildMultiPhaseCamera } from '../shared/camera.mjs';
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
    const outer = root.querySelector('.outer'), inner = root.querySelector('.inner');
    const measure = el => measureTargetOffset(el, root, { width: params.width || 1920, height: params.height || 1080 });
    const target = measure(root.querySelector('.target'));
    if (params.mode === 'viewport') {
      const first = measure(root.querySelector('.waypoint'));
      const s = Math.min(1.7, first.maxScale, target.maxScale);
      buildMultiPhaseCamera(timeline, outer, [
        { at: d*.06, duration: d*.27, scale:s, x:-first.offsetX*s, y:-first.offsetY*s },
        { at: d*.4, duration:d*.27, scale:s, x:-target.offsetX*s, y:-target.offsetY*s },
        { at:d*.7, duration:d*.14, scale:1, x:0, y:0 },
      ]);
    } else {
      buildTargetZoom(timeline, { outerEl:outer, innerEl:inner, ...target,
        scale:Math.min(Math.max(1, Number(params.scale) || 2.15), target.maxScale),
        at:d*.08, duration:d*.32, resetAt:d*.68, resetDuration:d*.16 });
    }
  })();
  return { timeline, ready, seek(t) { if (!dead) { timeline.seek(t, false); render(t); } },
    destroy() { dead = true; timeline.kill(); root.innerHTML = original; root.removeAttribute('style'); } };
}
