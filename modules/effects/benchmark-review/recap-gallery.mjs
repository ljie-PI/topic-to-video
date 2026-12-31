// recap-gallery.mjs — 榜单/正文退场收束，依次错峰铺出本集代表帧并浮出收束总结标题。
// 零硬编码色值（读取 --c-* 主题变量），支持全屏与 params.region 局部区域。

import {
  applyRegionBox,
  buildLayerContent,
  num,
  resolveRegion,
} from "../../transitions/shared/transition-region.mjs";

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("recap-gallery requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#rg-stage");
  const fromHost = root?.querySelector("#rg-from");
  const grid = root?.querySelector("#rg-grid");
  const summaryEl = root?.querySelector("#rg-summary");

  if (stage) {
    applyRegionBox(stage, region, { clip: true });
    if (payload.surface || params.surface) stage.style.background = payload.surface || params.surface;
  }

  if (fromHost) {
    fromHost.replaceChildren();
    const outDesc = payload.outgoing ?? payload.from ?? null;
    if (outDesc) fromHost.appendChild(buildLayerContent(outDesc, { mediaReady, cleanups }));
  }

  const items = Array.isArray(payload.items) ? payload.items : [];
  const columns = Math.max(
    1,
    Math.round(num(payload.columns, num(params.columns, items.length <= 2 ? Math.max(1, items.length) : items.length <= 4 ? 2 : 3))),
  );
  const rowsCount = Math.max(1, Math.ceil(Math.max(1, items.length) / columns));
  const sx = region.width / 1920;
  const sy = region.height / 1080;
  const padX = Math.round(72 * sx);
  const padTop = Math.round((payload.summary ? 132 : 72) * sy);
  const padBottom = Math.round(64 * sy);

  const cards = [];
  if (grid) {
    grid.replaceChildren();
    grid.style.padding = `${padTop}px ${padX}px ${padBottom}px ${padX}px`;
    grid.style.gap = `${Math.max(12, Math.round(24 * Math.min(sx, sy)))}px`;
    grid.style.gridTemplateColumns = `repeat(${columns}, minmax(0, 1fr))`;
    grid.style.gridTemplateRows = `repeat(${rowsCount}, minmax(0, 1fr))`;

    for (const item of items) {
      const card = document.createElement("div");
      card.className = "rg-card";
      const thumb = document.createElement("div");
      thumb.className = "rg-thumb";
      const mediaDesc = item && typeof item === "object"
        ? (item.media ?? (item.node?.nodeType === 1 || item.el?.nodeType === 1 ? item : item.src ? { src: item.src, alt: item.label || "" } : item.html ? { html: item.html } : null))
        : null;
      if (mediaDesc) thumb.appendChild(buildLayerContent(mediaDesc, { mediaReady, cleanups }));
      card.appendChild(thumb);
      const label = item && typeof item === "object" ? (item.label ?? item.title ?? "") : "";
      if (label) {
        const cap = document.createElement("div");
        cap.className = "rg-caption";
        cap.textContent = String(label);
        card.appendChild(cap);
      }
      grid.appendChild(card);
      cards.push(card);
    }
  }

  const summary = payload.summary ?? params.summary ?? "";
  if (summaryEl) {
    summaryEl.textContent = String(summary);
    summaryEl.style.display = summary ? "block" : "none";
    summaryEl.style.left = `${padX}px`;
    summaryEl.style.right = `${padX}px`;
    summaryEl.style.top = `${Math.round(42 * sy)}px`;
    summaryEl.style.fontSize = `${Math.max(24, Math.round(42 * Math.min(sx, sy)))}px`;
  }

  const at = Math.max(0.25, num(payload.at, num(params.at, 0.35)));
  const stagger = Math.max(0.05, num(payload.stagger, num(params.stagger, 0.14)));
  const itemDur = Math.max(0.15, num(payload.itemDuration, num(params.itemDuration, 0.42)));
  const totalTail = at + 0.15 + Math.max(0, cards.length - 1) * stagger + itemDur + 0.35;

  if (duration > 0) tl.to({}, { duration: Math.max(duration, totalTail) }, 0);

  if (fromHost) {
    tl.set(fromHost, { opacity: 1, display: "block" }, 0);
    tl.to(fromHost, { opacity: 0, duration: 0.25, ease: "power1.inOut" }, at - 0.25);
    tl.set(fromHost, { opacity: 0, display: "none" }, at + 0.02);
  }
  cards.forEach((card, i) => {
    tl.set(card, { opacity: 0, scale: 0.94, y: 16 }, 0);
    tl.to(
      card,
      { opacity: 1, scale: 1, y: 0, duration: itemDur, ease: "power2.out" },
      at + 0.05 + i * stagger,
    );
  });
  if (summaryEl && summary) {
    tl.set(summaryEl, { opacity: 0, y: 12 }, 0);
    tl.to(summaryEl, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, at + 0.1);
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
      if (grid) grid.replaceChildren();
    },
  };
}

export default init;
