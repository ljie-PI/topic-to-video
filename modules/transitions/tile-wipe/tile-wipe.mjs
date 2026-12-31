// tile-wipe — a transition between scenes (docs: tile-wipe.md). Square tiles
// light up outward from a point, cover the frame at the cut, optionally show a
// card for what comes next, then drain back to the point.
//
// Explicit init per modules/modules.md: the caller passes the root element,
// mount params, data, slot duration and GSAP; this module never reads
// HyperFrames globals, never infers params from a host, and never registers
// timelines globally. The caller owns the returned timeline.
//
//   init(root, { params, data, duration, gsap })
//     params: { width, height, region, originX, originY, cardX, cardY, top, bottom, left, right }
//       region (optional): { x, y, width, height } or [x, y, width, height] — clips tiles & plate to a partial region
//     data:   [{ at, label, title, emphasis, meta: [{ dot, strong, text }] }]
//             — "at" is the cut in local seconds
//     All times are local seconds: 0 = the mount's start, i.e. video seconds
//     for a full-length transition layer mounted at data-start="0".
//   returns { timeline, destroy }: a paused GSAP timeline plus a teardown that
//     kills it, so destroying/remounting leaves no driver behind.

export function init(root, { params = {}, data = [], duration = 0, gsap }) {
  const tl = gsap.timeline({ paused: true });
  const C = (n) => getComputedStyle(root).getPropertyValue(n).trim();
  const num = (v, d) => (v !== "" && v != null && Number.isFinite(Number(v)) ? Number(v) : d);
  // defaults are the landscape-presenter layout: tiles between the two 72 px bars, spreading from the character's laptop
  const W = num(params.width, root.clientWidth || 1920);
  const H = num(params.height, root.clientHeight || 1080);
  const rawRegion = params.region ?? params.rect ?? null;
  let LEFT = num(params.left, 0);
  let TOP = num(params.top, 72);
  let RIGHT = num(params.right, W);
  let BOTTOM = num(params.bottom, H);
  if (Array.isArray(rawRegion) && rawRegion.length >= 4) {
    LEFT = Math.round(num(rawRegion[0], 0));
    TOP = Math.round(num(rawRegion[1], 0));
    RIGHT = LEFT + Math.max(1, Math.round(num(rawRegion[2], W - LEFT)));
    BOTTOM = TOP + Math.max(1, Math.round(num(rawRegion[3], H - TOP)));
  } else if (rawRegion && typeof rawRegion === "object") {
    LEFT = Math.round(num(rawRegion.x ?? rawRegion.left, 0));
    TOP = Math.round(num(rawRegion.y ?? rawRegion.top, 0));
    RIGHT = rawRegion.width != null
      ? LEFT + Math.max(1, Math.round(num(rawRegion.width, W - LEFT)))
      : Math.round(num(rawRegion.right, W));
    BOTTOM = rawRegion.height != null
      ? TOP + Math.max(1, Math.round(num(rawRegion.height, H - TOP)))
      : Math.round(num(rawRegion.bottom, H));
  }
  const RW = Math.max(1, RIGHT - LEFT);
  const RH = Math.max(1, BOTTOM - TOP);
  const OX = num(params.originX, params.origin === 'center' ? LEFT + RW / 2 : rawRegion ? LEFT + Math.round(RW * 0.78) : 1504);
  const OY = num(params.originY, params.origin === 'center' ? TOP + RH / 2 : rawRegion ? TOP + Math.round(RH * 0.88) : 968);
  const CX = num(params.cardX, rawRegion ? LEFT + Math.round(RW * 0.12) : 240);
  const CY = num(params.cardY, rawRegion ? TOP + Math.round(RH * 0.38) : 410);
  const SPEED = 6500;
  const PITCH = 56, CELL = 48;
  const COLS = Math.ceil(RW / PITCH), X0 = LEFT + Math.round((RW - COLS * PITCH) / 2) + (PITCH - CELL) / 2;
  const ROWS = Math.ceil(RH / PITCH), Y0 = TOP + (PITCH - CELL) / 2;
  const PALETTE = [0, 1, 2, 3, 4].map((i) => C(`--c-tile${i}`));
  const plate = root.querySelector("#tw-plate");
  plate.style.left = LEFT + "px";
  plate.style.top = TOP + "px";
  plate.style.width = RW + "px";
  plate.style.height = RH + "px";
  const disc = (r) => `circle(${r}px at ${OX - LEFT}px ${OY - TOP}px)`;
  plate.style.clipPath = disc(0);

  // tiles: denser near the origin; seeded so every render is the same
  let seed = 1018;
  const rand = () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const host = root.querySelector("#tw-tiles");
  if (rawRegion || LEFT > 0 || RIGHT < W) {
    host.style.left = LEFT + "px";
    host.style.top = TOP + "px";
    host.style.width = RW + "px";
    host.style.height = RH + "px";
    host.style.overflow = "hidden";
  }
  const hostOffsetX = (rawRegion || LEFT > 0 || RIGHT < W) ? LEFT : 0;
  const hostOffsetY = (rawRegion || LEFT > 0 || RIGHT < W) ? TOP : 0;
  const tiles = [], dist = [], jit = [];
  let far = 0;
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const x = X0 + c * PITCH, y = Y0 + r * PITCH;
      const d = Math.hypot(x + CELL / 2 - OX, y + CELL / 2 - OY);
      far = Math.max(far, d);
      const score = rand() * 0.85 + (1 - d / 1800) * 0.45;
      const lvl = score < 0.3 ? 0 : score < 0.52 ? 1 : score < 0.72 ? 2 : score < 0.88 ? 3 : 4;
      const el = document.createElement("i");
      el.style.left = (x - hostOffsetX) + "px";
      el.style.top = (y - hostOffsetY) + "px";
      el.style.background = PALETTE[lvl];
      host.appendChild(el);
      tiles.push(el);
      dist.push(d);
      jit.push(rand());
    }
  }
  const R = far + 60;

  // a card: big label | title + emphasis, then a meta line of { dot, strong, text } parts
  let cardHost = root;
  if (rawRegion || LEFT > 0 || RIGHT < W) {
    cardHost = document.createElement("div");
    cardHost.style.position = "absolute";
    cardHost.style.left = LEFT + "px";
    cardHost.style.top = TOP + "px";
    cardHost.style.width = RW + "px";
    cardHost.style.height = RH + "px";
    cardHost.style.overflow = "hidden";
    cardHost.style.pointerEvents = "none";
    root.appendChild(cardHost);
  }
  const cardScale = (rawRegion || LEFT > 0 || RIGHT < W) ? Math.min(1, RW / 1920, RH / 1080) : 1;
  const makeCard = (cut, i) => {
    const card = document.createElement("div");
    card.className = "tw-card";
    card.id = `tw-card${i + 1}`;
    card.style.left = (CX - hostOffsetX) + "px";
    card.style.top = (CY - hostOffsetY) + "px";
    if (cardScale < 0.99) {
      card.style.transformOrigin = "left top";
      card.style.maxWidth = `${Math.round((RW - (CX - hostOffsetX) - 32) / cardScale)}px`;
    }
    const lb = document.createElement("div");
    lb.className = "lb";
    lb.textContent = cut.label;
    card.appendChild(lb);
    if (cut.title || cut.emphasis || (cut.meta && cut.meta.length)) {
      const col = document.createElement("div");
      col.className = "col";
      const ti = document.createElement("div");
      ti.className = "ti";
      ti.append(cut.title || "");
      if (cut.emphasis) { const b = document.createElement("b"); b.textContent = cut.emphasis; ti.append(b); }
      col.appendChild(ti);
      if (cut.meta && cut.meta.length) {
        const meta = document.createElement("div");
        meta.className = "meta";
        for (const m of cut.meta) {
          const s = document.createElement("span");
          if (m.dot) { const d = document.createElement("i"); d.style.background = m.dot; s.appendChild(d); }
          if (m.strong) { const b = document.createElement("b"); b.textContent = m.strong; s.appendChild(b); }
          if (m.text) s.append(m.text);
          meta.appendChild(s);
        }
        col.appendChild(meta);
      }
      card.appendChild(col);
    }
    cardHost.appendChild(card);
    return card;
  };

  const cuts = (Array.isArray(data) ? data : []).slice().sort((a, b) => a.at - b.at);
  cuts.forEach((cut, i) => {
    // covered at the cut, open again 0.55 s after it
    const s = cut.at - 0.45, e = s + 1.0;
    tl.fromTo(tiles, { opacity: 0, scale: 0.2 }, {
      opacity: 1, scale: 1, duration: 0.12, ease: "power2.out",
      stagger: (k) => dist[k] / SPEED + jit[k] * 0.04,
    }, s);
    tl.fromTo(plate, { clipPath: disc(0) }, { clipPath: disc(R), duration: R / SPEED, ease: "none" }, s + 0.16);
    if (cut.label) {
      const card = makeCard(cut, i);
      tl.fromTo(card, { opacity: 0, scale: 0.94 * cardScale }, { opacity: 1, scale: cardScale, duration: 0.25, ease: "power2.out" }, s + 0.42);
      tl.to(card, { opacity: 0, scale: 0.97 * cardScale, duration: 0.15, ease: "power2.in" }, e - 0.1);
    }
    // the tiles drain back toward the origin
    tl.to(plate, { clipPath: disc(0), duration: R / SPEED, ease: "none" }, e);
    tl.to(tiles, {
      opacity: 0, scale: 0.2, duration: 0.12, ease: "power2.in",
      stagger: (k) => (far - dist[k]) / SPEED + jit[k] * 0.03,
    }, e);
  });

  return {
    timeline: tl,
    destroy() { tl.kill(); },
  };
}
