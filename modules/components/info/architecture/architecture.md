# Component：architecture（架构图 / 关系图）

系统结构、模块分层、技术栈、依赖关系、生态网络。本文件是建议，不是规则。

## 适用场景和触发信号

- 旁白解释「系统、模块、层、pipeline、输入输出、组件」→ 架构图。
- 旁白解释「关系、依赖、生态、传播、连接、谁影响谁」→ 关系 / 网络图。
- 典型信息要素：模块、层、数据流、节点、边。

## 区域尺寸建议

- 模块数以能放得下 label + 一句话为准；超过一屏的图建议 focus window 或拆 scene。
- 分层架构用 grouped columns 或 layered bands；关系图只画与旁白相关的子图，不画 dense full graph。

## 横屏摆法

- grouped columns、layered bands、readable clusters：按层或按组排布，关键路径用强调色。
- 讲到哪一层 / 哪个模块时高亮，其余降视觉权重。

## 竖屏摆法

- 模块层级、focus window 或 primary path；避免 dense full graph 和横向多列。
- 一次只展开一条主路径，其余模块收起到相邻层级。

## 动效候选与应避免

候选：layer assemble（逐层拼合）、primary-path reveal（关键路径生长）、depth scatter、camera journey、rack focus。

也可围绕一次请求、任务或数据对象的生命周期组织画面，让层级和模块在它经过时提供上下文；局部剖析可保持同一空间，逐步展开内部结构，再返回全局观察影响。

避免：dense full diagram 统一 scale pop；全节点同速漂浮或呼吸；装饰性连线生长不对应真实依赖。

## 用色

- 通用：中性模块用 `--c-surface` / `--c-border`；关键路径用 `--c-focus`；状态节点才用语义色。
- 各主题只写和通用写法不同的地方：

| 主题 | 架构图用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | 普通依赖线用 `--c-ink2`，当前主路径用 `--c-focus`；完成节点回归中性，风险只用局部标记或单根 `--c-danger` 细线。 |
| producthunt | 产品 / CTA 节点用 `--c-focus`；用户 / 注册节点用 `--c-info`；maker / 合作方节点用 `--c-positive`。 |

## 可选参考实现

以下仅是一种可运行示例；不读取或复制它，也可以按上述思路自主实现。

- `components/info/architecture/reference/`（文档见 `components/info/architecture/reference/topology-graph.md`）：分层系统架构与依赖拓扑图，含可选印刷底纹、按真实连线绘制的端口、`pathLength="1"` 贝塞尔信号连线与 `focusSequence` 平滑局部焦点切换。
