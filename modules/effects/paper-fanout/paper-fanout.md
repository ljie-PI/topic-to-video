---
id: paper-fanout
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [paper-fanout.html, paper-fanout.mjs]
tags: [motion, deterministic, native, evidence]
cases:
  - when: "From a stack to connected evidence"
    task: "在实心无边框画面中建立清晰的时序证据"
    avoid: "循环假进度、随机运动与依赖历史状态的动画"
    requires: []
    aliases: [paper-fanout]
    sources: [a868553]
summary: "From a stack to connected evidence；离线原生可改写模块，双向确定性 seek。"
---

# paper-fanout：多页文档纸堆扇形展开

## 适用场景（结合原视频）

- **何时选用**：展示多份财务报表、多张 Excel 工作表、论文多页或数据室交付物，需要将「一叠厚文档」直观展开为 3–5 页可关联读数的视图。
- **原视频场景**：
  - `MM-S14 / S15 / S16 (127–156 s)`：三份财务报表与 25 张工作表从纸堆展开为轻旋转横排，停稳后拉出跨页公式关联线并亮出 `3,846` / `20,815` 公式零错误结论。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `pages` | `3–5` 页 | 每页显式目标 `x / y / rotation / zIndex` |
| `duration` | `0.45–0.80 s`（默认 `0.65 s`） | 从近重叠纸堆展开到目标位 |
| `spread` | 页间留 `20–40 px` 可读间距 | 侧页先露出，关键页最后居前 |
| `rotation` | 最终残余旋转 `≤ 4°` | 克制纸张质感，不杂乱 |
| `ease` | `power3.out` | 展开收尾稳住 |

## 组合与用法

- **停稳后再连线**：跨页指标连线（`effects/draw-connector/draw-connector.md` 或 `effects/path-flow/path-flow.md`）必须在纸页完全停稳后才开始绘制，避免连线追随移动页面产生抖动。
- 反向 seek 时必须严格退回原堆叠层级与角度。
- 常被 `designs/designs.md` 引用。

## 应避免

- 纸页从屏幕外高速乱飞或大角度随机旋转。
- 展开结束后让纸页持续漂浮晃动。

## V2 可运行原生骨架

演示由 `paper-fanout.html` 的 template 和 `paper-fanout.mjs` 的 ES module 组成。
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
