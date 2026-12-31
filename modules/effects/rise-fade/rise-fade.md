---
id: rise-fade
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [rise-fade, native-motion, solid-fill]
cases:
  - when: "需要清晰、克制且可复现的Make the next move.动效时"
    task: "在原生模块中以局部秒数重建每一帧"
    avoid: "持续循环、随机入场、边框堆叠或破坏阅读顺序"
    requires: []
    aliases: [rise-fade]
    sources: [a868553]
summary: "Make the next move. 离线确定性原生动效；保留原始实测节奏。"
---

# rise-fade：上移 + 淡入

## 适用场景（结合原视频）

- **何时选用**：标题块、信息卡片、指标卡、窗口外框、来源卡等元素的标准干脆入场，需要「立刻落位且不拖沓」时使用。
- **原视频场景**：
  - `v1 t=4.8–5.2`：Super-agent 封面标题顶边 `y 322 → 262`（上移 `60 px`，约 `0.4 s` 完成）。
  - `v4 t=3.9–4.1`：Claude 常驻智能体页眉/标题顶边 `y 176 → 136 → 132`（上移 `44 px`，前 2 帧完成 90% 位移，约 `0.2 s` 落定）。
  - `v5 t=0.0–1.2`：桌面应用封面轻量标题上移 `14 px`（`y 146 → 132`）。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 位移 | 向上 `40–60 px`（轻量补充元素 `14–20 px`） | 方向固定自下而上 |
| 透明度 | `0 → 1` | 与位移同步 |
| 时长 | `0.20–0.40 s` | 短促干脆 |
| 缓动 | 强 ease-out（`cubic-bezier(0.16, 1, 0.3, 1)` 或 `power3.out`） | 前 2 帧完成大部分位移 |
| 缩放 | 无 | 不要同时做缩放或旋转 |

## 组合与用法

- 同组多元素搭配 `effects/stagger-reveal/stagger-reveal.md`（快档 `0.05–0.10 s` 错峰）。
- 副标题或补充说明与主标题同步或仅晚 1–2 帧，不要明显拖后。
- 常被 `effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 不要从上方落下（方向固定向上）。
- 不要叠加缩放、旋转或弹跳回弹。
- 位移不要超过 `80 px`，否则元素显得「飞入」而非落位。

## V2 可改写原生代码骨架

- 演示结构：`rise-fade.html`；逻辑：`rise-fade.mjs`。无网络依赖，无持续 ticker。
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
