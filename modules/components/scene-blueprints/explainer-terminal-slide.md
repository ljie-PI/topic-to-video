# Scene Blueprint：explainer-terminal-slide（讲义终端 / 代码页）

展示命令输出、配置片段或运行状态，按旁白逐行输出并高亮关键行（源自 `v1 t≈160–175`、`v2 t≈100–110`、`v3 t≈55/85–100`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：需要展示命令行执行、配置文件、代码片段、日志流或目录树，并让观众跟读关键 1–3 行。
- 触发信号：旁白逐行念出命令、参数、配置项、报错/输出状态或仓库结构。
- 不适用：有清晰可运行的真实应用录屏时优先走 `components/media/video-first.md` 或 `benchmark-demo-run`，不要用假终端重画。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `header` | 章节标签 + 页主标题（论点句） | `components/chrome/section-heading.md` |
| `main` | 终端/代码容器（可套窗口或复古显示器外框，可左图右码并排） | `components/info/code-terminal.md`（方案 B）、`components/media/media-first.md`（方案 B） |
| `caption-bar` | 单行字幕 | `widgets/caption-bar/` |

## 结构与几何

- 深色代码/终端容器圆角 `12–14px`，内边距 `24–32px`，等宽字 `24–26px`、行高 `1.5`，单屏 `6–12` 行，底部可带 `20–22px` 单行状态条。
- 并排变体（`v3 t≈55`）：左侧带标题栏的流程图窗口 + 右侧 CSS/配置代码块 + 中间 `2px --c-focus` 连线。

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `lines[].at` | 是 | 每行输出出现时刻 |
| `highlightAt[]` | 否 | 关键行高亮或状态标记时刻 |

## 时间演进

1. 容器 `motions/rise-fade.md`（`0.3s`）→ 按旁白逐行 `motions/type-on.md`（每行 `0.15–0.4s`，≤ `0.5s`）。
2. 关键行用左侧 `4px --c-focus` 色条高亮、其余 `motions/dim-highlight.md` 退暗；结果行尾 `motions/pop-badge.md` 挂 `✓ / ✗`；必要时局部 `scale 1.0→1.15` 停留 `1.5s` 后复原。

## 应避免

- 完整日志不要一次吐出；浅底页中代码块仍用深容器区分正文；不要做语法高亮之外的花哨装饰。
