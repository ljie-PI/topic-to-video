// content-dissolve.mjs — 背景与常驻进度层保持稳定，仅替换主内容区的短时长章节淡化。
// 遵循原片机制（0.3–0.55 s）：at - 0.2 旧层淡出，at 新层淡入，at + 0.36 旧层彻底隐藏；
// 可选 data.preserve 数组里的 DOM 节点始终固定在最上层不参与淡化并在 destroy() 归还原位。
// 支持全屏与 params.region 局部区域。

import {
  applyRegionBox,
  buildLayerContent,
  num,
  resolveRegion,
} from "../shared/transition-region.mjs";

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("content-dissolve requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#dsd-stage");
  const fromHost = root?.querySelector("#dsd-from");
  const toHost = root?.querySelector("#dsd-to");
  const preserveHost = root?.querySelector("#dsd-preserve");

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
  if (preserveHost) {
    preserveHost.replaceChildren();
    const preserveList = Array.isArray(payload.preserve) ? payload.preserve : [];
    for (const item of preserveList) {
      if (item && typeof item === "object" && (item.nodeType === 1 || item.node?.nodeType === 1 || item.el?.nodeType === 1 || item.src || item.html)) {
        preserveHost.appendChild(buildLayerContent(item, { mediaReady, cleanups }));
      }
    }
  }

  const outDur = Math.max(0.05, num(payload.outDuration, num(params.outDuration, 0.3)));
  const inDur = Math.max(0.05, num(payload.inDuration, num(params.inDuration, 0.35)));
  const overlap = Math.min(outDur, Math.max(0, num(payload.overlap, num(params.overlap, 0.2))));
  const at = Math.max(overlap, num(payload.at, num(params.at, 0.4)));

  if (duration > 0) tl.to({}, { duration: Math.max(duration, at + inDur + 0.05) }, 0);

  if (fromHost) {
    tl.set(fromHost, { opacity: 1, display: "block" }, 0);
    tl.fromTo(fromHost, { opacity: 1 }, { opacity: 0, duration: outDur, ease: "power1.inOut" }, at - overlap);
    tl.set(fromHost, { opacity: 0, display: "none" }, at + Math.max(outDur - overlap, inDur) + 0.01);
  }
  if (toHost) {
    tl.set(toHost, { opacity: 0 }, 0);
    tl.fromTo(toHost, { opacity: 0 }, { opacity: 1, duration: inDur, ease: "power1.out" }, at);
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
      if (preserveHost) preserveHost.replaceChildren();
    },
  };
}

export default init;
