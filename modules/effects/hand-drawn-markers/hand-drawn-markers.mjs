import { addHandDrawnMarker } from '../shared/markers.mjs';

// Convert the helper's centerlines to solid ribbon silhouettes; no rendered strokes.
function solidify(group, color) {
  for (const path of [...group.querySelectorAll('path[stroke]')]) {
    const n = Math.max(12, Math.ceil(path.getTotalLength() / 3));
    const length = path.getTotalLength(), left = [], right = [];
    for (let i = 0; i <= n; i++) {
      const s = length * i / n, p = path.getPointAtLength(s);
      const a = path.getPointAtLength(Math.max(0, s - .5));
      const b = path.getPointAtLength(Math.min(length, s + .5));
      const d = Math.hypot(b.x-a.x, b.y-a.y) || 1;
      const dx = -(b.y-a.y) / d * 3, dy = (b.x-a.x) / d * 3;
      left.push(`${p.x+dx},${p.y+dy}`); right.push(`${p.x-dx},${p.y-dy}`);
    }
    const ribbon = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    ribbon.setAttribute('d', `M${left.join(' L')} L${right.reverse().join(' L')} Z`);
    ribbon.setAttribute('fill', color); ribbon.setAttribute('stroke', 'none');
    group.append(ribbon); path.remove();
  }
  group.querySelectorAll('path').forEach(p => p.setAttribute('stroke', 'none'));
}

export function init(root, { params = {}, data = {}, duration = 3.5, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const kinds = ['highlighter', 'circle', 'burst', 'underline', 'frame'];
  const svg = root.querySelector('svg'), groups = [];
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    if (data.title) root.querySelector('h1').textContent = data.title;
    const box = root.getBoundingClientRect();
    const sx = (root.clientWidth || 1920) / box.width, sy = (root.clientHeight || 1080) / box.height;
    root.querySelectorAll('[data-word]').forEach((el, i) => {
      if (data.words?.[i]) el.textContent = data.words[i];
    });
    const rects = [...root.querySelectorAll('[data-word]')].map(el => el.getBoundingClientRect());
    rects.forEach((r, i) => {
      const kind = params.variant && kinds.includes(params.variant) ? params.variant : kinds[i];
      const at = .25 + i * .48, draw = .38;
      const group = addHandDrawnMarker(timeline, svg, { kind, at, duration: draw,
        rect: { x: (r.x-box.x)*sx-9, y: (r.y-box.y)*sy-5, width: r.width*sx+18, height: r.height*sy+10 },
        color: 'var(--c-focus)', opacity: kind === 'highlighter' ? .24 : .8, seed: params.seed ?? 19 });
      solidify(group, 'var(--c-focus)');
      group.setAttribute('opacity', '1');
      group.querySelectorAll('path').forEach(path => path.setAttribute('fill-opacity', kind === 'highlighter' ? '.24' : '1'));
      const clip = document.createElementNS(svg.namespaceURI, 'clipPath');
      clip.id = `t09-marker-${i}`; clip.setAttribute('clipPathUnits', 'userSpaceOnUse');
      const rect = document.createElementNS(svg.namespaceURI, 'rect');
      rect.setAttribute('x', String((r.x-box.x)*sx-45)); rect.setAttribute('y', '0');
      rect.setAttribute('height', '1080'); clip.append(rect); svg.append(clip);
      group.setAttribute('clip-path', `url(#${clip.id})`);
      groups.push({ group, at, draw, rect, width: r.width*sx+90 });
    });
    seek(0);
  });
  function seek(t) {
    if (dead) return;
    t = Math.max(0, Math.min(duration, t)); timeline.seek(t, false);
    for (const { group, at, draw, rect, width } of groups) {
      const p = Math.max(0, Math.min(1, (t-at)/draw));
      group.style.visibility = p ? 'visible' : 'hidden';
      group.style.removeProperty('clip-path');
      rect.setAttribute('width', String(width*p));
    }
  }
  return { timeline, ready, seek, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
