// Camera wrappers must cover the same stage, with no pre-existing transforms.
// Measure once after fonts.ready, before installing animation transforms.
export function measureTargetOffset(targetEl, stageEl, { width, height, headroom = 0.88 }) {
  const rect = targetEl.getBoundingClientRect();
  const stage = stageEl.getBoundingClientRect();
  const W = width ?? stage.width, H = height ?? stage.height;
  if (!(W > 0 && H > 0 && stage.width > 0 && stage.height > 0 && rect.width > 0 && rect.height > 0)) {
    throw new RangeError('Stage and target must have positive dimensions');
  }
  if (!(headroom > 0 && headroom <= 1)) throw new RangeError('headroom must be in (0, 1]');
  // Convert viewport CSS pixels into stage-local units (also handles preview scaling).
  const sx = W / stage.width, sy = H / stage.height;
  const w = rect.width * sx, h = rect.height * sy;
  return {
    offsetX: (rect.left + rect.width / 2 - stage.left - stage.width / 2) * sx,
    offsetY: (rect.top + rect.height / 2 - stage.top - stage.height / 2) * sy,
    width: w, height: h, maxScale: Math.min(headroom * W / w, headroom * H / h),
  };
}

export function buildTargetZoom(tl, {
  outerEl, innerEl, offsetX, offsetY, scale, at = 0, duration,
  ease = 'power3.inOut', resetAt = null, resetDuration = 0.6,
}) {
  // Outer acts about stage centre C: C + S * (offset + T).
  // Centre alignment requires offset + T = 0, so T = -offset, independent of S.
  outerEl.style.transformOrigin = '50% 50%';
  tl.fromTo(outerEl, { scale: 1 }, { scale, duration, ease, immediateRender: false }, at);
  tl.fromTo(innerEl, { x: 0, y: 0 }, {
    x: -offsetX, y: -offsetY, duration, ease, immediateRender: false,
  }, at);
  if (resetAt !== null) {
    tl.fromTo(outerEl, { scale }, { scale: 1, duration: resetDuration, ease, immediateRender: false }, resetAt);
    tl.fromTo(innerEl, { x: -offsetX, y: -offsetY }, {
      x: 0, y: 0, duration: resetDuration, ease, immediateRender: false,
    }, resetAt);
  }
  return tl;
}

// Animate only the supplied content wrapper; overlays such as sibling .vignette
// are never selected. Its dedicated viewport parent owns clipping.
// phases: [{ at?, duration, scale?, x?, y?, ease? }], omitted at chains the phases.
export function buildMultiPhaseCamera(tl, cameraEl, phases) {
  if (cameraEl.parentElement) cameraEl.parentElement.style.overflow = 'hidden';
  cameraEl.style.transformOrigin = '50% 50%';
  let previous = { scale: 1, x: 0, y: 0 }, end = 0;
  for (const phase of phases) {
    const at = phase.at ?? end;
    const next = { scale: phase.scale ?? previous.scale, x: phase.x ?? previous.x, y: phase.y ?? previous.y };
    tl.fromTo(cameraEl, { ...previous }, {
      ...next, duration: phase.duration, ease: phase.ease ?? 'power3.inOut', immediateRender: false,
    }, at);
    previous = next;
    end = at + phase.duration;
  }
  return tl;
}

// Stops are measured cursor offsets from the desired viewport anchor, not DOM
// measurements during playback. No motion until the first stop's explicit at.
export function buildCursorFollowCamera(tl, innerEl, stops) {
  let previous = { x: 0, y: 0 };
  for (const { at, x, y, duration, ease = 'power3.inOut' } of stops) {
    const next = { x: -x, y: -y };
    tl.fromTo(innerEl, { ...previous }, { ...next, duration, ease, immediateRender: false }, at);
    previous = next;
  }
  return tl;
}

// Pose schema: {media: {x,y,scale,width?,height?,opacity?}, metric: same}.
// x/y are centre coordinates in a dedicated absolute-positioned local stage;
// width/height are unscaled dimensions. metricContainer is an optional absolute
// layer, not a grid/flex slot. A hidden metric is display:none, not opacity-only.
export function poseAt(t, cue, duration, solo, pair) {
  if (!pair || !Number.isFinite(cue) || !(duration > 0) || t <= cue) return solo;
  if (t >= cue + duration) return pair;
  const u = (t - cue) / duration, p = u * u * (3 - 2 * u);
  const mix = (a, b) => a + (b - a) * p;
  const media = { ...solo.media, ...pair.media };
  for (const key of ['x', 'y', 'scale', 'width', 'height', 'opacity']) {
    if (solo.media[key] !== undefined && pair.media[key] !== undefined) media[key] = mix(solo.media[key], pair.media[key]);
  }
  // Reveal at its final location, only as the main subject frees that region.
  const metric = pair.metric ? { ...pair.metric, opacity: (pair.metric.opacity ?? 1) * p } : null;
  return { media, metric };
}

export function applyReflowPose(els, pose) {
  const put = (el, value, hidden = false) => {
    if (!el) return;
    const v = value ?? {};
    const visible = !hidden && !!value && (v.opacity ?? 1) > 0;
    Object.assign(el.style, {
      position: 'absolute', left: `${v.x ?? 0}px`, top: `${v.y ?? 0}px`,
      width: v.width == null ? '' : `${v.width}px`, height: v.height == null ? '' : `${v.height}px`,
      transformOrigin: '50% 50%', transform: `translate(-50%, -50%) scale(${v.scale ?? 1})`,
      opacity: String(visible ? (v.opacity ?? 1) : 0),
      display: visible ? 'block' : 'none', visibility: visible ? 'visible' : 'hidden',
      pointerEvents: visible ? '' : 'none',
    });
  };
  put(els.media, pose.media);
  const visible = !!pose.metric && (pose.metric.opacity ?? 1) > 0;
  put(els.metric, pose.metric, !visible);
  if (els.metricContainer) {
    // Container is a stage-sized overlay; never inherits the child's centre transform.
    Object.assign(els.metricContainer.style, {
      position: 'absolute', inset: '0px', transform: 'none', opacity: '1',
      display: visible ? 'block' : 'none', visibility: visible ? 'visible' : 'hidden',
      pointerEvents: visible ? '' : 'none',
    });
  }
  return pose;
}
