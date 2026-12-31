---
id: pop-badge
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [pop-badge, native-motion, solid-fill]
cases:
  - when: "需要清晰、克制且可复现的Small signal. Clear result.动效时"
    task: "在原生模块中以局部秒数重建每一帧"
    avoid: "持续循环、随机入场、边框堆叠或破坏阅读顺序"
    requires: []
    aliases: [pop-badge]
    sources: [a868553]
summary: "Small signal. Clear result. 离线确定性原生动效；保留原始实测节奏。"
---

# pop-badge：小徽标 / 对勾弹出

## 适用场景（结合原视频）

- **何时选用**：小尺寸标记（✓ / ✗、编号圆标、结论倍率/百分比 chip、链接徽章）需要在主体到位后给出清晰、有节奏的确认反馈。
- **原视频场景**：
  - `v1 t≈151–156`：等距节点上的绿色对勾徽标依次弹出。
  - `v2 t≈35–37`：指示牌卡片上的状态标弹出。
  - `v4 t≈180–195`：五块基础组件的编号圆标与片尾来源链接 chip 弹出。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 缩放 | `0.3 → 1`（轻微过冲 `1.05–1.10` 后回落） | 卡片轻量落定反馈可用 `1 → 1.04 → 1` |
| 透明度 | `0 → 1` | 与缩放同步 |
| 时长 | `0.20–0.35 s` | 短促利落 |
| 缓动 | `back.out(1.4)` 类轻过冲缓动 | 过冲上限 `1.15` |
| 变换原点 | 徽标几何中心（`50% 50%`） | 不可偏轴 |

## 组合与用法

- 徽标必须依附于已落位的所属卡片/行/节点，绝不早于主体出现。
- 多条勾选列表与 `effects/stagger-reveal/stagger-reveal.md` 搭配；常被 `effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 不要对大卡片、整块窗口或主标题使用弹出（大元素用 `effects/rise-fade/rise-fade.md`）。
- 过冲超过 `1.15` 会显得廉价弹跳。

## V2 可改写原生代码骨架

- 演示结构：`pop-badge.html`；逻辑：`pop-badge.mjs`。无网络依赖，无持续 ticker。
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

V2 演示采用 back.out(1.6) 的原生等价多项式；徽标 0.3→1，0.30s，轻微过冲后静稳。
