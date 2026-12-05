# Component：process-flow（流程 / 时间线 / 状态机）

步骤、pipeline、用户旅程、发布时间线、状态流转。本文件是建议，不是规则。

## 适用场景和触发信号

- 旁白出现「第一、第二、然后、最后、步骤、链路、流程」→ 流程。
- 旁白出现「过去、现在、未来、从 X 到 Y、演进、版本、发布、时间线、历史、阶段、里程碑」→ 时间线。
- 旁白出现「状态、生命周期、重试、失败恢复、状态流转、agent loop」→ 状态机。
- 典型信息要素：step label、输入、输出、时间点、状态。

## 区域尺寸建议

- 3–5 个节点最容易读；节点再多建议分页、分时或拆 scene。
- 每个节点放得下 label + 一行 detail；节点宽度不够时减节点数，不缩字号。

## 横屏摆法

- 流程：横向节点链或纵向步骤列均可，配 connector 线；状态机可用明确的状态块 + 转移箭头。
- 时间线：横向时间轴，当前阶段高亮。

## 竖屏摆法

- 优先纵向节点链 / 路径、分页或分时；避免 3 个以上横向窄节点。
- 状态机在竖屏用纵向堆叠的状态块 + 向下的转移箭头。

## 动效候选与应避免

候选：ordered node reveal + connector draw（节点按旁白顺序出现，连线随之生长）、MotionPath follower、camera follow；状态机用 explicit state transitions、active-path progression、shared element / FLIP。

也可把数据、任务或状态本身作为持续主体：让观众追踪同一个对象如何被处理、分流、等待、重试或合并；状态机可围绕同一主体的属性与位置变化组织画面，路径和文字标注只承担辅助说明。

避免：所有节点与连线一次全亮；只有装饰粒子不表现状态变化。

## 用色

- 通用：默认节点与连线用 `--c-border` / `--c-ink2`；当前节点用 `--c-focus` / `--c-focus-tint`；失败 / 等待用真实语义 token（`--c-danger` / `--c-warning`）。
- 各主题只写和通用写法不同的地方：

| 主题 | 流程 / 时间线用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | 当前节点与主路径用 `--c-focus`；成功 / 失败只使用对应语义色小圆点；讲完节点回归中性细框与小标记，不铺紫色整框。 |
| producthunt | 发布步骤用 `--c-focus`；注册 / 上手步骤用 `--c-info`；maker 认证用 `--c-positive`；`--c-highlight` 只做节点外形点缀。 |

## 可选参考实现

以下仅是一种可运行示例；不读取或复制它，也可以按上述思路自主实现。

- `components/info/process-flow/reference/`（文档见 `components/info/process-flow/reference/flow-path.md`）：有向流程、时间线与状态机节点渐进揭示、焦点流转及 `pathLength="1"` 连线生长，支持横竖屏自动排布，可直接挂载或拷入工程改写。
