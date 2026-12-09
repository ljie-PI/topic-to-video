// title-morph.mjs — 章节分隔页 / 封面页大标题与编号/眉标以左上角为轴缩入页眉。
// 遵循原片实测机制：标题与编号各自按独立缩放比插值（transformOrigin: left top），
// 副标题与封面插画原地淡出，新正文在标题落位后入场。支持全屏与 params.region 局部区域。

import {
  applyRegionBox,
  buildLayerContent,
  num,
  resolveRegion,
} from "../shared/transition-region.mjs";

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("title-morph requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#tm-stage");
  const fromHost = root?.querySelector("#tm-from");
  const toHost = root?.querySelector("#tm-to");
  const kickerEl = root?.querySelector("#tm-kicker");
  const titleEl = root?.querySelector("#tm-title");
  const subtitleEl = root?.querySelector("#tm-subtitle");

  if (stage) applyRegionBox(stage, region, { clip: true });
  if (fromHost) {
    fromHost.replaceChildren();
    const outDesc = payload.outgoing ?? payload.from ?? null;
    if (outDesc && typeof outDesc === "object" && (outDesc.nodeType === 1 || outDesc.node?.nodeType === 1 || outDesc.el?.nodeType === 1 || outDesc.src || outDesc.html)) {
      fromHost.appendChild(buildLayerContent(outDesc, { mediaReady, cleanups }));
    } else if (typeof outDesc === "string") {
      fromHost.appendChild(buildLayerContent(outDesc, { mediaReady, cleanups }));
    }
  }
  if (toHost) {
    toHost.replaceChildren();
    const inDesc = payload.incoming ?? payload.to ?? null;
    if (inDesc) toHost.appendChild(buildLayerContent(inDesc, { mediaReady, cleanups }));
  }

  const sx = region.width / 1920;
  const sy = region.height / 1080;
  const at = Math.max(0, num(payload.at, num(params.at, 0.4)));
  const dur = Math.max(0.05, num(payload.duration, num(params.duration, 0.63)));
  const ease = String(payload.ease || params.ease || "power2.inOut");
  const bodyDelay = Math.max(0, num(payload.bodyDelay, num(params.bodyDelay, 0.12)));

  // 主标题起点与终点（默认按 v4 分隔页 → 章节首页比例随 region 等比缩放，并限制字号避免长标题超出右边距）
  const titleText = String(payload.title ?? payload.from?.title ?? params.title ?? "");
  const defaultFromX = Math.round(576 * sx);
  const availFromW = Math.max(240, region.width - defaultFromX - Math.round(72 * sx));
  const estCharUnits = Math.max(1, [...titleText].reduce((acc, ch) => acc + (/[\u0000-\u00ff]/.test(ch) ? 0.58 : 1.02), 0));
  const rawFromSize = Math.max(36, Math.round(142 * Math.min(sx, sy)));
  const fittedFromSize = payload.fromRect?.fontSize != null
    ? num(payload.fromRect.fontSize, rawFromSize)
    : Math.max(36, Math.min(rawFromSize, Math.floor(availFromW / estCharUnits)));
  const fromRect = {
    x: num(payload.fromRect?.x, defaultFromX),
    y: num(payload.fromRect?.y, Math.round(490 * sy)),
    fontSize: fittedFromSize,
  };
  const toRect = {
    x: num(payload.toRect?.x, Math.round(112 * sx)),
    y: num(payload.toRect?.y, Math.round(116 * sy)),
    fontSize: num(payload.toRect?.fontSize, Math.max(24, Math.min(Math.round(63 * Math.min(sx, sy)), fittedFromSize))),
  };
  const titleScale = toRect.fontSize / Math.max(1, fromRect.fontSize);

  if (titleEl) {
    titleEl.textContent = String(titleText);
    titleEl.style.fontSize = `${fromRect.fontSize}px`;
    if (payload.color || params.color) titleEl.style.color = payload.color || params.color;
    if (payload.weight || params.weight) titleEl.style.fontWeight = String(payload.weight || params.weight);
    if (payload.fontFamily || params.fontFamily) titleEl.style.fontFamily = payload.fontFamily || params.fontFamily;
    titleEl.style.left = "0px";
    titleEl.style.top = "0px";
    titleEl.style.display = titleText ? "block" : "none";
  }

  // 独立编号 / 眉标（独立缩放比）
  const kickerText = payload.kicker ?? payload.index ?? params.kicker ?? "";
  const kickerFrom = {
    x: num(payload.kickerFrom?.x, Math.round(574 * sx)),
    y: num(payload.kickerFrom?.y, Math.round(389 * sy)),
    fontSize: num(payload.kickerFrom?.fontSize, Math.max(24, Math.round(58 * sy))),
  };
  const kickerTo = {
    x: num(payload.kickerTo?.x, Math.round(111 * sx)),
    y: num(payload.kickerTo?.y, Math.round(71 * sy)),
    fontSize: num(payload.kickerTo?.fontSize, Math.max(16, Math.round(25 * sy))),
  };
  const kickerScale = kickerTo.fontSize / Math.max(1, kickerFrom.fontSize);

  if (kickerEl) {
    kickerEl.textContent = String(kickerText);
    kickerEl.style.fontSize = `${kickerFrom.fontSize}px`;
    if (payload.kickerColor || params.kickerColor) kickerEl.style.color = payload.kickerColor || params.kickerColor;
    kickerEl.style.left = "0px";
    kickerEl.style.top = "0px";
    kickerEl.style.display = kickerText ? "block" : "none";
  }

  // 可选副标题（不参与变形，在变形前半段淡出）
  const subtitleText = payload.subtitle ?? params.subtitle ?? "";
  if (subtitleEl) {
    subtitleEl.textContent = String(subtitleText);
    subtitleEl.style.left = `${num(payload.subtitleRect?.x, fromRect.x)}px`;
    subtitleEl.style.top = `${num(payload.subtitleRect?.y, fromRect.y + Math.round(fromRect.fontSize * 1.15))}px`;
    subtitleEl.style.fontSize = `${num(payload.subtitleRect?.fontSize, Math.max(20, Math.round(36 * sy)))}px`;
    subtitleEl.style.display = subtitleText ? "block" : "none";
  }

  if (duration > 0) tl.to({}, { duration: Math.max(duration, at + dur + bodyDelay + 0.35) }, 0);

  if (fromHost) {
    tl.set(fromHost, { opacity: 1, display: "block" }, 0);
    tl.to(fromHost, { opacity: 0, duration: dur * 0.65, ease: "power1.inOut" }, at);
    tl.set(fromHost, { display: "none" }, at + dur * 0.68);
  }
  if (subtitleEl && subtitleText) {
    tl.set(subtitleEl, { opacity: 1 }, 0);
    tl.to(subtitleEl, { opacity: 0, duration: dur * 0.45, ease: "power1.out" }, at);
  }
  if (titleEl && titleText) {
    tl.fromTo(
      titleEl,
      { x: fromRect.x, y: fromRect.y, scale: 1 },
      { x: toRect.x, y: toRect.y, scale: titleScale, duration: dur, ease, immediateRender: true },
      at,
    );
  }
  if (kickerEl && kickerText) {
    tl.fromTo(
      kickerEl,
      { x: kickerFrom.x, y: kickerFrom.y, scale: 1 },
      { x: kickerTo.x, y: kickerTo.y, scale: kickerScale, duration: dur, ease, immediateRender: true },
      at,
    );
  }
  if (toHost) {
    tl.set(toHost, { opacity: 0 }, 0);
    tl.fromTo(
      toHost,
      { opacity: 0, y: 24 },
      { opacity: 1, y: 0, duration: 0.32, ease: "power3.out" },
      at + dur + bodyDelay,
    );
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
