---
id: metric-build
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [metric-build.html, metric-build.mjs]
tags: [motion, deterministic, native, evidence]
cases:
  - when: "One progress. Every measure."
    task: "在实心无边框画面中建立清晰的时序证据"
    avoid: "循环假进度、随机运动与依赖历史状态的动画"
    requires: []
    aliases: [metric-build]
    sources: [a868553]
summary: "One progress. Every measure.；离线原生可改写模块，双向确定性 seek。"
---

# metric-build：多维指标与图表同步构建

## 适用场景（结合原视频）

- **何时选用**：评测分数、吞吐折线/面积、闲时/高峰双仪表、共享零点对照条等需要「数字读数 + 几何图形 + 指针/面积」严格同步到达的证据型画面。
- **原视频场景**：
  - `GLM-S14 / S15 / S16`：基准表提升大数、输出长度 `-10%～-14%` 横条、闲时/高峰双仪表指针与弧长同步到位。
  - `MM-S04–S12 / S15 / S18 / S26 / S28 / S33`：昇腾 vs GB300 吞吐点、OSWorld 面积阶梯、DesignArena 差值、Frontier Finance 横条与高程误差曲线。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `fromValue` / `toValue` | `0` / 必填 | 真实目标数值 |
| `at` | 必填 | 开始局部秒（对齐旁白） |
| `duration` | `0.6–1.4 s`（默认 `0.9 s`） | 折线/多阶面积可略长 |
| `ease` | `power2.out`（连续曲线用 `none`） | 数值与几何共用同一 eased 进度 `p` |
| `displayValue` | 可选 | 最终格式化字符串 |
| `tabularNums` | 必填（CSS `font-variant-numeric: tabular-nums`） | 锁定等宽数字与小数/千分位格式，防止构建过程中字符横向抖动 |

## 时间规格与用法

- 统一驱动：`current = from + (to - from) * eased(p)`，数字、柱长、裁切面积、仪表弧长与指针角度全部读取同一个 `current`，绝不脱节。
- 到达终点后切为精确 `displayValue` 并至少停稳 `0.5 s`；多系列按讲解顺序依次构建，不一次性全亮。
- 常被 `designs/designs.md`、`designs/designs.md`、`designs/designs.md`、`designs/designs.md`、`designs/designs.md` 引用。

## 应避免

- 数字与图形使用不同缓动或不同起止时间。
- 柱条或指针超调回弹伪造更高的数值峰值。

## V2 可运行原生骨架

演示由 `metric-build.html` 的 template 和 `metric-build.mjs` 的 ES module 组成。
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
