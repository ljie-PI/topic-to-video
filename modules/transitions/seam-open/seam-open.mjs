// seam-open.mjs — 中缝推开揭露转场（支持全屏与 params.region 局部区域）。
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
  card.className = isNew ? "so-card is-new" : "so-card";
  const heading = document.createElement("div");
  heading.className = "so-title";
  heading.textContent = String(title || (isNew ? "细节画面" : "总览画面"));
  card.appendChild(heading);
  if (body) {
    const desc = document.createElement("div");
    desc.className = "so-body";
    desc.textContent = String(body);
    card.appendChild(desc);
  }
  return card;
}

export function init(root, { params = {}, data = {}, duration = 0, gsap } = {}) {
  if (!gsap) throw new Error("seam-open requires caller-provided GSAP");
  const tl = gsap.timeline({ paused: true });
  const mediaReady = [];
  const cleanups = [];

  const payload = data && typeof data === "object" ? data : {};
  const region = resolveRegion(root, { ...params, region: params.region ?? payload.region });
  const stage = root?.querySelector("#so-stage") || root;
  const incomingHost = root?.querySelector("#so-incoming");
  const halvesHost = root?.querySelector("#so-halves");
  const seamLine = root?.querySelector("#so-seam");

  if (!incomingHost || !halvesHost) {
    throw new Error("seam-open requires the template mount (seam-open.html)");
  }

  applyRegionBox(stage, region, { clip: true });
  incomingHost.replaceChildren();
  halvesHost.replaceChildren();

  const at = Math.max(0, num(payload.at, num(params.at, 0)));
  const dur = Math.max(0.08, num(payload.duration, num(params.duration, 0.50)));
  const axis = String(payload.axis || params.axis || "x") === "y" ? "y" : "x";
  const diagonal = (payload.axis || params.axis) === 'diagonal';
  const pivot = clamp(num(payload.pivot, num(params.pivot, 0.5)), 0.15, 0.85);
  const preGap = Math.max(4, num(payload.preGap, num(params.preGap, 18)));
  const easeOpen = String(payload.ease || params.ease || "power3.inOut");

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

  if (diagonal) {
    const layer=document.createElement('div'); layer.className='so-half';
    layer.appendChild(oldMaster); halvesHost.appendChild(layer);
    if(seamLine) seamLine.style.opacity='0';
    let dead=false;
    const state={p:0};
    const draw=()=>{ const p=clamp(state.p), q=p*p*(3-2*p); incomingHost.style.transform='none';
      const edge=(2-2*q)*100;
      layer.style.clipPath=q<.5?`polygon(0 0,100% 0,100% ${edge-100}%,${edge-100}% 100%,0 100%)`:`polygon(0 0,${edge}% 0,0 ${edge}%)`;
      layer.style.opacity=p===1?'0':'1'; };
    tl.fromTo(state,{p:0},{p:1,duration:dur,ease:'none',onUpdate:draw},at); draw();
    return {timeline:tl,ready:Promise.all(mediaReady),seek(t){tl.seek(Math.max(0,num(t,0)),false);state.p=clamp((num(t,0)-at)/dur);draw();},destroy(){if(dead)return;dead=true;tl.kill();cleanups.forEach(fn=>fn());halvesHost.replaceChildren();incomingHost.replaceChildren();}};
  }

  const pivotPct = pivot * 100;
  const restPct = (1 - pivot) * 100;

  const halfA = document.createElement("div");
  halfA.className = "so-half so-half-a";
  halfA.setAttribute("data-layout-ignore", "");
  halfA.style.clipPath = axis === "x"
    ? `inset(0% ${restPct.toFixed(3)}% 0% 0%)`
    : `inset(0% 0% ${restPct.toFixed(3)}% 0%)`;
  halfA.appendChild(oldMaster);

  const halfB = document.createElement("div");
  halfB.className = "so-half so-half-b";
  halfB.setAttribute("data-layout-ignore", "");
  halfB.style.clipPath = axis === "x"
    ? `inset(0% 0% 0% ${pivotPct.toFixed(3)}%)`
    : `inset(${pivotPct.toFixed(3)}% 0% 0% 0%)`;
  const cloneB = oldMaster.cloneNode(true);
  stripIds(cloneB);
  halfB.appendChild(cloneB);

  halvesHost.appendChild(halfA);
  halvesHost.appendChild(halfB);

  const spanA = Math.ceil((axis === "x" ? region.width : region.height) * pivot) + 4;
  const spanB = Math.ceil((axis === "x" ? region.width : region.height) * (1 - pivot)) + 4;
  const preDur = dur * 0.24;
  const openDur = dur - preDur;

  if (seamLine) {
    if (axis === "x") {
      seamLine.style.left = `${Math.round(region.width * pivot) - 1}px`;
      seamLine.style.top = "0px";
      seamLine.style.width = "2px";
      seamLine.style.height = `${region.height}px`;
    } else {
      seamLine.style.left = "0px";
      seamLine.style.top = `${Math.round(region.height * pivot) - 1}px`;
      seamLine.style.width = `${region.width}px`;
      seamLine.style.height = "2px";
    }
  }

  if (duration > 0) tl.to({}, { duration: Math.max(duration, at + dur) }, 0);

  // 初始态（t = 0）：两半严密拼合遮盖底层，新层处于轻微蓄势态
  tl.set(halfA, { x: 0, y: 0, display: "block" }, 0);
  tl.set(halfB, { x: 0, y: 0, display: "block" }, 0);
  tl.set(incomingHost, { scale: 0.96 }, 0);
  if (seamLine) tl.set(seamLine, { opacity: 0 }, 0);

  // 阶段 1：微张预备缝 + 细强调线闪现
  const preA = axis === "x" ? { x: -preGap, y: 0 } : { x: 0, y: -preGap };
  const preB = axis === "x" ? { x: preGap, y: 0 } : { x: 0, y: preGap };
  const openA = axis === "x" ? { x: -spanA, y: 0 } : { x: 0, y: -spanA };
  const openB = axis === "x" ? { x: spanB, y: 0 } : { x: 0, y: spanB };

  tl.fromTo(halfA, { x: 0, y: 0 }, { ...preA, duration: preDur, ease: "power2.out" }, at);
  tl.fromTo(halfB, { x: 0, y: 0 }, { ...preB, duration: preDur, ease: "power2.out" }, at);
  if (seamLine) {
    tl.fromTo(seamLine, { opacity: 0 }, { opacity: 0.85, duration: preDur * 0.7, ease: "power2.out" }, at);
    tl.fromTo(seamLine, { opacity: 0.85 }, { opacity: 0, duration: openDur * 0.4, ease: "power2.in" }, at + preDur);
  }

  // 阶段 2：两半快速推离出框，露出居中落稳的新画面
  tl.fromTo(halfA, preA, { ...openA, duration: openDur, ease: easeOpen }, at + preDur);
  tl.fromTo(halfB, preB, { ...openB, duration: openDur, ease: easeOpen }, at + preDur);
  tl.fromTo(incomingHost, { scale: 0.96 }, { scale: 1, duration: openDur, ease: "power3.out" }, at + preDur);

  // 退场隐藏，不留残影
  tl.set(halfA, { display: "none" }, at + dur);
  tl.set(halfB, { display: "none" }, at + dur);

  return {
    timeline: tl,
    ready: Promise.all(mediaReady).then(() => undefined),
    seek(t) {
      tl.seek(Math.max(0, num(t, 0)), false);
    },
    destroy() {
      tl.kill();
      cleanups.forEach((fn) => fn());
      halvesHost.replaceChildren();
      incomingHost.replaceChildren();
    },
  };
}

export default init;
