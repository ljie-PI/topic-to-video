// grid-layer-reveal.mjs — 概览层与工程网格细节层（浅/深主题通用）之间的三段式交接。
// 解耦设计色：不写死任何来源片配色，默认读取当前主题变量（--c-canvas/--c-border/--c-focus/--c-ink）
// 或调用方显式传入的 surface / gridColor / carryColor / titleColor。
// 支持全屏与 params.region 局部区域。

import {
  applyRegionBox,
  buildLayerContent,
  num,
  resolveRegion,
} from "../shared/transition-region.mjs";

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("grid-layer-reveal requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#bc-stage");
  const fromHost = root?.querySelector("#bc-from");
  const surfaceEl = root?.querySelector("#bc-surface");
  const toHost = root?.querySelector("#bc-to");
  const carryEl = root?.querySelector("#bc-carry");
  const nextTitleEl = root?.querySelector("#bc-next-title");

  if (stage) applyRegionBox(stage, region, { clip: true });
  if (fromHost) {
    fromHost.replaceChildren();
    const outDesc = payload.outgoing ?? payload.from ?? null;
    if (outDesc) fromHost.appendChild(buildLayerContent(outDesc, { mediaReady, cleanups }));
  }
  if (toHost) {
    toHost.replaceChildren();
    const inDesc = payload.incoming ?? payload.to ?? null;
    if (inDesc) toHost.appendChild(buildLayerContent(inDesc, { mediaReady, cleanups }));
  }

  const surface = payload.surface || payload.background || params.surface || "var(--transition-surface, var(--c-canvas))";
  const gridColor = payload.gridColor || params.gridColor || "var(--transition-grid-color, color-mix(in srgb, var(--c-border) 42%, transparent))";
  const gridSize = Math.max(8, Math.round(num(payload.gridSize, num(params.gridSize, 40))));
  const showGrid = payload.grid !== false && params.grid !== false;

  if (surfaceEl) {
    surfaceEl.style.backgroundColor = surface;
    surfaceEl.style.backgroundImage = showGrid
      ? `linear-gradient(${gridColor} 1px, transparent 1px), linear-gradient(90deg, ${gridColor} 1px, transparent 1px)`
      : "none";
    surfaceEl.style.backgroundSize = `${gridSize}px ${gridSize}px`;
  }

  const carryText = Array.isArray(payload.carry) ? payload.carry.join(" · ") : (payload.carry || params.carry || "");
  if (carryEl) {
    carryEl.textContent = String(carryText);
    carryEl.style.display = carryText ? "block" : "none";
    carryEl.style.color = payload.carryColor || params.carryColor || "var(--transition-carry-color, var(--c-focus))";
  }

  const nextTitle = payload.nextTitle || params.nextTitle || "";
  if (nextTitleEl) {
    const sx = region.width / 1920;
    const sy = region.height / 1080;
    nextTitleEl.textContent = String(nextTitle);
    nextTitleEl.style.display = nextTitle ? "block" : "none";
    nextTitleEl.style.left = `${Math.round(num(payload.titleX, 72 * sx))}px`;
    nextTitleEl.style.top = `${Math.round(num(payload.titleY, 56 * sy))}px`;
    nextTitleEl.style.fontSize = `${Math.max(26, Math.round(48 * Math.min(sx, sy)))}px`;
    nextTitleEl.style.color = payload.titleColor || params.titleColor || "var(--transition-title-color, var(--c-ink))";
  }

  const at = Math.max(0.4, num(payload.at, num(params.at, 0.6)));
  if (duration > 0) tl.to({}, { duration: Math.max(duration, at + 0.9) }, 0);

  if (fromHost) {
    tl.set(fromHost, { opacity: 1, display: "block" }, 0);
    // at - 0.4 … at：旧画面退为低对比
    tl.to(fromHost, { opacity: 0.14, duration: 0.4, ease: "power1.inOut" }, at - 0.4);
    tl.set(fromHost, { opacity: 0, display: "none" }, at + 0.52);
  }
  if (surfaceEl) {
    // at - 0.1 … at + 0.5：目标表面与细网格揭开
    tl.set(surfaceEl, { opacity: 0 }, 0);
    tl.to(surfaceEl, { opacity: 1, duration: 0.6, ease: "power1.inOut" }, at - 0.1);
  }
  if (toHost) {
    tl.set(toHost, { opacity: 0 }, 0);
    tl.to(toHost, { opacity: 1, duration: 0.35, ease: "power2.out" }, at + 0.2);
  }
  if (carryEl && carryText) {
    // 若存在新层正文（toHost 有子节点），carry 作为转场桥梁在揭开期亮出，随后在新层落位时柔和淡出，避免压住新层正文；
    // 若纯转场层（无 toHost 子节点），carry 保留展示。
    const hasIncoming = Boolean(toHost && toHost.childElementCount > 0);
    tl.set(carryEl, { opacity: 0, y: 16 }, 0);
    tl.to(carryEl, { opacity: 1, y: 0, duration: 0.32, ease: "power2.out" }, at - 0.05);
    if (hasIncoming) {
      tl.to(carryEl, { opacity: 0, duration: 0.25, ease: "power1.in" }, at + 0.38);
    }
  }
  if (nextTitleEl && nextTitle) {
    tl.set(nextTitleEl, { opacity: 0, y: 20 }, 0);
    tl.to(nextTitleEl, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, at + 0.25);
  }

  return {
    timeline: tl,
    ready: Promise.all(mediaReady).then(() => undefined),
    seek(t) {
      tl.seek(Math.max(0, num(t, 0)), false);
    },
    destroy() {
      tl.kill();
      cleanups.forEach((fn) => fn());
      if (fromHost) fromHost.replaceChildren();
      if (toHost) toHost.replaceChildren();
    },
  };
}

export default init;
