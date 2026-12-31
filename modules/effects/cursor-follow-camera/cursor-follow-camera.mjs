import { buildCursorFollowCamera } from '../shared/camera.mjs';
import { buildDiscreteTyping } from '../shared/kinetic-text.mjs';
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
    const text = String(data.text || 'find the signal / connect evidence / explain the unexpected');
    const chars = Array.from(text), frames = [{at:0, text:''}];
    for (let i=1;i<=chars.length;i++) frames.push({at:d*(.08+.84*i/chars.length), text:chars.slice(0,i).join('')});
    const typed = root.querySelector('.typed'), cursor = root.querySelector('.cursor');
    const stops = [];
    try {
      const probe = document.createElement('span');
      probe.style.cssText = 'position:absolute;visibility:hidden;white-space:pre;font:inherit';
      typed.parentElement.append(probe);
      try {
        const widths = frames.map(f => { probe.textContent=f.text; return probe.getBoundingClientRect().width; });
        const stage = root.getBoundingClientRect();
        const ratio = (params.width || 1920) / stage.width;
        if (!widths.at(-1) || !Number.isFinite(ratio)) throw new Error('font measurement unavailable');
        const anchor = 284 + widths[Math.floor(chars.length/2)]*ratio;
        frames.forEach((f,i) => {
          if (f.at >= d*.5) stops.push({at:f.at, x:Math.max(0,284+widths[i]*ratio-anchor), y:0, duration:d*.84/chars.length, ease:'none'});
        });
      } finally { probe.remove(); }
    } catch { stops.length=0; }
    render = buildDiscreteTyping(timeline, typed, frames, {cursorEl:cursor, totalDuration:d});
    buildCursorFollowCamera(timeline, root.querySelector('.world'), stops);
  })();
  return { timeline, ready, seek(t) { if (!dead) { timeline.seek(t, false); render(t); } },
    destroy() { dead = true; timeline.kill(); root.innerHTML = original; root.removeAttribute('style'); } };
}
