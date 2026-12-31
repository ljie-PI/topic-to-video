---
id: grow-bar
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [grow-bar, native-motion, solid-fill]
cases:
  - when: "需要清晰、克制且可复现的Compare at a glance.动效时"
    task: "在原生模块中以局部秒数重建每一帧"
    avoid: "持续循环、随机入场、边框堆叠或破坏阅读顺序"
    requires: []
    aliases: [grow-bar]
    sources: [a868553]
summary: "Compare at a glance. 离线确定性原生动效；保留原始实测节奏。"
---

# grow-bar：条形 / 柱形从零基线生长

## 适用场景（结合原视频）

- **何时选用**：横向对比条、柱状图、成本/耗时/显存长短对照，让观众凭视觉长度直观比较差异。
- **原视频场景**：
  - `v1 t≈227–235`：「人的注意力 / 价值」蓝条逐级台阶增长（实测单次到位仅 2–4 帧 `0.07–0.13 s`，多条间按旁白间隔 `0.4–1.0 s`）。
  - `v2 t≈200–215`：KV 显存柱状对比。
  - `v4 t≈55–65`：Opus 5 vs Opus 5.5 成本横条对比。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 时长 | `0.30–0.50 s`（快节奏卡片可用 `0.07–0.15 s`） | 横条自左向右，柱形自下向上 |
| 缓动 | `power2.out` / ease-out | 严禁 overshoot 弹跳 |
| 轨道与圆角 | 先出空轨道再生长；圆角全程不变 | 用宽度/clip 保持端头圆角 |
| 数值配合 | 生长后半段或结束时出现数值（可配 `effects/count-up/count-up.md`） | 胜出方最后用 `effects/pop-badge/pop-badge.md` 弹 ✓ |

## 组合与用法

- 柱状图多柱配合 `effects/stagger-reveal/stagger-reveal.md`（快档 `0.05–0.10 s`）；对比条两条同步生长，共享同一零基线与比例尺。
- 常被 `effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 不要用弹性过冲缓动——数据长度必须显得「量出来的」。
- 不要让数值早于柱条出现，也不要让无轨道条凭空浮现。

## V2 可改写原生代码骨架

- 演示结构：`grow-bar.html`；逻辑：`grow-bar.mjs`。无网络依赖，无持续 ticker。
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
