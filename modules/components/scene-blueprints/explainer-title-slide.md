# Scene Blueprint：explainer-title-slide（讲义封面 / 主视觉标题页）

全片第一页：只放来源眉标、主标题与一句副标题，其余留白（源自 `v1 t=0–5.9`、`v4 t=0–4.4`、`v5 t=0–7.2`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：视频或大型专题的最开场（第 1 场），需要在 3–7 s 内只建立「讲什么主题、来自哪里、核心主张是什么」而不堆砌正文。
- 触发信号：旁白是总起开篇、抛出一句话核心命题或引出产品/论文来源，且暂无具体机制或数据细节需要同步展开。
- 不适用：开场即直接展示强冲击演示录屏、型号主视觉动画或具体数据结论时，改用 `release-model-hero`、`benchmark-review-cover` 或 `components/media/video-first.md`。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `ground` | 主主题底色 + 纹理（网格 / 渐变 / 纯色） | 任意 `designs/<主题>` |
| `main` | 眉标 + 主标题 + 副标题（+ 可选低对比插画 / `logo-lockup` / 平台 chip） | `components/chrome/section-heading.md`（方案 C）、`components/media/logo-lockup.md`、`components/info/product-card.md`（方案 B） |
| `caption-bar` | 单行字幕 | `widgets/caption-bar/` 或 `components/chrome/caption-and-progress.md` |

## 实测结构与几何（1920×1080）

- 封面标题直接放在 `main` 上半部（左边界 `x=108–112`，`y 130–560`），不挤进常规页眉区。
- 主标题 `72–110px`（`v4` 7 字实测约 `110px`；`v1/v5` 可跨两行 `72–96px`），副标题紧接其下；右侧可放一个低对比线条插画或 logo 框，不抢标题。

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `titleAt` | 是 | 主标题出现时刻 |
| `subtitleAt` | 否 | 副标题出现时刻 |
| `chipAt` | 否 | 平台 chip 或右侧标识出现时刻 |

## 时间演进

1. 眉标 `motions/rise-fade.md`（`0.2–0.3s`）→ 主标题上移 `40–60px` 强 `ease-out` 入场（`0.2–0.4s`）→ 副标题晚 1–2 帧紧随；如有强调下划线用 `motions/draw-connector.md` 生长。
2. 右侧低对比插画淡入（不位移）；平台 chip 用 `motions/stagger-reveal.md` 入场。
3. 停留 `3–8s` 后交给第一页：标题文案改变用 `transitions/crossfade/`（`~0.5s`），文案相同缩入页眉用 `transitions/title-morph/`（`0.5s`）。

## 应避免

- 封面不放数据图表或长段文字；同时动效元素不超过 3 组；插画不夺主标题对比度。
