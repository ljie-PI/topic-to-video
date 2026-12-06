# Scene Blueprint：release-model-hero（模型发布主视觉）

用一句话说清发布对象与最重要差异，配一个代表真实架构或产品的动态主视觉（源自 `GLM S01`、`MM S01`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：模型、框架或重磅技术的正式发布开场，用超大名称 + 一句话差异 + 单次代表性动态主视觉建立第一印象。
- 触发信号：旁白在开篇直接宣告新模型/新版本名称，并点出它最核心的架构亮点或性能突破。
- 不适用：非发布类、偏概念科普或方法论讲义的开场，用 `explainer-title-slide` 更克制。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `main` | 左：品牌短标签 + 超大型号 + 一句差异；右：芯片/层叠模型/颗粒主视觉；底：一条可用性说明 | `components/media/logo-lockup.md`、`components/info/mechanism-loop.md`、`components/info/product-card.md` |
| `caption-bar` | 字幕条（可选） | `widgets/caption-bar/` |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `nameAt` | 是 | 型号从短遮罩揭示时刻 |
| `claimAt` | 是 | 一句核心差异出现时刻 |
| `availabilityAt` | 否 | 底部 API/权重等可用性逐项落位时刻 |

## 时间演进

1. `nameAt`：型号经 `motions/rise-fade.md` 遮罩揭示落位，右侧主视觉低亮现身。
2. `nameAt + 0.3s … + 1.2s`：主视觉做**一次**有语义的机制演示（循环/路由/固定种子 `motions/ambient-formation.md` 聚形），随后停稳。
3. `claimAt`：差异句入场、关键词着 `--c-focus`；底部可用性轻淡入后完全静止，不循环播放片头。

## 应避免

- 封面不堆基准数字；右侧不做与内容无关的长期漂浮粒子；不将来源视频中的具体品牌/型号当作默认值。
