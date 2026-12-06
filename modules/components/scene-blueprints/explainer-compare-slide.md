# Scene Blueprint：explainer-compare-slide（讲义对比页）

将两个对象、两种状态或两套方案并排呈现，以「激活 vs 灰阶」让差异一眼可见（源自 `v1 t≈22/197`、`v2 t≈264`、`v4 t≈131/137`、`v5 t≈48.5`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：将两个方案、旧方式 vs 新方式、两种模式或优缺点清单以对称两栏并排对照，让差异一眼分清。
- 触发信号：旁白出现「传统做法是 A，而新架构改成 B」「一边……另一边……」「支持哪些、不支持哪些」。
- 不适用：比较 3 个以上对象或带多维评分指标时，改用 `components/info/comparison-matrix.md` 或 `components/info/data-table.md`；若对比的是两张真实截图/视频，改用 `components/media/comparison.md`。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `header` | 章节标签 + 页主标题（论点句） | `components/chrome/section-heading.md` |
| `main` | 左右两栏等宽对比（指标卡 / 窗口截图 / 勾选清单 / 2×2 卡片）+ 可选顶部维度 chip | `components/info/comparison-matrix.md`（方案 B/C）、`components/info/process-flow/process-flow.md`（方案 C）、`components/media/media-first.md`（方案 B） |
| `caption-bar` | 单行字幕 | `widgets/caption-bar/` |

## 结构与几何

- 两栏严格等宽等基线（间距 `40–60px`，1920 画布下每栏约 `820px`）；超过 2 对象改用 2×2 激活/灰阶卡片网格或分页。
- 差异靠激活侧（`--c-card` + `2px --c-focus` 描边 + `--c-ink`）对灰阶侧（`--c-surface` + `--c-border` + `--c-muted`）表达，不靠红绿对立。

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `rows[].at` | 是 | 每行或每栏内容揭示时刻 |
| `winnerAt` | 否 | 判定胜出/推荐侧的时刻 |
| `conclusionAt` | 否 | 底部结论 chip 出现时刻 |

## 时间演进

1. 两栏容器 `motions/rise-fade.md`（错峰 `0.1s`）→ 指标行 `motions/stagger-reveal.md`（`0.07–0.3s`）逐行揭示。
2. 判定出现时胜出侧保持 `--c-focus` + `motions/pop-badge.md` 对勾，对照侧经 `motions/dim-highlight.md`（`~0.8s`）灰阶退暗。
3. 底部结论 chip 入场并停留 `1.5–2s`。

## 应避免

- 两栏不要同等全亮；不要不同尺寸或错基线；不要一页塞超过 2 个平级对比对象。
