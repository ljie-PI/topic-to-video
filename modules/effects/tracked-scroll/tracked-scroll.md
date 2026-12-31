---
id: tracked-scroll
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [tracked-scroll, 长图, 逐段阅读, 寻行, 榜单, 核对原文, 表格截图]
summary: "平视停靠精读：固定视口内按阅读停点匀速滚动并停稳，保留上下文。"
cases:
  - when: "从第一季度看到第四季度只有表格截图需要核对原文，或长公告要先读适用范围再读例外条款"
    task: "按原文顺序平视定位多处证据"
    requires: [readable_long_asset, known_stops]
    avoid: "只看一个角落的数字、3D 倾斜、快速扫页"
    aliases: [往下翻, 滚到, 核对原文, 表格截图, 停在这一行]
    sources: [motion-list/18, motion-list/52, legacy/viewport-reveal]
  - when: "翻到下一条长榜单仍在同一视口内，保持上下名次上下文精读"
    task: "同一视口寻行并保留名次上下文"
    requires: [readable_long_asset, known_stops]
    avoid: "只公布一个总分、跨页切换"
    aliases: [翻到下一条, 长榜单, 同一视口, 排行榜]
    sources: [legacy/leaderboard, legacy/tracked-scroll]
---

# 平视停靠精读

## 1. 触发信号与边界

- 触发：长公告或榜单需要保留上下文逐段阅读。
- 禁用：3D 倾斜、快速扫页、打乱原文顺序。
- 这是平视精读，不得照搬网页倾斜聚光的透视镜头。
- 默认数据是演示，不声称任何真实产品、机构或审计结论。
- 精读必须按旁白留足停留，不能只按镜头节拍压缩。

## 2. 参数与数据契约

| 输入 | 默认 / 约束 | 用途 |
| --- | --- | --- |
| duration | 3 秒，最小 0.01 秒 | 局部时间上界，不拉伸叙事锚点 |
| params | duration | 可选控制项，未传用演示值 |
| data | rows / stops[{y,at,hold,row}] | 文案与内容，不执行 HTML |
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
   └─ viewport → content → entry；rail → thumb 与 content 为兄弟
```

- content 独占 translateY；thumb 独占对应滚动比例。
- stage 独占响应式等比 scale，内部不读取实时视口。
- 装饰与正文均在同一逻辑坐标内对齐。
- 没有隐藏的全局相机，也不登记全局 timeline。
- 根节点负责 overflow:hidden，不把内容泄漏到字幕区。
- 主题 CSS 变量继承自宿主，fallback 仅供脱离宿主预览。
- 实心面不加边框；连线是信息关系而非轮廓装饰。

## 4. 核心机制与协同接缝

### 数学与时序

- 停留区间 y=a.y；移动区间 y=a.y+(b.y−a.y)×linear(p)。
- 默认停留 0.8 秒，再用 0.8 秒线性移动 200 单位；每次到达重新高亮。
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
  const rows=data.rows??['Scope and definitions','Eligibility requirements','Submission schedule','Evidence and attribution','Review procedure','Appeal window','Publication conditions','Data retention','Contact and support','Revision history','Effective date','Related notices'];
  rows.forEach((text,i)=>{const e=document.createElement('div');e.className='entry';const n=document.createElement('span');n.className='rank';n.textContent=String(i+1).padStart(2,'0');const name=document.createElement('span');name.className='name';name.textContent=typeof text==='string'?text:text.text;e.append(n,name);q('.content').append(e);});
  const maxY=Math.max(0,rows.length*100-640);
  const stops=(data.stops??[{y:0,at:0,hold:.8,row:2},{y:200,at:1.6,hold:.8,row:4},{y:400,at:3.2,hold:.8,row:6}]).map(s=>({...s,y:Math.max(0,Math.min(maxY,Number(s.y)||0)),hold:Math.max(.6,Math.min(1.2,Number(s.hold)||.8))})).sort((a,b)=>a.at-b.at);
  function seek(t){if(dead)return;t=Math.max(0,Math.min(end,Number(t)||0));let y=stops[0]?.y??0,current=stops[0]?.row??0;
    for(let i=0;i<stops.length;i++){const a=stops[i],b=stops[i+1];if(t<a.at)break;y=a.y;current=a.row??Math.round(y/100)+2;if(b&&t>a.at+a.hold&&t<b.at){const p=clamp01((t-a.at-a.hold)/Math.max(.001,b.at-a.at-a.hold));y=a.y+(b.y-a.y)*p;current=-1;} }
    q('.content').style.transform=`translateY(${-y}px)`;
    qa('.entry').forEach((e,i)=>e.classList.toggle('active',i===current));
    q('.thumb').style.transform=`translateY(${maxY?y/maxY*442:0}px)`;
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

- 停靠点 y 钳制到 contentHeight−viewportHeight，保持上下原文可见。
- 这是平视精读，不得照搬网页倾斜聚光的透视镜头。
- 在 0 秒、动作中点、稳定点、结束点各检查一次。
- 按结束 → 起点 → 中点顺序逆跳，像素应与顺序采样一致。
- 阅读文字不能越过安全区；视口不能随内容漂移。
- 数字列使用 tabular-nums，避免计数时横向抖动。

### 真实视频回归

```sh
python scripts/module-catalog.py render-preview tracked-scroll \
  --output plans/effect-renders/tracked-scroll.mp4 \
  --duration 3.0 --fps 30 --size 1920x1080
```

- ffprobe_valid：分辨率、帧率、流与时长均符合要求。
- deterministic：顺序与反向时间定位得到同一画面。
- non_static：抽样帧存在真实运动，而非空 timeline。
- non_blank：主体与正文真实可见。
- MP4 只放在预览目录，不提交进 modules。
