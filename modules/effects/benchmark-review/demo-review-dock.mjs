// demo-review-dock.mjs — 正在演示的同一媒体框在 0.65 s 内等比缩停左侧作为证据，
// 右侧评分卡于 at + 0.15 淡入，先显示总分，再在 at + 0.75 滚动定位到当前模型。
// 零硬编码色值（读取 --c-* 主题变量），支持全屏与 params.region 局部区域。

import {
  applyRegionBox,
  buildLayerContent,
  normalizeRect,
  num,
  resolveRegion,
} from "../../transitions/shared/transition-region.mjs";

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("demo-review-dock requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#drd-stage");
  const chapterEl = root?.querySelector("#drd-chapter");
  const mediaEl = root?.querySelector("#drd-media");
  const reviewEl = root?.querySelector("#drd-review");

  if (stage) {
    applyRegionBox(stage, region, { clip: true });
    if (payload.surface || params.surface) stage.style.background = payload.surface || params.surface;
  }

  // 顶部保留章节标记
  if (chapterEl) {
    chapterEl.replaceChildren();
    const ch = payload.chapter ?? params.chapter ?? null;
    if (ch) {
      const info = typeof ch === "string" ? { index: ch, title: "" } : ch;
      chapterEl.style.display = "flex";
      const left = document.createElement("div");
      left.className = "drd-ch-left";
      if (info.index) {
        const idx = document.createElement("span");
        idx.className = "drd-ch-idx";
        idx.textContent = String(info.index);
        left.appendChild(idx);
      }
      if (info.title) {
        const t = document.createElement("span");
        t.className = "drd-ch-title";
        t.textContent = String(info.title);
        left.appendChild(t);
      }
      chapterEl.appendChild(left);
      if (info.project || payload.project) {
        const p = document.createElement("div");
        p.className = "drd-ch-proj";
        p.textContent = String(info.project || payload.project);
        chapterEl.appendChild(p);
      }
    } else {
      chapterEl.style.display = "none";
    }
  }

  const sx = region.width / 1920;
  const sy = region.height / 1080;
  const fromRect = normalizeRect(payload.demoFrom ?? params.demoFrom, {
    x: Math.round(120 * sx),
    y: Math.round(150 * sy),
    width: Math.round(1680 * sx),
    height: Math.round(820 * sy),
  });
  const toRect = normalizeRect(payload.demoTo ?? params.demoTo, {
    x: Math.round(72 * sx),
    y: Math.round(160 * sy),
    width: Math.round(1080 * sx),
    height: Math.round(760 * sy),
  });
  const reviewRect = normalizeRect(payload.reviewRect ?? params.reviewRect, {
    x: toRect.x + toRect.width + Math.round(36 * sx),
    y: toRect.y,
    width: Math.max(240, region.width - (toRect.x + toRect.width + Math.round(36 * sx)) - Math.round(72 * sx)),
    height: toRect.height,
  });
  const revScale = Math.min(1, reviewRect.width / 620);

  if (mediaEl) {
    mediaEl.replaceChildren();
    const desc = payload.media ?? payload.demo ?? payload.outgoing ?? null;
    if (desc) mediaEl.appendChild(buildLayerContent(desc, { mediaReady, cleanups }));
  }

  // 构建右侧评分面板（总分 + 说明 + 榜单行）
  let rowsTrack = null;
  let scrollDistance = 0;
  let scoreNumEl = null;
  const review = payload.review && typeof payload.review === "object" ? payload.review : {};
  const rows = Array.isArray(review.rows) ? review.rows : (Array.isArray(payload.rows) ? payload.rows : []);
  const targetScore = review.score ?? payload.score;
  const numericScore = Number(targetScore);

  if (reviewEl) {
    reviewEl.replaceChildren();
    Object.assign(reviewEl.style, {
      left: `${reviewRect.x}px`,
      top: `${reviewRect.y}px`,
      width: `${reviewRect.width}px`,
      height: `${reviewRect.height}px`,
      padding: `${Math.round(28 * revScale)}px ${Math.round(30 * revScale)}px`,
      gap: `${Math.round(18 * revScale)}px`,
    });

    if (review.custom && (review.custom.nodeType === 1 || review.custom.node?.nodeType === 1 || review.custom.el?.nodeType === 1 || review.custom.html || review.custom.src)) {
      reviewEl.appendChild(buildLayerContent(review.custom, { mediaReady, cleanups }));
    } else {
      const head = document.createElement("div");
      head.className = "drd-rev-head";
      const title = document.createElement("div");
      title.className = "drd-rev-title";
      title.style.fontSize = `${Math.max(18, Math.round(28 * revScale))}px`;
      title.textContent = String(review.title || "单项评分");
      head.appendChild(title);
      if (targetScore !== undefined && targetScore !== null && targetScore !== "") {
        scoreNumEl = document.createElement("div");
        scoreNumEl.className = "drd-rev-score";
        scoreNumEl.style.fontSize = `${Math.max(30, Math.round(58 * revScale))}px`;
        scoreNumEl.textContent = Number.isFinite(numericScore) ? "0" : String(targetScore);
        head.appendChild(scoreNumEl);
      }
      reviewEl.appendChild(head);

      if (review.note || review.summary) {
        const sub = document.createElement("div");
        sub.className = "drd-rev-sub";
        sub.textContent = String(review.note || review.summary);
        reviewEl.appendChild(sub);
      }

      if (rows.length) {
        const viewport = document.createElement("div");
        viewport.className = "drd-rows-viewport";
        rowsTrack = document.createElement("div");
        rowsTrack.className = "drd-rows-track";
        let focusIdx = -1;
        rows.forEach((row, idx) => {
          const item = document.createElement("div");
          const isFocus = Boolean(row.focus || row.active || row.highlight);
          if (isFocus && focusIdx < 0) focusIdx = idx;
          item.className = isFocus ? "drd-row is-focus" : "drd-row";
          const rank = document.createElement("span");
          rank.className = "drd-row-rank";
          rank.textContent = String(row.rank ?? (idx + 1));
          const name = document.createElement("span");
          name.textContent = String(row.name ?? row.label ?? "");
          const val = document.createElement("span");
          val.className = "drd-row-val";
          val.textContent = String(row.score ?? row.value ?? "");
          item.append(rank, name, val);
          rowsTrack.appendChild(item);
        });
        viewport.appendChild(rowsTrack);
        reviewEl.appendChild(viewport);
        const estRowH = 56;
        const visibleCount = Math.max(3, Math.floor((reviewRect.height - 190) / estRowH));
        if (focusIdx >= visibleCount - 1) {
          scrollDistance = Math.max(0, (focusIdx - Math.floor(visibleCount / 2)) * estRowH);
        }
      }
    }
  }

  const at = Math.max(0, num(payload.at, num(params.at, 0)));
  const dockDur = Math.max(0.1, num(payload.dockDuration, num(params.dockDuration, 0.65)));
  const scoreAt = at + num(payload.scoreOffset, 0.15);
  const rankAt = at + num(payload.rankOffset, 0.75);
  const rankDur = Math.max(0.1, num(payload.rankDuration, 0.75));

  if (duration > 0) tl.to({}, { duration: Math.max(duration, rankAt + rankDur + 0.1) }, 0);

  if (mediaEl) {
    tl.set(mediaEl, { left: fromRect.x, top: fromRect.y, width: fromRect.width, height: fromRect.height }, 0);
    tl.to(mediaEl, { left: toRect.x, top: toRect.y, width: toRect.width, height: toRect.height, duration: dockDur, ease: "power2.inOut" }, at);
  }
  if (reviewEl) {
    tl.set(reviewEl, { opacity: 0, y: 14 }, 0);
    tl.fromTo(reviewEl, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }, scoreAt);
  }
  if (scoreNumEl && Number.isFinite(numericScore)) {
    const decimals = String(targetScore).includes(".") ? Math.min(2, String(targetScore).split(".")[1].length) : 0;
    const suffix = review.suffix || "";
    const counter = { v: 0 };
    const paint = () => {
      scoreNumEl.textContent = (decimals > 0 ? counter.v.toFixed(decimals) : String(Math.round(counter.v))) + suffix;
    };
    tl.set(counter, { v: 0 }, 0);
    tl.fromTo(counter, { v: 0 }, { v: numericScore, duration: 0.55, ease: "power2.out", onUpdate: paint }, scoreAt + 0.05);
  }
  if (rowsTrack && scrollDistance > 0) {
    tl.set(rowsTrack, { y: 0 }, 0);
    tl.to(rowsTrack, { y: -scrollDistance, duration: rankDur, ease: "power2.inOut" }, rankAt);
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
      if (mediaEl) mediaEl.replaceChildren();
      if (reviewEl) reviewEl.replaceChildren();
      if (chapterEl) chapterEl.replaceChildren();
    },
  };
}

export default init;
