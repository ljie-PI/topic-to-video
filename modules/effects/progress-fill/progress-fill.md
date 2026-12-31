---
id: progress-fill
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [progress-fill.html, progress-fill.mjs]
tags: [motion, deterministic, native, evidence]
cases:
  - when: "Every point accounted for"
    task: "在实心无边框画面中建立清晰的时序证据"
    avoid: "循环假进度、随机运动与依赖历史状态的动画"
    requires: []
    aliases: [progress-fill]
    sources: [a868553]
summary: "Every point accounted for；离线原生可改写模块，双向确定性 seek。"
---

# progress-fill：进度条 / 环形填充

## 适用场景（结合原视频）

- **何时选用**：表达「占比、完成度、配额消耗（如 0.5× 闲时消耗）、章节时间进度」等以 0–100% 为上限的填充过程。
- **原视频场景**：
  - `v1 t≈229–235`：「价值」蓝条填充与注意力配额对照。
  - `v2 t≈200–215` & `v2 t≈264`：KV 显存占比条、闲时 `0.5×` 消耗条与时钟盘弧形填充。
  - `v5 t≈14–16`：artifact 卡片内部进度填充；`MM-S01–S36` 底部分段章节进度条按局部时间填充。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 时长 | `0.5–1.0 s`（底部分段进度条则由局部时间线性映射） | 必须从 `0` 开始 |
| 缓动 | `power2.out`（实时进度条用 `none` 线性） | 环形顺时针自 12 点开始 |
| 轨道 | 空轨道先完整可见，再填充前景 | 边界与终点清晰可辨 |

## 组合与用法

- 与 `designs/designs.md` 共享同一时间进度 `p` 同步推进百分比和填充宽度。
- 常被 `designs/designs.md`、`designs/designs.md` 引用。

## 应避免

- 不要把不同量纲的两条进度条放在同一视觉比例尺下误导观众。
- 严禁往返循环的假进度条。

## V2 可运行原生骨架

演示由 `progress-fill.html` 的 template 和 `progress-fill.mjs` 的 ES module 组成。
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
