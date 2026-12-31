---
id: focus-pulse
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [focus-pulse, native-motion, solid-fill]
cases:
  - when: "需要清晰、克制且可复现的Arrival, acknowledged.动效时"
    task: "在原生模块中以局部秒数重建每一帧"
    avoid: "持续循环、随机入场、边框堆叠或破坏阅读顺序"
    requires: []
    aliases: [focus-pulse]
    sources: [a868553]
summary: "Arrival, acknowledged. 离线确定性原生动效；保留原始实测节奏。"
---

# focus-pulse：单次焦点到达扩散反馈

## 适用场景（结合原视频）

- **何时选用**：当一条信号抵达路径终点、某个验证节点通过、或一个关键结论点在图表上定位完成时，给出克制的单次视觉确认。
- **原视频场景**：
  - `GLM-S13 (99–117 s)`：1B→4B→30B→750B 逐级验证节点到达时的一次性焦点扩散。
  - `MM-S05 / S20 / S35`：吞吐坐标关键点定位、节点验证通过与路线关键点的一次性外圈扩散。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `duration` | `0.30–0.70 s`（默认 `0.45 s`） | 仅播放 1 次 |
| `fromScale` → `toScale` | `1 → 1.8`（仅外圈细环） | 主体保持稳定或极微缩放 |
| 外圈透明度 | `0.6 → 0` | 随扩散淡出消失 |
| `ease` | `power2.out` | 外扩减速 |

## 组合与用法

- 常紧接 `effects/effects.md` 或 `effects/effects.md` 终点触发；验证成功后转为静态对勾，不反复闪烁。
- 多个关键点须按语义错峰，不可全屏齐闪。

## 应避免

- 严禁把所有卡片、标题做成持续呼吸或循环光圈。
- 外圈尺寸不要大到遮盖邻近数字与标签。

## V2 可改写原生代码骨架

- 演示结构：`focus-pulse.html`；逻辑：`focus-pulse.mjs`。无网络依赖，无持续 ticker。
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
