---
id: inline-slot-expand
scope: scene
family: effects
status: verified
runtime: module
energy: [moderate]
helpers: [deterministic.mjs]
tags: [inline-slot-expand, native, deterministic]
summary: "行内零槽开缝：离线原生模块，主题驱动，局部时间确定性。"
cases:
  - when: "短句中的证据需要自然长出来"
    task: "行内零槽开缝"
    requires: [可确认的内容语义, 足够的阅读时长]
    avoid: "长标题、无关图示、密集条款"
    aliases: [inline-slot-expand]
    sources: [本地原生实现]
---

# 行内零槽开缝

## 1. 触发信号与边界

- 触发：短句中的证据需要自然长出来。
- 禁用：长标题、无关图示、密集条款。
- 起态先放一句完整短句，不能为尚未出现的卡片留洞。
- 默认数据是演示，不声称任何真实产品、机构或审计结论。
- 精读必须按旁白留足停留，不能只按镜头节拍压缩。

## 2. 参数与数据契约

| 输入 | 默认 / 约束 | 用途 |
| --- | --- | --- |
| duration | 3 秒，最小 0.01 秒 | 局部时间上界，不拉伸叙事锚点 |
| params | openDuration / slotWidth / takeover | 可选控制项，未传用演示值 |
| data | left / right / value | 文案与内容，不执行 HTML |
| 逻辑舞台 | 1920×1080 | 按宿主宽高等比缩放 |
| 背景 | var(--c-bg) | 宿主主题 |
| 纸面 | var(--c-card) | 实心容器 |
| 次级面 | var(--c-surface) | 结构层级 |
| 正文 | var(--c-ink) | 主阅读内容 |
| 辅助文 | var(--c-ink2) | 来源与说明 |
| 强调 | var(--c-focus) | 单一视线焦点 |
| 字体 | var(--font-body) | 跟随离线主题 |
| 图形 | stroke:none | 描边仅用于必要关联引线 |

### 输入准备

1. 在 init 前完成来源核实与文本清理。
2. 用 data 替换演示文案，不写死品牌配色。
3. 输入数组应保持语义顺序，禁止播放中重排。
4. 文字用 textContent 写入，避免注入任意 HTML。
5. 空间不足时减少内容，不把字号无限缩小。
6. 竖屏应另行重排，不将横版压扁。

## 3. 承重 DOM 与渲染层

```text
root / 固定宿主，裁切视口
└─ stage / 1920×1080 逻辑坐标
   └─ sentence → left + slot → evidence + right
```

- slot 独占布局宽度；evidence 独占浮现与可选接管 scale。
- stage 独占响应式等比 scale，内部不读取实时视口。
- 装饰与正文均在同一逻辑坐标内对齐。
- 没有隐藏的全局相机，也不登记全局 timeline。
- 根节点负责 overflow:hidden，不把内容泄漏到字幕区。
- 主题 CSS 变量继承自宿主，fallback 仅供脱离宿主预览。
- 实心面不加边框；连线是信息关系而非轮廓装饰。

## 4. 核心机制与协同接缝

### 数学与时序

- 槽宽为 W×smoothstep(p)，flex 居中自动分配左右各 W/2 的位移。
- 开缝从 0.18 秒开始，持续 0.25–0.40 秒；宽度进度达到 60% 才显现证据。
- 所有进度先 clamp 到 0–1，再用于透明度或空间映射。
- smoothstep(p)=p²(3−2p)，端点速度为零。
- 离散姿态例外：必须直接按时间索引状态表。
- 不累计上一帧的位置，也不从 DOM 读取上次 seek 的状态。
- 不用 requestAnimationFrame、定时器或随机数驱动可见状态。
- 过短 duration 只裁切后续动作，不强行压缩阅读停留。

### setup 与测量

- init 创建局部 paused timeline 与可选的数据节点。
- ready 等待 document.fonts.ready，避免字体切换改变基线。
- stage 的单次宿主尺寸读取在 setup 与 ready 阶段完成。
- 此实现使用显式逻辑坐标，不需要逐帧 getBoundingClientRect。
- 要扩展自适应排版，应在 ready 后一次测量并缓存结果。
- 不得在 seek 内混入字体等待、异步请求或 DOM 测量。
- destroy 在 ready 前发生时，异步回调必须检查 dead。

### 与上下游的接缝

- 上游先挂载 HTML template，再调用 init。
- 外层负责把场景局部秒传给 seek，不传绝对全片时间。
- data 与 params 仅在 setup 消费；变更输入请销毁后重建。
- 宿主可以等待 ready 后再开始抽帧。
- 不把本效果的 timeline 注册到 window。
- 下游转场前保留最终稳定画面，不能提前清空节点。

## 5. 可改写原生代码骨架

下面摘自可运行模块；完整实现见同目录 .mjs 与 .html。
保留纯局部 seek 结构，修改内容层而不是添加全局播放循环。

```js
import {clamp01, smoothstep, addPathDraw} from '../shared/deterministic.mjs';
export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const q = s => root.querySelector(s), qa = s => [...root.querySelectorAll(s)];
  const timeline = gsap.timeline({paused:true});
  const end = Math.max(.01, Number(duration)||3);
  let dead=false;
  const stage=q('.stage');
  const size=()=>{stage.style.transform=`scale(${Math.min(root.clientWidth/1920,root.clientHeight/1080)})`;};
  size();
  q('.left').textContent=data.left??'Make'; q('.right').textContent=data.right??'room';
  q('.evidence').firstChild.textContent=data.value??'84%';
  const opening=Math.max(.25,Math.min(.4,Number(params.openDuration)||.35));
  function seek(t){if(dead)return;t=Math.max(0,Math.min(end,Number(t)||0));
    const p=smoothstep((t-.18)/opening), width=Number(params.slotWidth??390)*p;
    q('.slot').style.width=`${width}px`;
    const a=clamp01((p-.6)/.4), takeover=params.takeover?smoothstep((t-1.6)/.7):0;
    q('.evidence').style.opacity=String(a);
    q('.evidence').style.transform=`translateX(-50%) translateY(${(1-a)*18}px) scale(${.88+.12*a+takeover*.6})`;
    q('.left').style.opacity=q('.right').style.opacity=String(1-takeover);
  }
  const ready=document.fonts.ready.then(()=>{if(!dead){size();seek(0);}});
  seek(0);
  return {timeline,ready,seek,destroy(){if(dead)return;dead=true;timeline.kill();root.replaceChildren();}};
}
```

## 6. 高频翻车点与验收

1. 时间方向依赖：倒跳后不得保留上次高亮或姿态。
2. 内容伪证：演示数值不得替代真实来源。
3. transform 抢占：外层缩放与内部位移必须分 wrapper。
4. 实心规范：不要重新加纸张细边框或装饰轮廓。
5. 清理遗漏：destroy 必须 kill timeline 并清空 root。

### 本效果专项检查

- 0 秒槽宽必须等于 0；倒跳到 0 恢复紧邻基线。
- 起态先放一句完整短句，不能为尚未出现的卡片留洞。
- 在 0 秒、动作中点、稳定点、结束点各检查一次。
- 按结束 → 起点 → 中点顺序逆跳，像素应与顺序采样一致。
- 阅读文字不能越过安全区；视口不能随内容漂移。
- 数字列使用 tabular-nums，避免计数时横向抖动。

### 真实视频回归

```sh
python scripts/module-catalog.py render-preview inline-slot-expand \
  --output plans/effect-renders/inline-slot-expand.mp4 \
  --duration 3.0 --fps 30 --size 1920x1080
```

- ffprobe_valid：分辨率、帧率、流与时长均符合要求。
- deterministic：顺序与反向时间定位得到同一画面。
- non_static：抽样帧存在真实运动，而非空 timeline。
- non_blank：主体与正文真实可见。
- MP4 只放在预览目录，不提交进 modules。
