---
id: panel-reflow
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [panel-reflow.html, panel-reflow.mjs]
tags: [motion, deterministic, native, evidence]
cases:
  - when: "Same evidence. A wider perspective."
    task: "在实心无边框画面中建立清晰的时序证据"
    avoid: "循环假进度、随机运动与依赖历史状态的动画"
    requires: []
    aliases: [panel-reflow]
    sources: [a868553]
summary: "Same evidence. A wider perspective.；离线原生可改写模块，双向确定性 seek。"
---

# panel-reflow：同一媒体框重排停靠与副面板入场

## 适用场景（结合原视频）

- **何时选用**：章节小卡平滑扩展为全宽实机演示、全宽演示缩到左侧变身证据同时右侧滑入评分/结论卡、或总榜退场后多张历史演示缩排为回顾画廊。
- **原视频场景**：
  - `QW-S02→S03 / S03→S04 / S06→S07 / S09→S10 / S11→S12`：贯穿整支评测片的「章节卡扩框 ↔ 演示缩左+右评分停靠 ↔ 三卡回顾画廊」。
  - `GLM-S17–S18`、`MM-S12 / S21 / S34`：时间线/闭环向真实演示或焦点面板重排。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `fromRect` / `toRect` | 必填 | 同一对象的起止矩形坐标 |
| `duration` | `0.50–0.90 s`（默认 `0.70 s`） | 平滑布局重排 |
| `ease` | `power3.inOut` | 起止稳重 |
| `secondaryAt` | `at + 0.15 s`（主框移动约 20–30% 时） | 右侧副面板从 `8–16 px` 偏移淡入 |
| `keepAspect` | `true` | 媒体内容只等比缩放，不拉伸变形 |

## 组合与用法

- 视觉连续性铁律：起止位置必须是**同一个媒体对象**，不要把旧媒体淡出再重新淡入新媒体。
- 场景间的完整停靠与扩框可直接采用固化转场 `designs/designs.md`、`designs/designs.md`、`designs/designs.md`；场景内部局部面板变化则按本原语实现。
- 常被 `designs/designs.md`、`designs/designs.md`、`designs/designs.md`、`designs/designs.md`、`designs/designs.md` 引用。

## 应避免

- 宽高比独立缩放导致网页、视频或人脸被压扁拉长。
- 全屏所有元素一起大面积移动导致视觉失去锚点。

## V2 可运行原生骨架

演示由 `panel-reflow.html` 的 template 和 `panel-reflow.mjs` 的 ES module 组成。
无图片、网络字体、CDN、边框卡片或实时 ticker；所有块均为实心色。
本地 stage 固定 1920×1080，宿主负责等比适配画布。
导入 `init(root, {params, data, duration, gsap})` 后等待 `ready`。
以秒调用 `seek(t)`；时间被限制在 `[0, duration]`。
每次 seek 都从绝对时间重算几何和文本，不累计上一次状态。
`destroy()` 会 kill timeline 并清空 root；可以重复挂载。

```js
const instance = init(root, { duration: 3, gsap });
await instance.ready;
instance.seek(1.5);
instance.seek(0); // reverse seek restores the initial pose
instance.destroy();
```

### 改写入口

- HTML 中修改标题、语义标签和实心卡片内容，不改变 root 的本地坐标系。
- MJS 中的 `render(t)` 是唯一几何入口；`u=t/duration` 为局部归一化时间。
- 调整阈值与目标值时保留同一共享进度，避免数字与几何脱节。
- 所有显示值都是示意值；用于真实评测前应替换为可追溯数据。
- 数字通过 tabular-nums 锁定字宽；正文保持足够对比度。
- SVG 线仅表达路径或数据量，不作为卡片装饰边框。
- 结束姿态不持续漂浮；反向访问不产生新的 DOM 或随机数据。

### 验证

先 seek 起点、中点、终点，再倒序 seek 并重复截图比较。
检查空轨道/未激活状态完整，终态停留，无 overshoot。
浏览器真实渲染由 module-catalog 的 render-preview 命令完成。
配套回归位于 `tests/test_effects_restore_motions_b.py`。
参照 `designs/designs.md` 统一颜色、字号、可读性与实心视觉规范。
