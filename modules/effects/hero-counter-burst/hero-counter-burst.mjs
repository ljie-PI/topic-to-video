import { buildMultiPhaseCamera } from '../shared/camera.mjs';
export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const q = s => root.querySelector(s);
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    const COUNT_AT = .5, COUNT_DUR = 1.25, COUNT_EASE = 'power3.out';
    const START_OFFSET = Math.max(0, Math.min(.5, params.startOffset ?? .4));
    const target = Number.isFinite(data.value) ? data.value : 128;
    q('.label').textContent = data.label || 'Faster ideas. More possibilities.';
    const count = { p: 0 };
    q('.number').textContent = '0';
    q('.number').style.fontSize = '80px';
    timeline.fromTo(count, { p: 0 }, { p: 1, duration: COUNT_DUR, ease: COUNT_EASE, onUpdate() {
      q('.number').textContent = Math.round(target * count.p).toLocaleString('en-US');
      q('.number').style.fontSize = `${80 + 40 * count.p}px`;
    } }, COUNT_AT);
    root.querySelectorAll('.icon-pos').forEach((el, i) => {
      const x = +el.dataset.x, y = +el.dataset.y;
      el.style.left = `${900 + x}px`; el.style.top = `${480 + y}px`;
      gsap.set(el, { x: -x * (1 - START_OFFSET), y: -y * (1 - START_OFFSET) });
      gsap.set(el.firstElementChild, { scale: 0, opacity: 0 });
      timeline.fromTo(el, { x: -x * (1 - START_OFFSET), y: -y * (1 - START_OFFSET) }, { x: 0, y: 0, duration: COUNT_DUR, ease: COUNT_EASE, immediateRender: false }, COUNT_AT);
      timeline.fromTo(el.firstElementChild, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .55, ease: 'back.out(1.7)', immediateRender: false }, .12 + i * .06);
      const micro = { t: 0 };
      const draw = () => {
        el.querySelector('.hand').setAttribute('transform', `rotate(${micro.t * 160 + i * 30} 60 60)`);
        const s = 1 + .14 * Math.sin(micro.t * 8 + i);
        el.querySelector('.pulse').setAttribute('transform', `translate(60 60) scale(${s}) translate(-60 -60)`);
        el.querySelector('.flow').setAttribute('transform', `translate(${12 * Math.sin(micro.t * 5 + i)} 0)`);
      }; draw();
      timeline.fromTo(micro, { t: 0 }, { t: duration, duration, ease: 'none', onUpdate: draw }, 0);
    });
    buildMultiPhaseCamera(timeline, q('.camera'), [{ at: 0, duration: .01, scale: .92 }, { at: .3, duration: .5, scale: 1 }, { at: COUNT_AT + COUNT_DUR + .25, duration: .9, scale: 1.08 }]);
    timeline.seek(0, false);
  });
  return { timeline, ready, seek(t) { if (!dead) timeline.seek(Math.max(0, Math.min(duration, t)), false); }, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
