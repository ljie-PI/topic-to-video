/** Finite, seekable vector annotations. No global ticker or external dependencies. */
const NS = 'http://www.w3.org/2000/svg';
const clamp = x => Math.max(0, Math.min(1, x));
function svg(tag, attrs, parent) {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  parent.append(el); return el;
}
function clock(tl, end, render) {
  const state = { t: 0 }, duration = Math.max(end, .000001);
  render(0);
  tl.fromTo(state, { t: 0 }, { t: duration, duration, ease: 'none', immediateRender: false, onUpdate: () => render(state.t) }, 0);
}
export function addHandDrawnMarker(tl, svgRoot, { kind, rect, at = 0, duration = .45, color = 'var(--c-focus)', opacity = .28, seed = 7 }) {
  const { x, y, width: w, height: h } = rect;
  if (!['highlighter', 'circle', 'burst', 'underline', 'frame'].includes(kind)) throw new RangeError(`Unknown marker: ${kind}`);
  const group = svg('g', { opacity, 'data-marker': kind }, svgRoot);
  const jitter = i => { const n = Math.imul((seed ^ i) + 1, 0x45d9f3b); return ((n ^ (n >>> 16)) >>> 0) / 4294967296 * 3 - 1.5; };
  const paths = [];
  const path = d => paths.push(svg('path', { d, fill: 'none', stroke: color, 'stroke-width': 4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, group));
  if (kind === 'highlighter') svg('path', { d: `M${x},${y + jitter(1)} L${x+w},${y+jitter(2)} L${x+w},${y+h} L${x},${y+h+jitter(3)}Z`, fill: color }, group);
  if (kind === 'circle') {
    const points = Array.from({ length: 49 }, (_, i) => { const a = i / 48 * Math.PI * 2; return `${x+w/2+(w/2+4+jitter(i))*Math.cos(a)},${y+h/2+(h/2+4+jitter(i+50))*Math.sin(a)}`; });
    path(`M${points.join(' L')}Z`);
  }
  if (kind === 'underline') path(`M${x},${y+h+4} Q${x+w*.5},${y+h+10+jitter(3)} ${x+w},${y+h+3}`);
  if (kind === 'frame') for (let i = 0; i < 2; i++) path(`M${x+jitter(i)},${y+h+2} L${x-2},${y+jitter(i+2)} L${x+w+2},${y-2+jitter(i+4)} L${x+w+jitter(i+6)},${y+h+2} L${x},${y+h+jitter(i+8)}`);
  if (kind === 'burst') for (let i = 0; i < 10; i++) {
    const a = i / 10 * Math.PI * 2, cx = x+w/2, cy = y+h/2;
    path(`M${cx+(w/2+8)*Math.cos(a)},${cy+(h/2+8)*Math.sin(a)} L${cx+(w/2+19+jitter(i))*Math.cos(a)},${cy+(h/2+19)*Math.sin(a)}`);
  }
  const lengths = paths.map(p => { const n = p.getTotalLength(); p.style.strokeDasharray = String(n); p.style.strokeDashoffset = String(n); return n; });
  clock(tl, at+duration, t => {
    const p = duration > 0 ? clamp((t-at)/duration) : +(t >= at);
    group.style.visibility = p === 0 ? 'hidden' : 'visible';
    if (kind === 'highlighter') group.style.clipPath = `inset(0 ${(1-p)*100}% 0 0)`;
    paths.forEach((el, i) => { el.style.strokeDashoffset = String(lengths[i]*(1-p)); });
  });
  return group;
}
function div(parent, styles = {}) {
  const el = document.createElement('div'); Object.assign(el.style, styles); parent.append(el); return el;
}
export function addAiTrackingBox(tl, overlayRoot, { keyframes, label = 'TARGET', confidence = null, color = 'var(--c-focus)' }) {
  const box = div(overlayRoot, { position: 'absolute', color, pointerEvents: 'none' });
  for (const [top, left] of [[true,true],[true,false],[false,true],[false,false]]) {
    const corner = div(box, { position: 'absolute', width: '14px', height: '14px', background: color, clipPath: 'polygon(0 0,100% 0,100% 25%,25% 25%,25% 100%,0 100%)', transform: `scale(${left?1:-1},${top?1:-1})` });
    corner.style[top?'top':'bottom'] = '0'; corner.style[left?'left':'right'] = '0';
  }
  const tag = div(box, { position: 'absolute', bottom: '100%', whiteSpace: 'nowrap' });
  clock(tl, keyframes.at(-1)?.at || 0, t => {
    let i = keyframes.findLastIndex(f => f.at <= t); i = Math.max(0,i);
    const a = keyframes[i], b = keyframes[i+1] || a;
    if (!a) { box.style.visibility = 'hidden'; return; }
    box.style.visibility = t < keyframes[0].at ? 'hidden' : 'visible';
    const p = b.at > a.at ? clamp((t-a.at)/(b.at-a.at)) : 0;
    for (const [key, css] of [['x','left'],['y','top'],['width','width'],['height','height']]) box.style[css] = `${a[key]+(b[key]-a[key])*p}px`;
    const ca = Number.isFinite(a.confidence) ? a.confidence : confidence;
    const cb = Number.isFinite(b.confidence) ? b.confidence : ca;
    const c = Number.isFinite(ca) ? ca + (cb-ca)*p : null;
    tag.textContent = label + (c === null ? '' : ` ${Math.round(c*100)}%`);
  });
  return box;
}
export function addCursorClickRipple(tl, overlayRoot, { from, to, moveAt = 0, moveDuration = .45, pressAt = .5, pressDuration = .14, targetEl = null, rippleColor = 'var(--c-focus)' }) {
  const cursor = div(overlayRoot, { position: 'absolute', width: '20px', height: '26px', background: 'currentColor', clipPath: 'polygon(0 0,100% 65%,58% 70%,40% 100%)', transformOrigin: '0 0', pointerEvents: 'none' });
  const ripple = div(overlayRoot, { position: 'absolute', left: `${to.x}px`, top: `${to.y}px`, width: '44px', height: '44px', borderRadius: '50%', background: rippleColor, pointerEvents: 'none', opacity: '0' });
  const depth = targetEl ? getComputedStyle(targetEl).getPropertyValue('--action-depth').trim() || '6px' : '6px';
  const baseTransform = targetEl?.style.transform || '';
  const release = pressAt+pressDuration, rebound = .35;
  clock(tl, Math.max(moveAt+moveDuration, release+.6), t => {
    const p = moveDuration > 0 ? clamp((t-moveAt)/moveDuration) : +(t>=moveAt);
    const r = clamp((t-release)/rebound), c = 1.6, q = r-1;
    const back = 1+(c+1)*q*q*q+c*q*q;
    const scale = t < pressAt ? 1 : t < release ? 1-.1*clamp((t-pressAt)/Math.max(pressDuration,.000001)) : .9+.1*back;
    cursor.style.transform = `translate(${from.x+(to.x-from.x)*p}px,${from.y+(to.y-from.y)*p}px) scale(${scale})`;
    if (targetEl) { targetEl.style.transform = `${baseTransform} scale(${scale})`; targetEl.style.setProperty('--action-depth', `calc(${depth} * ${1-(1-scale)*7})`); }
    const u = clamp((t-release)/.6);
    ripple.style.opacity = t <= release || u >= 1 ? '0' : String(.32*Math.sin(Math.PI*u));
    ripple.style.transform = `translate(-50%,-50%) scale(${.2+u*1.8})`;
  });
  return { cursor, ripple };
}
