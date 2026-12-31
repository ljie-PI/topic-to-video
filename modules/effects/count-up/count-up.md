---
id: count-up
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [count-up, native-motion, solid-fill]
cases:
  - when: "需要清晰、克制且可复现的Progress you can measure.动效时"
    task: "在原生模块中以局部秒数重建每一帧"
    avoid: "持续循环、随机入场、边框堆叠或破坏阅读顺序"
    requires: []
    aliases: [count-up]
    sources: [a868553]
summary: "Progress you can measure. 离线确定性原生动效；保留原始实测节奏。"
---

# count-up：数字从 0 到目标值计数

## 适用场景（结合原视频）

- **何时选用**：当数字的「规模增长、倍率跃迁、成本下降幅度」本身就是核心信息，需要用快速滚动强化量级感时使用。
- **原视频场景**：
  - `v2 t≈6–12`：`2.74T` 总参数、`66B` 激活参数、`1M` 上下文 KPI 卡片计数。
  - `v1 t≈210–225`：批处理决策耗时数值变化（`6.4 s → 1.6 s`）。
  - `v4 t≈55–65`（成本低 `78%`）与 `v5 t≈120–130`（`1,589` 核心指标）。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 时长 | `0.6–1.2 s`（上限 `1.5 s`） | 数值越大可略长，但不拖戏 |
| 缓动 | `power2.out` / ease-out | 起步快、临近目标减速便于读数 |
| 格式锁定 | 小数位与千分位全程固定（如 `2.74`、`1,589`） | 用 `tabular-nums` 固定字符宽防抖动 |
| 单位对齐 | 与数字基线锁定 | 不随数字跳动 |
| 落定反馈 | 可选 `scale 1 → 1.04 → 1`（`0.14 s × 2`） | 结束后停留 `≥ 1.5 s` |

## 组合与用法

- 搭配 `effects/effects.md` 或 `effects/grow-bar/grow-bar.md` 同步驱动进度与数字；多维基准同步构建可参见 `effects/effects.md`。
- 常被 `effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 不要对没有量级增长语义的普通编号或年份做无意义滚动。
- 落定后严禁循环缩放或呼吸闪烁。

## V2 可改写原生代码骨架

- 演示结构：`count-up.html`；逻辑：`count-up.mjs`。无网络依赖，无持续 ticker。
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

`data.target` 可改目标数（默认 1,589）；数字与单位基线锁定，固定数字容器防横向跳动。
