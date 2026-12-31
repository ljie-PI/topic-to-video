---
id: dim-highlight
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [deterministic.mjs]
tags: [dim-highlight, native-motion, solid-fill]
cases:
  - when: "需要清晰、克制且可复现的Keep the whole picture.动效时"
    task: "在原生模块中以局部秒数重建每一帧"
    avoid: "持续循环、随机入场、边框堆叠或破坏阅读顺序"
    requires: []
    aliases: [dim-highlight]
    sources: [a868553]
summary: "Keep the whole picture. 离线确定性原生动效；保留原始实测节奏。"
---

# dim-highlight：同位灰阶 ↔ 强调态聚焦

## 适用场景（结合原视频）

- **何时选用**：同屏展示 3–6 张卡片、多行清单、多步骤标签或图表多系列，需要把观众视线从一项切到下一项，同时保留整体空间布局不跳动。
- **原视频场景**：
  - `v1 t=4.47–5.33`：四张能力卡从彩色退回灰阶（区域平均饱和度实测 `4.2 → 0.1`，耗时 `0.85 s`，位置完全不变）。
  - `v1 t≈229–235`：「被要求/团队写好规则 → 才行动」与「需要人决定/有结果 → 才开口」左右灰阶↔强调切换。
  - `v4 t≈131 / 137 / 180–195`：双窗口与四类记忆卡、五块基础组件逐一轮询聚焦。

## 三态与参数

| 参数 / 状态 | 规范 | 说明 |
| --- | --- | --- |
| 时长 / 缓动 | `0.60–0.90 s`（实测 `0.85 s`），`power2.inOut` 或近线性 | 位置、尺寸全程不变，只改实心底色与文字色（V2 不使用描边） |
| 强调态（当前） | 底 `--c-focus-tint`、无描边、文字 `--c-ink`、图标 `--c-focus` | 同一时刻仅 1 组处于强调态 |
| 灰阶态（未讲） | 底 `--c-card`、无描边、文字 `--c-ink2` | 不得淡到不可读（勿用 `--c-border` 当文字色） |
| 已讲过态（可选） | 底 `--c-card`、无描边、文字 `--c-ink2`，另加 `--c-done` 小对勾或圆点 | 与灰阶态靠 `--c-done` 标记区分「讲过」与「待讲」 |

只使用 [`designs/designs.md`](../../designs/designs.md) 的共享主题变量名（现存注册主题共用同一套 30 个 token），不要自造 `--c-accent` / `--c-panel` / `--c-rule` / `--c-ink-2` 之类未注册的名字——生成的 CSS 会拿不到值，背景、描边和高亮会整体失效。灰阶态与已讲过态的正文一律用 `--c-ink2`：`--c-muted` 只用于 34px 以上的弱化数字或装饰，不承载正文。

## 组合与用法

- 卡片内补充细节（如进度条、勾选徽标）必须在卡片进入强调态之后再出现。
- 若只需更紧凑的工程节点焦点过渡（`0.25–0.45 s`）或窗口覆盖聚焦，参见 `effects/effects.md`。
- 常被 `effects/effects.md`、`effects/effects.md`、`effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 切换焦点时顺带放大或位移卡片。
- 让两组卡片同时处于满饱和强调态。

## V2 可改写原生代码骨架

- 演示结构：`dim-highlight.html`；逻辑：`dim-highlight.mjs`。无网络依赖，无持续 ticker。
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
