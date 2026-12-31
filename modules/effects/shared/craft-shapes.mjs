// craft-shapes.mjs — optional paper-card and print-texture primitives used by
// reference implementations. Import these only when that visual language fits.

import { createSvg } from "../shared/scene-utils.mjs";

export function ensureHatchPattern(defs, id, { color = "var(--c-border)", opacity = 0.22, step = 8, strokeWidth = 1 } = {}) {
  if (!defs) return "none";
  if (!defs.querySelector(`[id="${id}"]`)) {
    const mid = +(step / 2).toFixed(2);
    const pat = createSvg("pattern", { id, width: step, height: step, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
    createSvg("line", { x1: mid, y1: 0, x2: mid, y2: step, stroke: color, "stroke-width": strokeWidth, "stroke-opacity": opacity }, pat);
  }
  return `url(#${id})`;
}

export function ensureAreaGradient(defs, id, { color = "var(--c-focus)", topOpacity = 0.2, bottomOpacity = 0.02, vertical = true } = {}) {
  if (!defs) return color;
  if (!defs.querySelector(`[id="${id}"]`)) {
    const g = createSvg("linearGradient", { id, x1: 0, y1: 0, x2: vertical ? 0 : 1, y2: vertical ? 1 : 0 }, defs);
    createSvg("stop", { offset: "0%", "stop-color": color, "stop-opacity": topOpacity }, g);
    createSvg("stop", { offset: "100%", "stop-color": color, "stop-opacity": bottomOpacity }, g);
  }
  return `url(#${id})`;
}

export function createCanvasHatchPattern(ctx, { color = "#888", alpha = 0.22, step = 8, lineWidth = 1 } = {}) {
  if (!ctx || typeof document === "undefined") return color;
  const tile = document.createElement("canvas"), s = Math.max(4, Math.round(step));
  tile.width = s; tile.height = s;
  const tc = tile.getContext("2d");
  if (!tc) return color;
  tc.save(); tc.globalAlpha = alpha; tc.strokeStyle = color; tc.lineWidth = lineWidth;
  tc.beginPath();
  tc.moveTo(-s * 0.5, s * 0.5); tc.lineTo(s * 0.5, -s * 0.5);
  tc.moveTo(0, s); tc.lineTo(s, 0);
  tc.moveTo(s * 0.5, s * 1.5); tc.lineTo(s * 1.5, s * 0.5);
  tc.stroke(); tc.restore();
  return ctx.createPattern(tile, "repeat") || color;
}

export function appendCraftCard(parent, {
  x, y, width, height, rx = 12,
  fill = "var(--c-card)",
  bordered = false, paperCard = false,
  stroke = "var(--c-border)", strokeWidth = 1,
  accent = null, shadow = false,
}) {
  const defaultShadow = "drop-shadow(0 1px 2px rgba(18,22,28,0.045)) drop-shadow(0 5px 12px rgba(18,22,28,0.032))";
  const rect = createSvg("rect", {
    x, y, width, height, rx, fill, stroke: bordered || paperCard ? stroke : "none", "stroke-width": bordered || paperCard ? strokeWidth : 0,
    ...(shadow ? { style: `filter:var(--card-filter, ${defaultShadow})` } : {}),
  }, parent);
  if (!bordered && !paperCard) return { rect, trim: null };
  const trim = createSvg("g", { class: "m-card-trim", "data-layout-ignore": "true" }, parent);
  const insetX = Math.max(4, Math.round(rx * 0.85));
  if (width > insetX * 2 + 4) {
    createSvg("line", {
      x1: x + insetX, y1: (y + 1.25).toFixed(2), x2: x + width - insetX, y2: (y + 1.25).toFixed(2),
      stroke: "#ffffff", "stroke-opacity": "0.68", "stroke-width": "1", "stroke-linecap": "round",
    }, trim);
  }
  if (accent && height >= 28) {
    const ay0 = y + Math.min(10, Math.round(height * 0.22)), ay1 = y + height - Math.min(10, Math.round(height * 0.22));
    if (ay1 > ay0 + 4) {
      createSvg("line", {
        x1: (x + 3.5).toFixed(1), y1: ay0, x2: (x + 3.5).toFixed(1), y2: ay1,
        stroke: accent, "stroke-width": "2.25", "stroke-linecap": "round",
      }, trim);
    }
  }
  return { rect, trim };
}

export function appendPortRing(parent, { cx, cy, r = 3, color = "var(--c-focus)", bg = "var(--c-card)", style = null, ring = false }) {
  const g = createSvg("g", { class: "m-port", "data-layout-ignore": "true", ...(style ? { style } : {}) }, parent);
  if (ring) createSvg("circle", { cx: Math.round(cx * 10) / 10, cy: Math.round(cy * 10) / 10, r, fill: bg, stroke: color, "stroke-width": "1" }, g);
  createSvg("circle", { cx: Math.round(cx * 10) / 10, cy: Math.round(cy * 10) / 10, r: Math.max(1.4, +(r * 0.42).toFixed(2)), fill: color }, g);
  return g;
}
