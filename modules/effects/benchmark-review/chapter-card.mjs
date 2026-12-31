// chapter-card.mjs — 章节卡与媒体框交接（同一外框先缩回小卡切换章节，再等比扩展至新演示区）。
// 零硬编码色值（读取 --c-card/--c-border/--c-focus/--c-ink/--c-ink2），支持全屏与 params.region 局部区域。

import {
  applyRegionBox,
  buildLayerContent,
  normalizeRect,
  num,
  resolveRegion,
} from "../../transitions/shared/transition-region.mjs";

function renderMarker(host, chapter, project) {
  host.replaceChildren();
  const info = typeof chapter === "string" ? { index: chapter, title: "" } : (chapter || {});
  if (!info.index && !info.title && !project) {
    host.style.display = "none";
    return false;
  }
  host.style.display = "flex";
  const left = document.createElement("div");
  left.className = "cc-marker-left";
  if (info.index) {
    const idx = document.createElement("span");
    idx.className = "cc-marker-index";
    idx.textContent = String(info.index);
    left.appendChild(idx);
  }
  if (info.title) {
    const title = document.createElement("span");
    title.className = "cc-marker-title";
    title.textContent = String(info.title);
    left.appendChild(title);
  }
  host.appendChild(left);
  if (project) {
    const proj = document.createElement("div");
    proj.className = "cc-marker-project";
    proj.textContent = String(project);
    host.appendChild(proj);
  }
  return true;
}

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("chapter-card requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#cc-stage");
  const prevMarker = root?.querySelector("#cc-prev-marker");
  const nextMarker = root?.querySelector("#cc-next-marker");
  const centerLabel = root?.querySelector("#cc-center-label");
  const frame = root?.querySelector("#cc-frame");
  const oldMedia = root?.querySelector("#cc-old-media");
  const newMedia = root?.querySelector("#cc-new-media");

  if (stage) {
    applyRegionBox(stage, region, { clip: true });
    if (payload.surface || params.surface) stage.style.background = payload.surface || params.surface;
  }

  const sx = region.width / 1920;
  const sy = region.height / 1080;
  const defaultFull = {
    x: Math.round(150 * sx),
    y: Math.round(180 * sy),
    width: Math.round(1620 * sx),
    height: Math.round(790 * sy),
  };
  const defaultCard = {
    x: Math.round(650 * sx),
    y: Math.round(330 * sy),
    width: Math.round(620 * sx),
    height: Math.round(390 * sy),
  };
  const fromRect = normalizeRect(payload.from?.mediaRect ?? params.fromRect, defaultFull);
  const toRect = normalizeRect(payload.to?.mediaRect ?? params.toRect, fromRect);
  const cardRect = normalizeRect(payload.cardRect ?? params.cardRect, defaultCard);

  const project = payload.project ?? params.project ?? "";
  const fromChapter = payload.from?.chapter ?? null;
  const toChapter = payload.to?.chapter ?? payload.chapter ?? { index: "02", title: "" };
  const hasPrev = prevMarker ? renderMarker(prevMarker, fromChapter, project) : false;
  const hasNext = nextMarker ? renderMarker(nextMarker, toChapter, project) : false;

  if (centerLabel) {
    const info = typeof toChapter === "string" ? { index: toChapter, title: "" } : (toChapter || {});
    const text = [info.index, info.title].filter(Boolean).join("  ");
    centerLabel.textContent = text;
    centerLabel.style.top = `${Math.max(24, cardRect.y - Math.round(58 * sy))}px`;
    centerLabel.style.fontSize = `${Math.max(22, Math.round(34 * Math.min(sx, sy)))}px`;
    centerLabel.style.display = text ? "block" : "none";
  }

  if (oldMedia) {
    oldMedia.replaceChildren();
    const outDesc = payload.from?.media ?? payload.outgoing ?? null;
    if (outDesc) oldMedia.appendChild(buildLayerContent(outDesc, { mediaReady, cleanups }));
  }
  if (newMedia) {
    newMedia.replaceChildren();
    const inDesc = payload.to?.media ?? payload.incoming ?? null;
    if (inDesc) newMedia.appendChild(buildLayerContent(inDesc, { mediaReady, cleanups }));
  }

  const shrinkDur = Math.max(0.1, num(payload.shrinkDuration, num(params.shrinkDuration, 0.8)));
  const expandDur = Math.max(0.1, num(payload.expandDuration, num(params.expandDuration, 0.75)));
  const at = Math.max(shrinkDur, num(payload.at, num(params.at, shrinkDur)));

  if (duration > 0) tl.to({}, { duration: Math.max(duration, at + 0.25 + expandDur + 0.05) }, 0);

  if (frame) {
    tl.set(frame, { left: fromRect.x, top: fromRect.y, width: fromRect.width, height: fromRect.height }, 0);
    // at - shrinkDur … at：旧媒体框缩回中央小卡
    tl.to(frame, { left: cardRect.x, top: cardRect.y, width: cardRect.width, height: cardRect.height, duration: shrinkDur, ease: "power2.inOut" }, at - shrinkDur);
    // at + 0.25 … at + 0.25 + expandDur：同一框等比扩展到新演示区
    tl.to(frame, { left: toRect.x, top: toRect.y, width: toRect.width, height: toRect.height, duration: expandDur, ease: "power2.inOut" }, at + 0.25);
  }
  if (prevMarker && hasPrev) {
    tl.set(prevMarker, { opacity: 1 }, 0);
    tl.to(prevMarker, { opacity: 0, duration: 0.3, ease: "power1.inOut" }, at - 0.2);
  }
  if (nextMarker && hasNext) {
    tl.set(nextMarker, { opacity: 0, y: 12 }, 0);
    tl.to(nextMarker, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, at - 0.2);
  }
  if (centerLabel && centerLabel.textContent) {
    tl.set(centerLabel, { opacity: 0, y: 12 }, 0);
    tl.to(centerLabel, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, at - 0.2);
    tl.to(centerLabel, { opacity: 0, duration: 0.25, ease: "power1.in" }, at + 0.55);
  }
  if (oldMedia) {
    tl.set(oldMedia, { opacity: 1 }, 0);
    tl.to(oldMedia, { opacity: 0, duration: 0.25, ease: "power1.inOut" }, at + 0.15);
  }
  if (newMedia) {
    tl.set(newMedia, { opacity: 0 }, 0);
    tl.to(newMedia, { opacity: 1, duration: 0.3, ease: "power1.out" }, at + 0.2);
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
      if (oldMedia) oldMedia.replaceChildren();
      if (newMedia) newMedia.replaceChildren();
    },
  };
}

export default init;
