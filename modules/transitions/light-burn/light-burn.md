---
id: light-burn
family: fx-stylized
status: verified
runtime: module
energy: [high]
helpers: [transition-region.mjs]
tags: [transition, region, deterministic]
cases:
  - when: "motion-list #66: light-burn"
    task: "Region-safe visual handoff"
    requires: [outgoing, incoming]
    avoid: "Continuous reading and reduced-motion contexts"
    aliases: ["motion-66"]
    sources: ["motion-list.md#66"]
  - when: "motion-list #76: light-burn"
    task: "Region-safe visual handoff"
    requires: [outgoing, incoming]
    avoid: "Continuous reading and reduced-motion contexts"
    aliases: ["motion-76"]
    sources: ["motion-list.md#76"]
  - when: "motion-list #77: light-burn"
    task: "Region-safe visual handoff"
    requires: [outgoing, incoming]
    avoid: "Continuous reading and reduced-motion contexts"
    aliases: ["motion-77"]
    sources: ["motion-list.md#77"]
  - when: "motion-list #78: light-burn"
    task: "Region-safe visual handoff"
    requires: [outgoing, incoming]
    avoid: "Continuous reading and reduced-motion contexts"
    aliases: ["motion-78"]
    sources: ["motion-list.md#78"]
summary: "Deterministic region-safe light-burn."
---


# light-burn

## 1. 触发信号与边界

light-burn 用于短促章节交接；不得在连续正文阅读中使用。
只替换指定区域内容，不重排区域外的字幕、导航、讲解人或页眉。
需要连贯精读时，优先使用普通 cut 或 crossfade。
不得以转场制造实际内容没有的因果关系或证据。
默认样例仅说明视觉结构，不是业务数据或真实产品截图。

## 2. 参数与数据契约

| 参数 | 默认 | 范围与语义 |
| --- | --- | --- |
| params.at | 0 | 非负局部秒，开始时刻 |
| params.duration | duration | 最小 .08 秒，建议 .4–1.5 秒 |
| duration | 1 | 宿主提供的局部时长 |
| params.region | 全画布 | x/y/width/height 或数组 |
| params.width | root.clientWidth | 画布宽度，非位移常量 |
| params.height | root.clientHeight | 画布高度，非位移常量 |
| 变体参数 | 首个枚举项 | mode: leak / overexpose / film-burn / page-burn |

- data.outgoing 优先于 data.from。
- data.incoming 优先于 data.to。
- DOM Element 被借用，不会复制成静态图片。
- { html } 挂入内容宿主，调用方负责清理不可信 HTML。
- { src } 使用共享图片/视频内容适配器。
- src 描述可带 kind、fit、alt。
- 缺省内容提供两张完整的示意章节卡。
- 不支持远程运行时加载或第三方插件依赖。
- 未知枚举退回默认分支；调用方应传表列的合法枚举。
- 修改画布尺寸后应销毁并重新初始化。
- 所有主题颜色从 CSS token 获取。
- --c-canvas 是区域底色。
- --c-surface 是旧页底色。
- --c-chrome 是新页底色。
- --c-chrome-ink 是反相文字。
- --c-focus 是强调色与色块主色。
- --c-ink 是普通文本颜色。
- --font-sans 来自主题离线字体。

## 3. 承重 DOM 与通道所有权

```text
#root                         画布坐标，不做运动
└─ .t12-stage                 区域定位、overflow、perspective
   ├─ .t12-old                旧页运动及滤镜通道
   │  └─ layer content        宿主内容，不改写内部 transform
   ├─ .t12-new                新页运动、透明度及 clip-path
   │  └─ layer content        宿主内容，不改写内部 transform
   └─ optional color blocks   独立遮挡，z-index=3
```

区域 left/top/width/height 仅在 setup 设置。
每次绘制完整重置两个运动包装器，避免逆跳保留上一帧滤镜。
包装器独占 transform，宿主内容可安全保留自己的内部动画。
stage 不随缩放运动，区域之外始终不被绘制。
区域容器 isolation 保证内部层级不会覆盖宿主其他面板。
借用节点的原位置由共享工具留下 comment 锚点。
返还顺序不依赖相邻节点仍在原父节点内。

## 4. 数学机制与协同接缝

局部线性进度 u=clamp((t-at)/seconds)。
统一平滑包络 p=u²(3−2u)，端点速度归零。
以下为每次 draw 的闭式机制（p 为平滑后的局部进度）：
```js
const mode=params.mode || 'leak', env=Math.sin(p*Math.PI);
    old.style.opacity=p<.5?'1':'0'; incoming.style.opacity=p>=.5?'1':'0';
    fx.style.opacity=String(env); fx.style.background=mode==='overexpose'?'var(--c-chrome-ink)':`radial-gradient(ellipse at ${mode==='film-burn'?0:100}% ${mode==='page-burn'?100:50}%, var(--c-chrome-ink), var(--c-focus) 35%, transparent 75%)`;
    fx.style.transform=`scale(${1+env*.4}) translateX(${region.width*.05*Math.sin(p*11)*env}px)`;
    const active=p<.5?old:incoming; active.style.filter=`brightness(${1+(mode==='overexpose'?3:1)*env})`;
    if(mode==='page-burn') {
      const offsets=[0,.03,-.02,.04,-.01], q=clamp(p*2), edge=(2-2*q)*100;
      const noise=offsets[Math.min(4,Math.floor(p*5))]*env*100;
      old.style.clipPath=q<.5?`polygon(0 0,100% 0,100% ${edge-100}%,${edge-100+noise}% 100%,0 100%)`:`polygon(0 0,${edge}% 0,${edge*.5+noise}% ${edge*.5}%,0 ${edge}%)`;
    }
    if(p===0 || p===1) active.style.filter='none';
```
所有位移、透视与遮罩距离由 resolveRegion 的 width/height 推导。
不依赖固定横屏尺寸，正方形、竖屏和局部框遵循相同数学。
时间轴只驱动普通对象 state.p，不直接竞争 DOM 的 transform。
onUpdate 在每次 seek 时把完整状态写回 DOM。
seek(t) 另外按绝对时间校正 state，保证开始点以前也能逆跳。
ready 等待 document.fonts.ready 与共享适配器的媒体就绪 Promise。
setup 不需要逐帧 getBoundingClientRect，也没有布局反馈循环。
区域大小从根节点解析一次，避免动画过程 layout 抖动。
所有滤镜只发生在短转场包装器，不改动媒体源。
终帧旧页透明，新页完全可见，新页 filter=none。
不使用墙钟、随机数、CSS animation 或无限 repeat。

## 5. 可改写原生代码骨架

```js
import { init } from './light-burn.mjs';
const instance = init(root, {
  params: { region: { x: 80, y: 90, width: 900, height: 600 }, duration: .8 },
  data: { outgoing: oldNode, incoming: { html: '<strong>Next</strong>' } },
  duration: .8,
  gsap,
});
await instance.ready;
instance.seek(.4);
instance.seek(0);
instance.seek(.8);
instance.destroy();
```

返回 timeline 是暂停的局部 GSAP 时间轴。
宿主宜调用 seek(t)；直接 timeline.seek(t) 在动画有效区间也会触发绘制。
多次 destroy 安全，不会重复归还 DOM。
销毁先 kill 时间轴，然后按原锚点返还借用节点。
销毁最后清空自有内容包装器与可选色块。
重新挂载必须使用新的 init 实例，不复用已销毁时间轴。

## 6. Top 5 翻车点与验收

1. 不可把全画布宽高直接写入运动公式，局部 region 会产生错误距离。
2. 不可取消 stage overflow:hidden，否则模糊与过冲会污染字幕区。
3. 不可只记录 nextSibling，还原两个相邻借用节点会改变顺序。
4. 不可累积 transform，逆序 seek 必须与顺序同秒完全相同。
5. 不可保留终帧 filter，最终新页应清晰且实心。

### 自动化与交付

- tests/test_transitions_t12.py 遍历所有合法变体。
- 同时验证全屏与局部区域几何。
- 比较正序和乱序关键秒 DOM 状态。
- 销毁后校验相邻借用节点顺序。
- HTML 与 src 描述走同一适配器。
- render-preview 输出真实 H.264 视频。
- ffprobe 校验视频有效、尺寸与帧率。
- 帧差门禁拦截静止或空白输出。
- preview-transition 输出六格 PNG 预览条。
- 高清交付参数为 1.5 秒、30 fps、1920×1080。
- MP4 只放 plans/effect-renders，不提交版本库。
