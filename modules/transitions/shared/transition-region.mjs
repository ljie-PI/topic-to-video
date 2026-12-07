// transition-region.mjs — 共享的局部区域/全屏解析与宿主内容解析工具。
// 所有 modules/transitions/<name>/ 均通过本工具统一支持全屏与 region/rect 局部区域，
// 且遵循 modules/modules.md 唯一初始化契约：不访问 HyperFrames 全局变量、无随机/墙钟。

export const num = (v, d) => (v !== "" && v != null && Number.isFinite(Number(v)) ? Number(v) : d);

export const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));

/**
 * 解析转场覆盖区域：
 * - params.region: { x, y, width, height } 或 [x, y, width, height] 或含 top/bottom/left/right
 * - 若未提供 region，回退到 top/bottom/left/right 或整张画布 (0, 0, canvasW, canvasH)
 */
export function resolveRegion(root, params = {}, defaults = {}) {
  const canvasW = Math.max(1, Math.round(num(params.width, root?.clientWidth || num(root?.dataset?.width, defaults.width || 1920))));
  const canvasH = Math.max(1, Math.round(num(params.height, root?.clientHeight || num(root?.dataset?.height, defaults.height || 1080))));

  const raw = params.region ?? params.rect ?? null;
  if (Array.isArray(raw) && raw.length >= 4) {
    const x = Math.round(num(raw[0], 0));
    const y = Math.round(num(raw[1], 0));
    const width = Math.max(1, Math.round(num(raw[2], canvasW - x)));
    const height = Math.max(1, Math.round(num(raw[3], canvasH - y)));
    return { canvasW, canvasH, x, y, width, height, left: x, top: y, right: x + width, bottom: y + height, isPartial: x > 0 || y > 0 || width < canvasW || height < canvasH };
  }
  if (raw && typeof raw === "object") {
    const x = Math.round(num(raw.x ?? raw.left, 0));
    const y = Math.round(num(raw.y ?? raw.top, 0));
    const width = Math.max(1, Math.round(num(raw.width, raw.right != null ? num(raw.right, canvasW) - x : canvasW - x)));
    const height = Math.max(1, Math.round(num(raw.height, raw.bottom != null ? num(raw.bottom, canvasH) - y : canvasH - y)));
    return { canvasW, canvasH, x, y, width, height, left: x, top: y, right: x + width, bottom: y + height, isPartial: x > 0 || y > 0 || width < canvasW || height < canvasH };
  }

  const left = Math.round(num(params.left, defaults.left ?? 0));
  const top = Math.round(num(params.top, defaults.top ?? 0));
  const right = Math.round(num(params.right, defaults.right ?? canvasW));
  const bottom = Math.round(num(params.bottom, defaults.bottom ?? canvasH));
  const width = Math.max(1, right - left);
  const height = Math.max(1, bottom - top);
  return { canvasW, canvasH, x: left, y: top, width, height, left, top, right: left + width, bottom: top + height, isPartial: left > 0 || top > 0 || width < canvasW || height < canvasH };
}

/**
 * 将容器定位于解析出的区域（全屏或局部区域），确保严格裁剪不越界。
 */
export function applyRegionBox(el, region, { clip = true } = {}) {
  if (!el) return;
  el.style.position = "absolute";
  el.style.left = `${region.x}px`;
  el.style.top = `${region.y}px`;
  el.style.width = `${region.width}px`;
  el.style.height = `${region.height}px`;
  if (clip) el.style.overflow = "hidden";
}

/**
 * 标准化矩形：支持 { x, y, width, height } 或 [x, y, width, height]，坐标相对给定 region。
 */
export function normalizeRect(raw, fallback) {
  if (Array.isArray(raw) && raw.length >= 4) {
    return {
      x: num(raw[0], fallback.x),
      y: num(raw[1], fallback.y),
      width: Math.max(1, num(raw[2], fallback.width)),
      height: Math.max(1, num(raw[3], fallback.height)),
    };
  }
  if (raw && typeof raw === "object") {
    return {
      x: num(raw.x, fallback.x),
      y: num(raw.y, fallback.y),
      width: Math.max(1, num(raw.width, fallback.width)),
      height: Math.max(1, num(raw.height, fallback.height)),
    };
  }
  return { ...fallback };
}

/**
 * 把描述对象（DOM Element / { src, kind, fit, html, label, title, background, color } / URL 字符串）
 * 挂载为可复用内容节点；若传入真实 DOM 节点，记录还原回调并在 destroy() 时归还原父节点。
 */
export function buildLayerContent(descriptor, { mediaReady = [], cleanups = [], fallbackLabel = "" } = {}) {
  const rawNode = descriptor && typeof descriptor === "object"
    ? (descriptor.nodeType === 1 ? descriptor : (descriptor.node?.nodeType === 1 ? descriptor.node : (descriptor.el?.nodeType === 1 ? descriptor.el : null)))
    : null;
  if (rawNode) {
    const parent = rawNode.parentNode;
    // 在原位留下占位锚点，destroy() 时用原节点替换锚点即可精确归位。
    // 相比记录 nextSibling，锚点方案与 cleanups 的执行顺序无关：同一父节点的多个
    // 兄弟被借出时，无论按获取顺序还是逆序归还，都还原原始文档顺序
    // （只记 nextSibling 时，按获取顺序归还会把后借出的兄弟挤到末尾）。
    const anchor = parent ? document.createComment("tr-borrowed") : null;
    if (anchor) parent.insertBefore(anchor, rawNode);
    cleanups.push(() => {
      if (!parent) return;
      if (anchor && anchor.parentNode === parent) {
        parent.replaceChild(rawNode, anchor);
        return;
      }
      // 锚点已被外部移除（父节点被清空等）：退化为追加回原父节点。
      parent.appendChild(rawNode);
    });
    return rawNode;
  }

  const value = typeof descriptor === "string" ? { src: descriptor } : (descriptor || {});
  const node = document.createElement("div");
  node.className = "tr-layer-content";
  Object.assign(node.style, {
    position: "absolute",
    inset: "0",
    overflow: "hidden",
    background: value.background || "transparent",
    color: value.color || "inherit",
    display: "grid",
    placeItems: "center",
  });

  if (value.src) {
    const isVideo = value.kind === "video" || (value.kind !== "image" && /\.(mp4|webm|mov|m4v)(\?|#|$)/i.test(value.src));
    const media = document.createElement(isVideo ? "video" : "img");
    Object.assign(media.style, {
      width: "100%",
      height: "100%",
      objectFit: value.fit || "contain",
      display: "block",
      background: value.mediaBackground || "transparent",
    });
    media.src = value.src;
    if (isVideo) {
      media.muted = true;
      media.playsInline = true;
      media.preload = "auto";
      media.setAttribute("data-hyperframes-media", "video");
      mediaReady.push(new Promise((resolve) => {
        if (media.readyState >= 1) return resolve();
        media.addEventListener("loadedmetadata", resolve, { once: true });
        media.addEventListener("error", resolve, { once: true });
      }));
    } else {
      media.alt = value.alt || value.label || value.title || "";
      media.decoding = "async";
      mediaReady.push(media.decode ? media.decode().catch(() => undefined) : Promise.resolve());
    }
    node.appendChild(media);
  } else if (value.html) {
    node.innerHTML = value.html;
  } else if (value.label || value.title || fallbackLabel) {
    const label = document.createElement("div");
    label.className = "tr-layer-placeholder";
    label.textContent = String(value.label || value.title || fallbackLabel);
    node.appendChild(label);
  }
  return node;
}

/**
 * 解析目标 DOM 元素（支持 Element、局部 selector 或回退到 fallbackEl）。
 */
export function resolveTargetElement(root, target, fallbackEl = null) {
  if (target && typeof target === "object" && target.nodeType === 1) return target;
  if (typeof target === "string" && target.trim()) {
    const inside = root?.querySelector(target);
    if (inside) return inside;
    if (typeof document !== "undefined") return document.querySelector(target);
  }
  return fallbackEl;
}

/**
 * 把 data 标准化为有序事件数组（兼容单事件对象与多切点数组）。
 */
export function normalizeEvents(data, params = {}, defaultAt = 0) {
  const list = Array.isArray(data)
    ? data
    : (data && typeof data === "object" && Array.isArray(data.cuts))
      ? data.cuts
      : (data && typeof data === "object" && Object.keys(data).length > 0)
        ? [data]
        : [{}];
  return list
    .map((item) => ({
      ...item,
      at: Math.max(0, num(item?.at, num(params.at, defaultAt))),
    }))
    .sort((a, b) => a.at - b.at);
}
