---
id: webpage-3d-spotlight
scope: scene
status: verified
energy: moderate
runtime: module
helpers: [markers.mjs, deterministic.mjs]
tags: [scene, offline, deterministic]
summary: "Follow the evidence."
cases:
  - id: image-material
    when: "可用于配合图片素材来使用"
    task: "将抓拍或归档的产品截图、报告配图、新闻整图放进 3D 倾斜视口框内平滑滚动，配合 markers.mjs 荧光高亮与局部聚光弹出特写"
    requires: ["本地图片 data.imageSrc 与来源归档"]
    avoid: "精读细字条款仍走平视 tracked-scroll"
    aliases: [image spotlight, archived screenshot]
    sources: []
  - id: website-tour
    when: "逛官网或产品动态演示"
    task: "3D 倾斜网页滚动与前弹聚焦"
    requires: ["归档页面内容或明确标注的示意演示"]
    avoid: "精读条款走平视 tracked-scroll"
    aliases: [webpage demo, site tour]
    sources: ["motion-list.md#18", "motion-list.md#52", "motion-list.md#99", "motion-list.md#102"]
  - id: news-highlight
    when: "报道页面需要与旁白同步荧光高亮"
    task: "用 markers 实心底色标出报道原文"
    requires: ["真实归档报道与本地语音锚点"]
    avoid: "不可把默认示意页当真实新闻；精读条款走平视 tracked-scroll"
    aliases: [news highlight, voice spotlight]
    sources: ["motion-list.md#18", "motion-list.md#52", "motion-list.md#99", "motion-list.md#102"]
---

# webpage-3d-spotlight

## 1. 触发信号与边界

可用于配合图片素材来使用：data.imageSrc 接收抓拍或归档的产品截图、报告配图、新闻整图，放进 3D 倾斜视口框内平滑滚动，配合 markers.mjs 荧光高亮与局部聚光弹出特写；精读细字条款仍走平视 tracked-scroll。图片解码完成后才测量滚动上界；未传图片时保留内置演示页。
本地 voice.wav 是明确标注的合成演示语音，不冒充新闻证据。
默认演示为示意内容，生产素材必须来自归档数据。
只在旁白确实需要该叙事结构时调用，不为装饰强行插入。
任何单帧都必须有完整主体，不为下一拍预留布局空槽。

## 2. 可调参数与主题接口

| 参数 | 默认 | 约束 |
| --- | --- | --- |
| duration | 3.5 秒 | 正数；渲染入口可指定 |
| params.width | 1920 | 舞台逻辑宽度 |
| params.height | 1080 | 舞台逻辑高度 |
| params.mode | 3d | flat 关闭倾斜 |
| data | 内置示意数据 | 结构化文本，禁止未可信 HTML |
| scale | 0.94–1 | 主体不得越界 |
| easing | smoothstep | 三次连续落位 |

颜色统一读取 `--c-canvas`、`--c-card`、`--c-focus`、`--c-ink`。
辅助文字用 `--c-ink2`；审批完成用 `--c-positive`。
圆角读取 `--el-radius` / `--action-radius`。
字体读取 `--font-sans` 与 `--font-mono`。
所有图形实心无边框，SVG 使用 `stroke: none`。
不使用远程字体、图片、CDN 或品牌硬编码色值。

## 3. 承重 DOM 与通道分工

```text
page-pos → page → scroll → feature → svg；spotlight 是 scroll 兄弟。
```

位置层负责舞台平移，内容层负责静态倾斜。
有限微漂不与入场缩放写入同一个 transform 层。
遮罩裁切只在 viewport/card 外层，不裁断正文内部高亮。
覆盖层是内容层兄弟，不随内部滚动漂走。
立体数字的所有深度层共享一个字号和同一个旋转父级。
每个效果只有一个局部秒时钟，没有页面全局注册表。

## 4. 核心机制与协同接缝

### 初始化测量

先等待 `document.fonts.ready`，再读取必要布局。
不得在逐帧回调反复读取 `getBoundingClientRect()`。
网页滚动上界来自真实 scrollHeight 与 clientHeight 差值。
舞台缩放由宿主处理，模块坐标保持逻辑像素。

### 时间与缓动

`p = clamp((t - at) / span, 0, 1)`。
`smoothstep(p) = p * p * (3 - 2 * p)`。
入口与出口共享同一局部时间，逆跳也直接重建状态。
所有离散文本和步骤状态每次 render 都完整覆盖。
不依赖上一次渲染状态累积坐标。
微漂有显式 start 和 duration，出界归零。

### 关键接缝

```js
addHandDrawnMarker(timeline, svg, {kind:"highlighter", rect, at:anchor.start})
```

前后阶段共享 cue，不能一段结束后另用延迟计时器启动下一段。
读数结束需留至少 0.2 秒阅读间隔。
首拍隐藏元素必须 display:none，不能只设透明度占住网格。
按钮 --action-depth 与物理按压使用同一时钟。
高亮锚点必须取本地音频时间，不从文字长度猜测词速。
缺词级锚点时降级段落定位，不假装精确 ASR 对齐。

## 5. 可改写原生代码骨架

```js
export function init(root, { params = {}, data = {}, duration, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    // Setup once; render is a pure projection of local seconds.
    render(0);
  });
  return {
    timeline, ready,
    seek(t) { if (!dead) render(Math.max(0, Math.min(duration, t))); },
    destroy() { dead = true; timeline.kill(); root.replaceChildren(); },
  };
}
```

静态 template 存放在同名 HTML 文件中。
宿主先克隆 template 再调用 init，await ready 后开始 seek。
真实实现见同目录 MJS，骨架不依赖文本插件。
销毁会终止 timeline 并清空实例拥有的节点。

## 6. Top 5 翻车点与验收

1. 透明指标仍占布局：使用共享 applyReflowPose 关闭 display。
2. transform 相互覆盖：移动、倾斜、微漂按层拆开。
3. 倒放残留完成态：每次 render 同时重写完成与未完成分支。
4. 字体变动导致抖动：等待字体；数字使用 tabular-nums。
5. 页面滚动越界：测量内容高度，clamp 到有限 travel。

### 自动验证

使用公共 module-catalog.py render-preview，而不是录制浏览器播放。
短测试：1.2 秒、10 fps、640×360。
交付视频：3.5 秒、30 fps、1920×1080。
检查 ffprobe_valid、non_blank、non_static、deterministic 均为 true。
额外测试首拍主体中心与隐藏指标，不接受未来占位。
MP4 只放 plans/effect-renders，不提交到 Git。

### 改写检查清单

- 修改文案后检查长词换行和正文裁切。
- 替换来源时保留 archive/source provenance。
- 改 cue 后重新测试顺播、逆跳和随机 seek。
- 改主题后确认实心卡和背景有充分明度差。
- 不添加无限循环、随机种子漂移或独立 CSS transition。
- 缺少结果时保持完整演示，不造指标。
