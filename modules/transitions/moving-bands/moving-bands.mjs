// moving-bands.mjs — 分带错峰滑换转场（支持全屏与 params.region 局部区域）。
//
// 遵循 modules/modules.md 唯一初始化契约：
//   export function init(root, { params, data, duration, gsap })
//   返回 { timeline, ready, seek(t), destroy() }

import {
  applyRegionBox,
  buildLayerContent,
  clamp,
  num,
  resolveRegion,
} from "../shared/transition-region.mjs";

function stripIds(node) {
  if (!node || node.nodeType !== 1) return;
  if (node.hasAttribute("id")) node.removeAttribute("id");
  node.querySelectorAll("[id]").forEach((el) => el.removeAttribute("id"));
}

function buildFallbackCard(title, body, { isNew = false } = {}) {
  const card = document.createElement("div");
  card.className = isNew ? "mb-card is-new" : "mb-card";
  const heading = document.createElement("div");
  heading.className = "mb-title";
  heading.textContent = String(title || (isNew ? "新画面" : "旧画面"));
  card.appendChild(heading);
  if (body) {
    const desc = document.createElement("div");
    desc.className = "mb-body";
    desc.textContent = String(body);
    card.appendChild(desc);
  }
  return card;
}

function resolveBandSpans(rawCuts, bandCount, totalSize) {
  if (Array.isArray(rawCuts) && rawCuts.length > 0) {
    const interior = rawCuts
      .map((v) => num(v, NaN))
      .filter((v) => Number.isFinite(v) && v > 0 && v < totalSize)
      .sort((a, b) => a - b);
    const dedup = interior.filter((v, i) => i === 0 || v - interior[i - 1] >= 1);
    if (dedup.length > 0) {
      const edges = [0, ...dedup, totalSize];
      return edges.slice(0, -1).map((a, i) => [a, edges[i + 1]]);
    }
  }
  const count = Math.max(2, Math.min(12, Math.round(num(bandCount, 4))));
  return Array.from({ length: count }, (_, i) => [
    (totalSize * i) / count,
    (totalSize * (i + 1)) / count,
  ]);
}

function resolveOrders(rawOrder, count) {
  if (Array.isArray(rawOrder) && rawOrder.length === count) {
    const vals = rawOrder.map((v, i) => num(v, i / Math.max(1, count - 1)));
    const lo = Math.min(...vals);
    const hi = Math.max(...vals);
    const span = hi - lo;
    return span > 0 ? vals.map((v) => (v - lo) / span) : vals.map(() => 0);
  }
  return Array.from({ length: count }, (_, i) => (count > 1 ? i / (count - 1) : 0));
}

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("moving-bands requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#mb-stage") || root;
  const incomingHost = root?.querySelector("#mb-incoming");
  const bandsHost = root?.querySelector("#mb-bands");

  if (!incomingHost || !bandsHost) {
    throw new Error("moving-bands requires the template mount (moving-bands.html)");
  }

  applyRegionBox(stage, region, { clip: true });
  incomingHost.replaceChildren();
  bandsHost.replaceChildren();

  const at = Math.max(0, num(payload.at, num(params.at, 0)));
  const dur = Math.max(0.05, num(payload.duration, num(params.duration, 0.55)));
  const axis = String(payload.axis || params.axis || "x") === "y" ? "y" : "x";
  const direction = num(payload.direction, num(params.direction, -1)) >= 0 ? 1 : -1;
  const lag = clamp(num(payload.lag, num(params.lag, 0.42)), 0, 0.75);
  const ease = String(payload.ease || params.ease || "power3.inOut");

  const newDesc = payload.new ?? payload.to ?? payload.incoming ?? null;
  if (newDesc) {
    incomingHost.appendChild(buildLayerContent(newDesc, { mediaReady, cleanups }));
  } else {
    incomingHost.appendChild(buildFallbackCard(payload.newTitle, payload.newBody, { isNew: true }));
  }

  const oldDesc = payload.old ?? payload.from ?? payload.outgoing ?? null;
  const oldMaster = oldDesc
    ? buildLayerContent(oldDesc, { mediaReady, cleanups })
    : buildFallbackCard(payload.oldTitle, payload.oldBody, { isNew: false });

  // axis === "x"：横向行条带沿 X 轴滑出；axis === "y"：纵向列条带沿 Y 轴滑出。
  const crossSize = axis === "x" ? region.height : region.width;
  const travel = (axis === "x" ? region.width : region.height) * direction;
  const spans = resolveBandSpans(
    payload.cuts ?? params.cuts,
    payload.bands ?? params.bands,
    crossSize,
  );
  const orders = resolveOrders(payload.order ?? params.order, spans.length);
  const bandDur = Math.max(0.04, dur * (1 - lag));

  if (duration > 0) tl.to({}, { duration: Math.max(duration, at + dur) }, 0);

  if ((payload.mode || params.mode) === 'blinds') {
    const oldHost=document.createElement('div'); Object.assign(oldHost.style,{position:'absolute',inset:'0'});oldHost.appendChild(oldMaster);bandsHost.appendChild(oldHost);
    const covers=spans.map(([a,b])=>{const el=document.createElement('div');Object.assign(el.style,{position:'absolute',background:'var(--c-focus)',left:axis==='x'?'0':`${a}px`,top:axis==='x'?`${a}px`:'0',width:axis==='x'?'100%':`${b-a}px`,height:axis==='x'?`${b-a}px`:'100%'});bandsHost.appendChild(el);return el;});
    const state={p:0}; const draw=()=>{const p=clamp(state.p);oldHost.style.opacity=p<.5?'1':'0';covers.forEach((el,i)=>{const lag=i/covers.length*.12;const q=p<.5?clamp((p-lag)/(.5-.12)):1+clamp((p-.5-lag)/(.5-.12));el.style.transform=`translate${axis==='x'?'X':'Y'}(${(q-1)*travel}px)`;});};
    tl.fromTo(state,{p:0},{p:1,duration:dur,ease:'none',onUpdate:draw},at);draw();
    return {timeline:tl,ready:Promise.all(mediaReady),seek(t){tl.seek(Math.max(0,num(t,0)),false);state.p=clamp((num(t,0)-at)/dur);draw();},destroy(){tl.kill();cleanups.forEach(fn=>fn());bandsHost.replaceChildren();incomingHost.replaceChildren();}};
  }

  spans.forEach(([startPx, endPx], index) => {
    const band = document.createElement("div");
    band.className = "mb-band";
    band.setAttribute("data-layout-ignore", "");
    const startPct = (startPx / crossSize) * 100;
    const endPct = ((crossSize - endPx) / crossSize) * 100;
    band.style.clipPath = axis === "x"
      ? `inset(${startPct.toFixed(3)}% 0% ${endPct.toFixed(3)}% 0%)`
      : `inset(0% ${endPct.toFixed(3)}% 0% ${startPct.toFixed(3)}%)`;

    if (index === 0) {
      band.appendChild(oldMaster);
    } else {
      const clone = oldMaster.cloneNode(true);
      stripIds(clone);
      band.appendChild(clone);
    }
    bandsHost.appendChild(band);

    const delay = orders[index] * lag * dur;
    const fromProps = { x: 0, y: 0, display: "block" };
    const toProps = axis === "x"
      ? { x: travel, y: 0, duration: bandDur, ease }
      : { x: 0, y: travel, duration: bandDur, ease };

    tl.set(band, fromProps, 0);
    tl.fromTo(band, fromProps, toProps, at + delay);
    tl.set(band, { display: "none" }, at + delay + bandDur);
  });

  return {
    timeline: tl,
    ready: Promise.all(mediaReady).then(() => undefined),
    seek(t) {
      tl.seek(Math.max(0, num(t, 0)), false);
    },
    destroy() {
      tl.kill();
      cleanups.forEach((fn) => fn());
      bandsHost.replaceChildren();
      incomingHost.replaceChildren();
    },
  };
}

export default init;
