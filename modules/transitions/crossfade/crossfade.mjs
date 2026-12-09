// crossfade.mjs — 原地交叉溶解（位移为 0、缩放为 1，淡出后彻底隐藏旧层不留残影）。
// 支持全屏与 params.region 局部区域（例如仅在 main 区或同一图示容器内交叉淡化）。

import {
  applyRegionBox,
  buildLayerContent,
  num,
  resolveRegion,
} from "../shared/transition-region.mjs";

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("crossfade requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#cf-stage");
  const fromHost = root?.querySelector("#cf-from");
  const toHost = root?.querySelector("#cf-to");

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

  const dur = Math.max(0.05, num(payload.duration, num(params.duration, 0.5)));
  const at = Math.max(0, num(payload.at, num(params.at, dur / 2)));
  const begin = Math.max(0, at - dur / 2);
  const ease = String(payload.ease || params.ease || "none");

  if (duration > 0) tl.to({}, { duration: Math.max(duration, begin + dur + 0.05) }, 0);

  if (fromHost) {
    tl.set(fromHost, { opacity: 1, display: "block" }, 0);
    tl.fromTo(fromHost, { opacity: 1 }, { opacity: 0, duration: dur, ease }, begin);
    // 彻底关闭旧层，避免原片实测中的低透明度残影
    tl.set(fromHost, { opacity: 0, display: "none" }, begin + dur + 0.01);
  }
  if (toHost) {
    tl.set(toHost, { opacity: 0 }, 0);
    tl.fromTo(toHost, { opacity: 0 }, { opacity: 1, duration: dur, ease }, begin);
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
