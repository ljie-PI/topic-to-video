# Scene Blueprint：benchmark-review-cover（前端评测封面）

建立系列评测的对象、任务范围与统一编辑视觉，并预告后续章节（源自 `QW S01`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：多任务评测、横向实测或系列打分视频的封面，需要一口气交代被测对象、评测维度与章节预告。
- 触发信号：旁白开篇说明「今天用 N 个真实前端/工程测试题来测一下某模型，看看表现如何」。
- 不适用：单主题技术原理讲解开场用 `explainer-title-slide` 或 `release-model-hero`。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `main` | 左：项目标识 + 衬线/编辑风大标题 + 一句评测范围；右：可选固定种子聚形主视觉；下：短章节线索卡 | `components/media/logo-lockup.md`、`components/chrome/section-heading.md` |
| `caption-bar` | 字幕条（可选） | `widgets/caption-bar/` |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `titleAt` | 是 | 项目标题与评测范围入场时刻 |
| `chaptersAt` | 否 | 底部章节预览卡依次亮相时刻 |

## 时间演进

1. `titleAt` 标题与标识稳态入场；若有颗粒/点阵标志，用固定种子经 `motions/ambient-formation.md` 在 `1.5–3s` 内聚形后完全停稳。
2. 底部章节小卡依次出现，预告第一段演示并可通过 `transitions/chapter-card/` 衔接进入首章。

## 应避免

- 封面不剧透最终评分或详细结论；颗粒不得使用随机帧抖动或无限运动；纸面编辑风是可选 design 而非强制绑定。
