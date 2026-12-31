// Deterministic local-time primitives. No ticker or global random state.
export const clamp01 = (x) => Math.max(0, Math.min(1, x));
export const lerp = (a, b, p) => a + (b - a) * p;
export const smoothstep = (p) => { const u = clamp01(p); return u * u * (3 - 2 * u); };

// FNV-1a over UTF-16 code units (including both halves of surrogate pairs).
export function hashString(str, seed = 0) {
  let h = (2166136261 ^ seed) >>> 0;
  for (let i = 0; i < String(str).length; i++) h = Math.imul(h ^ String(str).charCodeAt(i), 16777619) >>> 0;
  return h;
}

export function createPrng(seed) {
  let state = typeof seed === 'string' ? hashString(seed) : seed >>> 0;
  return () => {
    state = (state + 0x6D2B79F5) >>> 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t ^= t + Math.imul(t ^ (t >>> 7), 61 | t);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function finiteWave(t, { start = 0, duration, cycles = 1, amplitude = 1, phase = 0, fadeEdge = 0.15 }) {
  if (!(duration > 0) || t <= start || t >= start + duration) return 0;
  const u = (t - start) / duration;
  const edge = Math.max(0, Math.min(0.5, fadeEdge));
  const envelope = edge ? smoothstep(u / edge) * smoothstep((1 - u) / edge) : 1;
  return amplitude * envelope * Math.sin(2 * Math.PI * cycles * u + phase);
}

export function preparePathDraw(pathEl) {
  const length = pathEl.getTotalLength();
  if (!Number.isFinite(length) || length < 0) throw new RangeError('Path length must be finite and nonnegative');
  pathEl.style.strokeDasharray = `${length} ${length}`;
  pathEl.style.strokeDashoffset = String(length);
  return length;
}

// Reverse changes drawing direction, not playback direction; seek works both ways.
export function addPathDraw(tl, pathEl, { at = 0, duration, ease = 'power2.out', reverse = false }) {
  const length = preparePathDraw(pathEl);
  const offset = reverse ? -length : length;
  pathEl.style.strokeDashoffset = String(offset);
  tl.fromTo(pathEl, { strokeDashoffset: offset }, {
    strokeDashoffset: 0, duration, ease, immediateRender: false,
  }, at);
  return tl;
}
