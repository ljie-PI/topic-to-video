---
id: pixel-scene
scope: scene
family: effects
status: verified
runtime: module
energy: [moderate]
helpers: [deterministic.mjs]
tags: [pixel-scene, native, deterministic]
summary: "十二像素离散叙事：离线原生模块，主题驱动，局部时间确定性。"
cases:
  - when: "用角色待机与处理解释事件驱动机制"
    task: "十二像素离散叙事"
    requires: [可确认的内容语义, 足够的阅读时长]
    avoid: "需要实录、精确性能比较、复杂人物情绪"
    aliases: [pixel-scene, sprite-move]
    sources: [本地原生实现]
---

# 十二像素离散叙事

## 1. 触发信号与边界

- 触发：用角色待机与处理解释事件驱动机制。
- 禁用：需要实录、精确性能比较、复杂人物情绪。
- 角色严禁平滑插值、淡化交叉混合与抗锯齿轮廓。
- 默认数据是演示，不声称任何真实产品、机构或审计结论。
- 精读必须按旁白留足停留，不能只按镜头节拍压缩。

## 2. 参数与数据契约

| 输入 | 默认 / 约束 | 用途 |
| --- | --- | --- |
| duration | 3 秒，最小 0.01 秒 | 局部时间上界，不拉伸叙事锚点 |
| params | duration | 可选控制项，未传用演示值 |
| data | 默认三套姿态与状态文案 | 文案与内容，不执行 HTML |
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
   └─ world → svg → ground / cloud / terminal / actor → pose → rect
```

- actor 只持有整数 translate；pose 只持有 display 硬切。
- stage 独占响应式等比 scale，内部不读取实时视口。
- 装饰与正文均在同一逻辑坐标内对齐。
- 没有隐藏的全局相机，也不登记全局 timeline。
- 根节点负责 overflow:hidden，不把内容泄漏到字幕区。
- 主题 CSS 变量继承自宿主，fallback 仅供脱离宿主预览。
- 实心面不加边框；连线是信息关系而非轮廓装饰。

## 4. 核心机制与协同接缝

### 数学与时序

- step=floor(max(0,t−0.3)/0.055)，位置为 288+24×min(36,step)。
- 0–0.3 秒站立；36 次离散跳步；到达后待机，状态条瞬时切换。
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
  const ns='http://www.w3.org/2000/svg';
  const patterns=[['011110','111111','102201','111111','011110','010010','110011'],['011110','111111','102201','111111','011110','110010','000011'],['011110','111111','102201','111111','011110','010011','110000']];
  const poses=patterns.map(pattern=>{const group=document.createElementNS(ns,'g');pattern.forEach((row,y)=>[...row].forEach((v,x)=>{if(v==='0')return;const r=document.createElementNS(ns,'rect');for(const [k,val] of Object.entries({x:x*12,y:y*12,width:12,height:12,class:v==='2'?'eye':'sprite'}))r.setAttribute(k,val);group.append(r);}));q('.actor').append(group);return group;});
  function seek(t){if(dead)return;t=Math.max(0,Math.min(end,Number(t)||0));
    const step=Math.min(36,Math.floor(Math.max(0,t-.3)/.055));
    const walking=t>=.3&&step<36, pose=walking?1+step%2:0;
    q('.actor').setAttribute('transform',`translate(${288+step*24} 396)`);
    poses.forEach((p,i)=>p.style.display=i===pose?'inline':'none');
    q('.status').textContent=walking?'PROCESSING · one discrete step at a time':step===36?'STANDBY · work complete':'READY · waiting for an event';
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

- 所有角色像素与位移都必须是 12 的整数倍。
- 角色严禁平滑插值、淡化交叉混合与抗锯齿轮廓。
- 在 0 秒、动作中点、稳定点、结束点各检查一次。
- 按结束 → 起点 → 中点顺序逆跳，像素应与顺序采样一致。
- 阅读文字不能越过安全区；视口不能随内容漂移。
- 数字列使用 tabular-nums，避免计数时横向抖动。

### 真实视频回归

```sh
python scripts/module-catalog.py render-preview pixel-scene \
  --output plans/effect-renders/pixel-scene.mp4 \
  --duration 3.0 --fps 30 --size 1920x1080
```

- ffprobe_valid：分辨率、帧率、流与时长均符合要求。
- deterministic：顺序与反向时间定位得到同一画面。
- non_static：抽样帧存在真实运动，而非空 timeline。
- non_blank：主体与正文真实可见。
- MP4 只放在预览目录，不提交进 modules。
