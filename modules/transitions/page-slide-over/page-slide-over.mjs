// page-slide-over.mjs — 新页从右滑入覆盖旧页（旧页保持静止），同时支持全屏与局部 region。
//
// 遵循 modules/modules.md 唯一初始化契约：
//   export function init(root, { params, data, duration, gsap })
//   返回 { timeline, ready, seek(t), destroy() }
//
// 两种调用方式均兼容：
// 1. 直接挂在要滑入的页面根元素上（无 #pso-stage / 无 data.incoming）：位移 root 或 params.target；
// 2. 挂在 page-slide-over.html 模板上：可选传 params.region 把滑入严格限制在局部区域（如 main 区），
//    data.incoming（或 data.to）放入 #pso-incoming；不传 region 时覆盖整张画布。

import {
  applyRegionBox,
  buildLayerContent,
  num,
  resolveRegion,
  resolveTargetElement,
} from "../shared/transition-region.mjs";

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("page-slide-over requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#pso-stage");
  const incomingHost = root?.querySelector("#pso-incoming");
  const at = Math.max(0, num(payload.at, num(params.at, 0)));
  const dur = Math.max(0.01, num(payload.duration, num(params.duration, 0.33)));
  const ease = String(payload.ease || params.ease || "power2.inOut");
  const enabled = params.enabled !== false && params.enabled !== "false" && payload.enabled !== false;
  const direction = String(payload.direction || params.direction || "left");

  let slideTarget = resolveTargetElement(root, payload.target ?? params.target, null);
  let travel = region.width;

  if (stage && incomingHost) {
    applyRegionBox(stage, region, { clip: true });
    incomingHost.replaceChildren();
    const descriptor = payload.incoming ?? payload.to ?? null;
    if (descriptor) {
      incomingHost.appendChild(buildLayerContent(descriptor, { mediaReady, cleanups }));
    } else if (payload.surface || params.surface) {
      incomingHost.style.background = payload.surface || params.surface;
    }
    if (!slideTarget) slideTarget = incomingHost;
  } else {
    // 没有 #pso-stage 裁切容器时，滑入的是宿主既有节点（root 或 params.target），
    // 在不重新挂载宿主的前提下无法把运动限制在局部矩形内；若仍按整幅位移，
    // 页面会盖住 region 之外的导航栏 / 主讲人 / 字幕。显式报错而不是静默越界。
    if (region.isPartial) {
      throw new Error(
        "page-slide-over: params.region requires the template mount "
        + "(modules/transitions/page-slide-over/page-slide-over.html, which provides #pso-stage / #pso-incoming). "
        + "Direct-root / params.target mode slides an existing host node and cannot clip to a sub-rectangle. "
        + "Mount the template instead, or drop params.region to slide the full canvas.",
      );
    }
    if (!slideTarget) {
      slideTarget = root;
      travel = Math.max(1, num(params.width, root?.clientWidth || region.width));
    }
  }

  const fromProps = direction === "right"
    ? { x: -travel, y: 0 }
    : direction === "up"
      ? { x: 0, y: region.height }
      : direction === "down"
        ? { x: 0, y: -region.height }
        : { x: travel, y: 0 };

  if (duration > 0) tl.to({}, { duration: Math.max(duration, at + dur) }, 0);

  if (enabled && slideTarget) {
    tl.fromTo(
      slideTarget,
      fromProps,
      { x: 0, y: 0, duration: dur, ease, immediateRender: true },
      at,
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
      if (incomingHost) incomingHost.replaceChildren();
    },
  };
}

export default init;
