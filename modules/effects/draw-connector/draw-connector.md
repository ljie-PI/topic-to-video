---
id: draw-connector
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [draw-connector.html, draw-connector.mjs]
tags: [motion, deterministic, native, evidence]
cases:
  - when: "Make the dependency visible"
    task: "在实心无边框画面中建立清晰的时序证据"
    avoid: "循环假进度、随机运动与依赖历史状态的动画"
    requires: []
    aliases: [draw-connector]
    sources: [a868553]
summary: "Make the dependency visible；离线原生可改写模块，双向确定性 seek。"
---

# draw-connector：连线 / 折线 / 标注引线生长

## 适用场景（结合原视频）

- **何时选用**：流程图上下游连接、截图或等距插画的标注引线、折线图从左向右描绘、或编号网格向中心模型汇聚的辐射线。
- **原视频场景**：
  - `v1 t≈151–156`：等距机房设备上端点先落位，引线向外延伸后再弹出标签卡。
  - `v1 t≈200–215`：Router 批处理折线图从左向右生长。
  - `v4 t≈30–45`：智能体事件循环流程连线；`v2 t≈200` 28 个领域向 M4 汇聚线。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 时长 | 短连线 `0.3–0.5 s`；长路径/折线 `0.6–1.0 s` | SVG `stroke-dashoffset` 或 Canvas 路径裁切 |
| 缓动 | `power2.out` / ease-out | 线宽全程不变 |
| 端点顺序 | 两端节点到位 → 起点圆点先出 → 线生长 → 终点箭头/标签最后出 | 方向严格顺语义流向 |

## 组合与用法

- 若只需静态连线延伸，用本原语；若连线画完后还需信号粒/token 沿真实曲线跑动，进阶使用 `effects/path-flow/path-flow.md`。
- 多条连线配合 `designs/designs.md` 错开；常被 `designs/designs.md`、`designs/designs.md`、`designs/designs.md`、`designs/designs.md` 引用。

## 应避免

- 连线早于两端的节点出现。
- 多条无关连线同时生长导致视线散乱。

## V2 可运行原生骨架

演示由 `draw-connector.html` 的 template 和 `draw-connector.mjs` 的 ES module 组成。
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
