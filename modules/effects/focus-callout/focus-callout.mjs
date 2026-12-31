// focus-callout.mjs — optional focal viewport and exterior-callout reference implementation
// (docs: focus-callout.md). Explicit init per modules/modules.md.

import {
  addProgressTween, appendTextBlock, clamp, createSvg, cueTime, fitTextBlock, measureTextWidth, num, prepareStage,
} from "../shared/scene-utils.mjs";
import { appendCraftCard, appendPortRing } from "../shared/craft-shapes.mjs";

function pickSide(vp, W, H, top, pref) {
  const m = { right: W - (vp.x + vp.w), bottom: H - (vp.y + vp.h), left: vp.x, top: vp.y - top };
  return pref && pref !== "auto" && m[pref] >= 180 ? pref : Object.entries(m).sort((a, b) => b[1] - a[1])[0][0];
}

function bandFor(side, vp, W, H, top, pad, gap) {
  if (side === "left") return { x: pad, y: top, w: Math.max(160, vp.x - pad - gap), h: H - top - pad };
  if (side === "top") return { x: vp.x, y: top, w: vp.w, h: Math.max(110, vp.y - top - gap) };
  if (side === "bottom") return { x: vp.x, y: vp.y + vp.h + gap, w: vp.w, h: Math.max(110, H - pad - (vp.y + vp.h + gap)) };
  return { x: vp.x + vp.w + gap, y: top, w: Math.max(160, W - pad - (vp.x + vp.w + gap)), h: H - top - pad };
}

function extAnchor(side, anchor, vp) {
  const rx = num(anchor?.x, 0.5), ry = num(anchor?.y, 0.5);
  const nx = clamp(rx > 1.05 ? (rx - vp.x) / Math.max(1, vp.w) : rx, 0.08, 0.92);
  const ny = clamp(ry > 1.05 ? (ry - vp.y) / Math.max(1, vp.h) : ry, 0.08, 0.92);
  return side === "left" ? { x: vp.x - 4, y: Math.round(vp.y + ny * vp.h) }
    : side === "top" ? { x: Math.round(vp.x + nx * vp.w), y: vp.y - 4 }
    : side === "bottom" ? { x: Math.round(vp.x + nx * vp.w), y: vp.y + vp.h + 4 }
    : { x: vp.x + vp.w + 4, y: Math.round(vp.y + ny * vp.h) };
}

function normCrop(crop, natW, natH) {
  if (!crop) return { nx: 0, ny: 0, nw: 1, nh: 1 };
  const rx = num(crop.x, 0), ry = num(crop.y, 0), rw = num(crop.w ?? crop.width, 1), rh = num(crop.h ?? crop.height, 1);
  const px = rw > 1.05 || rh > 1.05 || rx > 1.05 || ry > 1.05;
  const nx = clamp(px ? rx / Math.max(1, natW) : rx, 0, 0.92), ny = clamp(px ? ry / Math.max(1, natH) : ry, 0, 0.92);
  return { nx, ny, nw: clamp(px ? rw / Math.max(1, natW) : rw, 0.15, 1 - nx), nh: clamp(px ? rh / Math.max(1, natH) : rh, 0.15, 1 - ny) };
}

const pct = (v) => (clamp(v, 0, 0.95) * 100).toFixed(2);
const viewBoxCss = ({ nx, ny, nw, nh }) => `inset(${pct(ny)}% ${pct(1 - nx - nw)}% ${pct(1 - ny - nh)}% ${pct(nx)}%)`;

function measureStops(stops, cardW, svg) {
  const badgeW = Math.max(46, Math.ceil(measureTextWidth("88", 22, { svg, weight: 500, mono: true, tabular: true })) + 16);
  const badgeTop = cardW < badgeW + 184, padX = 16, padV = 13, detGap = 6;
  const textX = badgeTop ? padX : 16 + badgeW + 12, innerW = Math.max(68, cardW - textX - padX);
  return stops.map((stop) => {
    const lbl = fitTextBlock(stop.label, { maxWidth: innerW, preferredSize: 27, minSize: 26, preferredLines: 2, svg, weight: 600 });
    const det = stop.detail ? fitTextBlock(stop.detail, { maxWidth: innerW, preferredSize: 22, minSize: 22, preferredLines: 2, svg, weight: 400 }) : null;
    const th = lbl.height + (det ? detGap + det.height : 0);
    return { stop, lbl, det, badgeW, badgeTop, padX, detGap, textX, innerW, h: badgeTop ? 48 + th + padV : Math.max(70, padV * 2 + th) };
  });
}

export function init(root, { params = {}, data = {}, duration = 0, gsap }) {
  const hasTarget = Boolean(data?.targetRect && typeof data.targetRect === "object");
  const scene = prepareStage(root, params, gsap, {
    prefix: "fc", padX: 22, baseTop: 22, enterDuration: 0.4, easing: "power2.out", title: params.title || data?.title || "",
  }, ({ tl, uid, svg, width: W, height: H, isPortrait, enterDuration, easing, padX: pad, contentTop }) => {
    const vpEl = root.querySelector("#fc-viewport"), imgEl = root.querySelector("#fc-img");
    const src = String(params.src || data?.src || "").trim();
    const raw = Array.isArray(data) ? data : Array.isArray(data?.stops) ? data.stops : [];
    const stops = raw.map((s, idx) => ({
      index: idx, crop: s.crop || null, anchor: s.anchor || { x: 0.78, y: 0.25 + (idx * 0.25) % 0.6 },
      label: String(s.label || `重点 ${idx + 1}`), detail: s.detail ? String(s.detail) : "",
      side: s.side ? String(s.side).toLowerCase() : null, at: cueTime(s.at, idx * 1.1),
    }));

    const availW = W - pad * 2, availH = H - contentTop - pad, gap = 40;
    const reqSide = String(params.side || stops[0]?.side || "auto").toLowerCase();
    const side0 = reqSide !== "auto" ? reqSide : isPortrait || W < 760 ? "bottom" : "right";

    let vp;
    if (hasTarget) {
      const tr = data.targetRect, tx = clamp(Math.round(num(tr.x, pad)), 8, W - 120), ty = clamp(Math.round(num(tr.y, contentTop)), contentTop, H - 120);
      vp = { x: tx, y: ty, w: clamp(Math.round(num(tr.width ?? tr.w, availW * 0.58)), 120, W - tx - 8), h: clamp(Math.round(num(tr.height ?? tr.h, availH)), 120, H - ty - 8) };
    } else if (side0 === "left" || side0 === "right") {
      let cw = clamp(Math.round(availW * 0.36), 250, 360);
      const wideW = Math.max(cw, Math.min(Math.round(availW * 0.48), availW - 220 - gap));
      if (stops.length && wideW > cw) {
        const pre = measureStops(stops, cw, svg);
        const sumH = pre.reduce((s, m) => s + m.h, 0) + (pre.length - 1) * 14;
        if (sumH > availH || pre.some((m) => m.lbl.lines.length > 2 || (m.det && m.det.lines.length > 2))) cw = wideW;
      }
      const vw = Math.max(220, availW - cw - gap);
      vp = { x: side0 === "left" ? pad + cw + gap : pad, y: contentTop, w: vw, h: availH };
    } else {
      const pre = stops.length ? measureStops(stops, availW, svg) : [];
      const maxH = pre.length ? Math.max(...pre.map((m) => m.h)) : 168;
      const capH = Math.max(140, availH - 140 - gap);
      const ch = clamp(Math.max(Math.round(availH * 0.34), maxH + 8), Math.min(172, capH), capH);
      const vh = Math.max(140, availH - ch - gap);
      vp = { x: pad, y: side0 === "top" ? contentTop + ch + gap : contentTop, w: availW, h: vh };
    }

    const firstAt = stops.length ? Math.min(...stops.map((s) => s.at)) : Infinity;
    const reflowDuration = Math.max(0.42, enterDuration * 1.3);
    const delayed = !hasTarget && firstAt > 0;
    const full = { x: pad, y: contentTop, w: availW, h: availH };
    let targetFrame;
    const annotationLayers = [];
    if (src) {
      Object.assign(vpEl.style, { display: "block", left: `${vp.x}px`, top: `${vp.y}px`, width: `${vp.w}px`, height: `${vp.h}px` });
      imgEl.src = src;
      const natW = num(params.intrinsicWidth, vp.w), natH = num(params.intrinsicHeight, vp.h);
      const boxes = stops.map((s) => ({ at: s.at, box: normCrop(s.crop, natW, natH) }));
      const first = boxes[0]?.box || normCrop(null, natW, natH);
      imgEl.style.objectViewBox = viewBoxCss(first);
      if (boxes.length) tl.set(imgEl, { objectViewBox: viewBoxCss(first) }, 0);
      for (let i = 1; i < boxes.length; i++) {
        const a = boxes[i - 1].box, b = boxes[i].box;
        addProgressTween(tl, {
          at: boxes[i].at, duration: Math.max(0.42, enterDuration * 1.3), ease: easing,
          onUpdate: (p) => { imgEl.style.objectViewBox = viewBoxCss({ nx: a.nx + (b.nx - a.nx) * p, ny: a.ny + (b.ny - a.ny) * p, nw: a.nw + (b.nw - a.nw) * p, nh: a.nh + (b.nh - a.nh) * p }); },
        });
      }
    } else {
      vpEl.style.display = "none";
      imgEl.removeAttribute("src");
      targetFrame = createSvg("rect", {
        x: vp.x, y: vp.y, width: vp.w, height: vp.h, rx: 12,
        fill: hasTarget ? "none" : "var(--c-surface)",
        stroke: "none", "stroke-width": 0,
      }, createSvg("g", { class: "fc-target-frame" }, svg));
    }
    if (delayed) {
      const apply = (p) => {
        annotationLayers.forEach((g) => { g.style.opacity = p >= 1 ? "1" : "0"; });
        const v = Object.fromEntries(Object.keys(vp).map((k) => [k, full[k] + (vp[k] - full[k]) * p]));
        if (src) Object.assign(vpEl.style, { left: `${v.x}px`, top: `${v.y}px`, width: `${v.w}px`, height: `${v.h}px` });
        if (targetFrame) for (const [k, attr] of [['x', 'x'], ['y', 'y'], ['w', 'width'], ['h', 'height']]) targetFrame.setAttribute(attr, v[k]);
      };
      apply(0);
      if (Number.isFinite(firstAt)) addProgressTween(tl, { at: firstAt, duration: reflowDuration, ease: easing, onUpdate: apply });
    }
    if (!stops.length) return;

    const bySide = new Map();
    for (const s of stops) {
      const side = hasTarget ? pickSide(vp, W, H, contentTop, s.side || side0) : side0;
      bySide.set(side, [...(bySide.get(side) || []), s]);
    }
    const leadersLayer = createSvg("g", { class: "fc-leaders" }, svg), cardsLayer = createSvg("g", { class: "fc-cards" }, svg);

    annotationLayers.push(leadersLayer, cardsLayer);
    if (delayed) annotationLayers.forEach((g) => { g.style.opacity = "0"; });
    bySide.forEach((list, side) => {
      const band = bandFor(side, vp, W, H, contentTop, pad, hasTarget ? 34 : gap);
      const measured = measureStops(list, band.w, svg), stackGap = 14;
      const stackH = measured.reduce((s, m) => s + m.h, 0) + Math.max(0, measured.length - 1) * stackGap;
      const canStack = (side === "left" || side === "right") && measured.length > 1 && stackH <= band.h;
      let curY = band.y + Math.max(0, Math.round((band.h - stackH) / 2));
      const ordered = measured.slice().sort((a, b) => a.stop.at - b.stop.at || a.stop.index - b.stop.index);

      measured.forEach(({ stop, lbl, det, h, badgeW, badgeTop, padX, detGap, textX, innerW }) => {
        const cy = clamp(canStack ? curY : band.y + Math.max(0, Math.round((band.h - h) / 2)), contentTop, Math.max(contentTop, H - pad - h));
        if (canStack) curY += h + stackGap;
        const box = { x: band.x, y: cy, w: band.w, h }, a = extAnchor(side, stop.anchor, vp);
        const p = side === "left" ? { x: box.x + box.w, y: Math.round(box.y + h / 2) } : side === "top" ? { x: Math.round(box.x + box.w / 2), y: box.y + h } : side === "bottom" ? { x: Math.round(box.x + box.w / 2), y: box.y } : { x: box.x, y: Math.round(box.y + h / 2) };
        const mx = Math.round((a.x + p.x) / 2), my = Math.round((a.y + p.y) / 2);
        const d = side === "left" || side === "right" ? `M ${a.x} ${a.y} L ${mx} ${a.y} L ${mx} ${p.y} L ${p.x} ${p.y}` : `M ${a.x} ${a.y} L ${a.x} ${my} L ${p.x} ${my} L ${p.x} ${p.y}`;

        const lg = createSvg("g", { class: "fc-leader-item" }, leadersLayer);
        const path = createSvg("path", { d, fill: "none", stroke: "var(--c-focus)", "stroke-width": "1.5", "stroke-linecap": "round", "stroke-linejoin": "round", pathLength: "1", style: stop.at > 0 ? "stroke-dasharray:1;stroke-dashoffset:1;opacity:0" : "stroke-dasharray:1;stroke-dashoffset:0;opacity:1" }, lg);
        const pin = appendPortRing(lg, { cx: a.x, cy: a.y, r: 3, color: "var(--c-focus)", style: stop.at > 0 ? "opacity:0" : "opacity:1" });

        const cg = createSvg("g", { class: "fc-card", id: `${uid}-c-${stop.index}` }, cardsLayer);
        cg.style.setProperty("--card-fill", "var(--c-focus-tint)");

        cg.style.setProperty("--card-title", "var(--c-ink)");
        appendCraftCard(cg, { x: box.x, y: box.y, width: box.w, height: h, rx: 12, fill: "var(--card-fill)" });

        const bg = createSvg("g", { class: "fc-badge", "data-text-role": "ui" }, cg);
        bg.style.setProperty("--badge-text", "var(--c-focus)");
        const bh = badgeTop ? 30 : 32, bx = box.x + (badgeTop ? padX : 16), by = badgeTop ? box.y + 10 : Math.round(box.y + (h - bh) / 2);
        createSvg("rect", { x: bx, y: by, width: badgeW, height: bh, rx: Math.round(bh / 2), fill: "var(--c-surface)", stroke: "none", "stroke-width": 0 }, bg);
        appendTextBlock(bg, { fontSize: 22, lines: [String(stop.index + 1).padStart(2, "0")], lineHeight: 26, height: 24 }, { x: bx + Math.round(badgeW / 2), topY: by + Math.round((bh - 24) / 2), maxWidth: badgeW - 8, anchor: "middle", fill: "var(--badge-text)", weight: 500, mono: true, tabular: true });

        const tx = box.x + textX, ty = badgeTop ? by + bh + 8 : Math.round(box.y + (h - (lbl.height + (det ? detGap + det.height : 0))) / 2);
        appendTextBlock(cg, lbl, { x: tx, topY: ty, maxWidth: innerW, fill: "var(--card-title)", weight: 600 });
        if (det) appendTextBlock(cg, det, { x: tx, topY: ty + lbl.height + detGap, maxWidth: innerW, fill: "var(--c-ink2)", weight: 400, ui: true });

        const drawDur = Math.max(0.24, enterDuration * 0.8);
        const revealAt = delayed ? Math.max(stop.at, firstAt + reflowDuration) : stop.at;
        if (stop.at > 0) {
          tl.set(pin, { opacity: 0 }, 0); tl.set(path, { strokeDashoffset: 1, opacity: 0 }, 0); tl.set(cg, { opacity: 0, y: 10 }, 0);
          tl.fromTo(pin, { opacity: 0 }, { opacity: 1, duration: 0.14, ease: easing }, revealAt);
          tl.fromTo(path, { strokeDashoffset: 1, opacity: 1 }, { strokeDashoffset: 0, opacity: 1, duration: drawDur, ease: easing }, revealAt);
          tl.fromTo(cg, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: enterDuration, ease: easing }, revealAt + drawDur * 0.35);
        } else tl.set(cg, { opacity: 1, y: 0 }, 0);

        const next = ordered[ordered.findIndex((x) => x.stop.index === stop.index) + 1];
        if (next && next.stop.at > stop.at) {
          if (canStack) {
            tl.to(cg, {
              "--card-fill": "var(--c-surface)",

              "--card-title": "var(--c-ink2)", "--card-filter": "none", duration: 0.3, ease: easing,
            }, next.stop.at);
            tl.to(bg, { "--badge-text": "var(--c-ink2)", duration: 0.3, ease: easing }, next.stop.at);
            tl.to(path, { opacity: 0.32, duration: 0.3, ease: easing }, next.stop.at); tl.to(pin, { opacity: 0.45, duration: 0.3, ease: easing }, next.stop.at);
          } else {
            tl.to(cg, { opacity: 0, duration: 0.25, ease: easing }, next.stop.at); tl.to(path, { opacity: 0, duration: 0.25, ease: easing }, next.stop.at); tl.to(pin, { opacity: 0, duration: 0.25, ease: easing }, next.stop.at);
          }
        }
      });
    });
  });
  const destroy = scene.destroy;
  scene.destroy = () => {
    destroy();
    root.querySelectorAll("svg").forEach((svg) => svg.replaceChildren());
    const viewport = root.querySelector("#fc-viewport");
    viewport?.removeAttribute("style");
    const image = root.querySelector("#fc-img");
    image?.removeAttribute("src"); image?.removeAttribute("style");
  };
  return scene;
}
