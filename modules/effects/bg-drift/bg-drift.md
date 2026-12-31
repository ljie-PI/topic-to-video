---
id: bg-drift
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [bg-drift, native-motion, solid-fill]
cases:
  - when: "需要清晰、克制且可复现的Room to think.动效时"
    task: "在原生模块中以局部秒数重建每一帧"
    avoid: "持续循环、随机入场、边框堆叠或破坏阅读顺序"
    requires: []
    aliases: [bg-drift]
    sources: [a868553]
summary: "Room to think. 离线确定性原生动效；保留原始实测节奏。"
---

# bg-drift：渐变主题底层羽化色块极慢漂移

## 适用场景（结合原视频）

- **何时选用**：在带渐变底的柔和换底主题（`pastel-chapter`）下，给大留白页面提供极克制的底层光影呼吸感，而不干扰前景文字阅读。
- **原视频场景**：
  - `v2 t≈30–40`：背景角落平均色随场景与色团缓慢变化（`(85,40,54) → (187,79,98) → (39,24,49)`）。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 周期 | `8–15 s` 走完一个有限往返 | 用局部时间正弦/线性函数驱动，禁 `repeat: -1` |
| 位移幅度 | `100–300 px`（速度 `≤ 40 px/s`） | 极慢，绝不抢焦点 |
| 羽化 | 高斯模糊 `≥ 120 px` | 不可出现硬边色块 |
| 不透明度 | 恒定不变 | 不要同时做亮度/透明度闪烁 |

## 组合与用法

- 严格限定在 `ground` 层，仅用于渐变/光斑主题；前景任何文字区域对比度不得被飘过的色块破坏。
- 常被 `effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 禁止在纯色纸本主题（如 `default`、`editorial-paper`）或细网格主题（如 `blueprint-grid`）上叠加色块漂移。
- 色块移动速度超过 `40 px/s` 会严重干扰字幕与数据阅读。

## V2 可改写原生代码骨架

- 演示结构：`bg-drift.html`；逻辑：`bg-drift.mjs`。无网络依赖，无持续 ticker。
- 通过 `init(root, {params, data, duration, gsap})` 挂载，返回 `ready`、`seek(t)`、`destroy()`。
- 舞台原始尺寸 1920×1080，按容器等比缩放；实心面板、无装饰描边。
- 修改 HTML 中的原生文本、颜色及布局即可改写；动画参数在 seek 中集中计算。
- `seek(t)` 使用绝对局部秒数，不累计前帧状态；支持乱序与反向定位。
- 标签与主文字保持高对比；有限反馈完成后保持静稳。
- 主题约定参见 `designs/designs.md`；其他组合见 `effects/effects.md`。

```js
const instance = init(root, {duration: 3, params: {}, data: {}, gsap});
await instance.ready;
instance.seek(0.7); // 相同秒数得到相同画面
instance.seek(0);   // 可逆定位
instance.destroy();
```

`finiteWave` 来自共享 deterministic.mjs；12/15 秒有限周期，65/55px 分量最大合速度约 40px/s 以下，羽化 125px，恒定透明度。
