# Scene Blueprint：release-application-showcase（真实应用与交付展示）

以真实视频/网页/文档堆/地图轨迹或硬件验证作为主证据，不重画假界面冒充实测（源自 `MM S13/S17/S21`、`GLM S18/S21`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：用真实录屏、网页、长文档堆、地图轨迹或硬件实拍作为主证据，验证模型或产品的实际交付效果。
- 触发信号：旁白转向「实际跑起来怎么样」「看几个真实案例」「在长文档/地图/端侧设备上实测」。
- 不适用：缺真实素材时严禁伪造界面，改用 `components/media/illustration-scene.md` 或 `components/info/` 机制图如实说明原理。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `main` | 真实片段蒙太奇 / 浏览器框演示 / 扇形文档堆 / 地图+高程曲线 + 验证结论条 | `components/media/video-first.md`（方案 B）、`components/media/media-first.md`（方案 C）、`components/media/document-stack.md`、`components/media/detail-callout/detail-callout.md`（方案 B） |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `clips[].at` | 是 | 各真实案例切入展示的时刻 |
| `verificationAt` | 否 | 真实验证结果（零错误 / 逐比特一致 / 中位误差）与测量范围出现时刻 |

## 时间演进

1. 按 `clips[].at` 顺次展示真实素材，严格保原比例且可确定性 seek；多份交付文档先 `motions/paper-fanout.md` 展开再连线关联。
2. `verificationAt` 给出验证结果与适用限制，停稳可读。

## 应避免

- 不对真实素材加无意义缩放/旋转/粒子干扰画质判断；不用示意图冒充实测；不隐藏影响结论的前提与限制。
