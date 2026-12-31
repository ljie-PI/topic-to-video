---
id: stagger-reveal
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [stagger-reveal, native-motion, solid-fill]
cases:
  - when: "需要清晰、克制且可复现的One idea. In order.动效时"
    task: "在原生模块中以局部秒数重建每一帧"
    avoid: "持续循环、随机入场、边框堆叠或破坏阅读顺序"
    requires: []
    aliases: [stagger-reveal]
    sources: [a868553]
summary: "One idea. In order. 离线确定性原生动效；保留原始实测节奏。"
---

# stagger-reveal：同级元素有序错峰入场

合并原 `rednote/stagger`（快节奏讲义错峰）与 `bilibili/staggered-reveal`（叙事节奏逐项落位），提供两档可直接选用的节奏方案。

## 适用场景（结合原视频）

- **何时选用**：卡片网格、要点列表、勾选表、多列定价、步骤条、柱状图多柱或历史节点按阅读/旁白顺序依次登场。
- **原视频场景**：
  - **快档（rednote）**：`v2 t=34.9–37.0` 指示牌三张引擎卡（Chromium / WebKit / V8）逐帧间隔仅 2 帧（`≈0.07 s`）；`v4 t≈180–195` 五块基础组件与 `v2 t≈180–190` 28 领域网格快速扫入。
  - **叙事档（bilibili）**：`GLM-S01 / S03 / S05 / S07 / S13 / S22 / S24` 任务卡、历史阶段、入口清单；`MM-S01 / S04 / S30 / S33 / S36` 能力要点与三列定价按旁白顺序逐项揭示。

## 双节奏参数方案

| 参数 | 方案 A：快节奏错峰（rednote 实测） | 方案 B：叙事逐项揭示（bilibili 实测） |
| --- | --- | --- |
| 单项时长 | `0.20–0.35 s` | `0.35–0.50 s`（纯数字/价格可减为 `0.20–0.35 s` 淡入） |
| 项间间隔 | `0.05–0.10 s`（逐项讲解可用 `0.15–0.30 s`） | `0.08–0.20 s` 或绑定显式旁白 `at`（前一项完成 50–70% 时启动下一项） |
| 初始位移 | 搭配 `effects/rise-fade/rise-fade.md` / `effects/pop-badge/pop-badge.md` / `effects/grow-bar/grow-bar.md` | `y + 12 px`、`opacity 0 → 1`（数字项可设 `offsetY: 0`） |
| 缓动 | 强 ease-out | `power2.out` |
| 停顿与上限 | 单批总错峰 ≤ `1.5 s`，超时改分批 | 最后一项后停留 `≥ 0.6 s` |

## 组合与用法

- 严格按阅读顺序（左→右、上→下）或旁白提及顺序排列，禁止随机顺序。
- 若第一项位于场景起点 `at = 0`，允许初始即处于可见终态，避免片头空闪。
- 已出现项不再重复入场；后续焦点切换交给 `effects/dim-highlight/dim-highlight.md` 或 `effects/effects.md`。
- 常被 `effects/effects.md`、`effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 所有项共用同一 `at` 形成整屏一次性闪现。
- 同一组内混用多种完全不同的入场动作。
- 总错峰时间过长（>1.5 s）让观众干等。

## V2 可改写原生代码骨架

- 演示结构：`stagger-reveal.html`；逻辑：`stagger-reveal.mjs`。无网络依赖，无持续 ticker。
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

`params.pace: "fast"` 为 0.06s 快档，默认叙事档为 0.18s。
