/** Dependency-free text builders. Pass a GSAP timeline; times are local seconds.
 * Call after document.fonts.ready. Returned nodes/render functions aid composition.
 */
const clamp = x => Math.max(0, Math.min(1, x));
function clock(tl, end, render) {
  const state = { t: 0 };
  render(0);
  tl.fromTo(state, { t: 0 }, { t: Math.max(end, 0.000001), duration: Math.max(end, 0.000001), ease: 'none', immediateRender: false, onUpdate: () => render(state.t) }, 0);
  return render;
}
function span(parent, text = '') {
  const el = document.createElement('span'); el.textContent = text; parent.append(el); return el;
}

/** accentRange uses JS string offsets [start,end); cursorColors is {main,accent}. */
export function buildDiscreteTyping(tl, targetEl, keyframes, { cursorEl = null, cursorColors = null, blinkHz = 2, totalDuration = 0 } = {}) {
  const frames = keyframes.map(f => ({ ...f }));
  return clock(tl, Math.max(totalDuration, frames.at(-1)?.at || 0), t => {
    const frame = frames.findLast(f => f.at <= t) || { text: '' };
    const text = String(frame.text); targetEl.replaceChildren();
    const [a, b] = frame.accentRange || [0, 0];
    targetEl.append(document.createTextNode(text.slice(0, a)));
    const accent = span(targetEl, text.slice(a, b)); accent.dataset.accent = '';
    accent.style.color = cursorColors?.accent || 'var(--c-focus)';
    targetEl.append(document.createTextNode(text.slice(b)));
    if (cursorEl) {
      cursorEl.style.opacity = String(1 - Math.floor(Math.max(0, t) * blinkHz * 2) % 2);
      cursorEl.style.color = (b > a && text.length > a && text.length <= b ? cursorColors?.accent : cursorColors?.main) || 'currentColor';
    }
  });
}

function hash(text, seed) {
  let h = (2166136261 ^ seed) >>> 0;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619);
  h = Math.imul(h ^ (h >>> 16), 0x21f0aaad); return (h ^ (h >>> 15)) >>> 0;
}
export function buildHackerFlip3d(tl, containerEl, { text, at = 0, duration = 0.8, stagger = 0.035, seed = 42, charset = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*' }) {
  const chars = Array.from(text), alphabet = Array.from(charset);
  if (!alphabet.length) throw new RangeError('charset must not be empty');
  containerEl.replaceChildren(); containerEl.style.perspective = '700px';
  const slots = chars.map(c => {
    const el = span(containerEl, c); Object.assign(el.style, { display: 'inline-block', whiteSpace: 'pre', transformOrigin: '50% 100%', minWidth: '0.6em' }); return el;
  });
  clock(tl, at + duration + Math.max(0, chars.length - 1) * stagger, t => slots.forEach((el, i) => {
    const elapsed = t - at - i * stagger, p = duration > 0 ? clamp(elapsed / duration) : +(elapsed >= 0);
    el.style.transform = `rotateX(${90 * (1 - p)}deg)`;
    el.style.opacity = elapsed < 0 ? '0' : '1';
    el.textContent = p >= .5 || /\s/.test(chars[i]) ? chars[i] : alphabet[hash(`${i}:${Math.floor(Math.max(0, elapsed) * 24)}`, seed) % alphabet.length];
  }));
  return slots;
}

export function buildVerticalTicker(tl, containerEl, { items, at = 0, stepDuration = 0.35, holdDuration = 0.8, ease = 'back.out(1.4)' }) {
  containerEl.replaceChildren();
  Object.assign(containerEl.style, { display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom' });
  const track = span(containerEl); track.style.display = 'block';
  const rows = items.map(item => { const el = span(track, String(item)); Object.assign(el.style, { display: 'block', whiteSpace: 'nowrap' }); return el; });
  const width = Math.max(0, ...rows.map(el => el.getBoundingClientRect().width));
  const height = Math.max(1, ...rows.map(el => el.getBoundingClientRect().height));
  Object.assign(containerEl.style, { width: `${width}px`, height: `${height}px` });
  rows.forEach(el => { el.style.height = `${height}px`; });
  rows.slice(1).forEach((_, i) => tl.fromTo(track, { y: -i * height }, { y: -(i + 1) * height, duration: stepDuration, ease, immediateRender: false }, at + holdDuration + i * (stepDuration + holdDuration)));
  return { track, rows, width, height };
}

/** Parts: {before, shared, after}. Both sentences must have the same shared word. */
export function buildSharedTextMorph(tl, containerEl, { fromParts, toParts, at = 0, duration = 0.45 }) {
  if (fromParts.shared !== toParts.shared) throw new Error('Morph requires identical shared text');
  containerEl.replaceChildren(); containerEl.style.position = 'relative';
  const make = parts => {
    const line = span(containerEl); Object.assign(line.style, { display: 'flex', justifyContent: 'center', whiteSpace: 'pre' });
    return { line, before: span(line, parts.before || ''), shared: span(line, parts.shared || ''), after: span(line, parts.after || '') };
  };
  const old = make(fromParts), next = make(toParts);
  Object.assign(next.line.style, { position: 'absolute', inset: '0' });
  const dx = next.shared.getBoundingClientRect().left - old.shared.getBoundingClientRect().left;
  next.shared.style.visibility = 'hidden';
  clock(tl, at + duration, t => {
    const p = duration > 0 ? clamp((t - at) / duration) : +(t >= at);
    old.shared.style.transform = `translateX(${dx * p}px)`;
    for (const el of [old.before, old.after]) el.style.clipPath = `inset(0 ${p * 100}% 0 0)`;
    for (const el of [next.before, next.after]) el.style.clipPath = `inset(0 0 0 ${(1 - p) * 100}%)`;
  });
  return { old, next, dx };
}
