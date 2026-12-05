# Components：场景表达库

components 是**文档优先、代码可选**的场景表达库，统一提供媒体呈现、信息结构、空间组织与时间演进思路。采用条件与借用记录见 [composition 基础指令第四部分](../../references/delegation/composition/base-instructions.md#四内容演绎与模板选择)。

默认先理解旁白中的主体、关系、变化与因果，再决定是否需要查阅某个 component。Component 的主文档提供多种可能性，不规定唯一画面；`reference/` 下如有代码，也只是可运行的一种实现，不是采用该 component 的必要条件，更不是全片默认模板。

每份主文档通常包含：适用场景和触发信号 / 区域尺寸建议 / 横屏摆法 / 竖屏摆法 / 动效候选与应避免 / 用色 / 可选参考实现。转场仍按场景交接需要查阅 `transitions/transitions.md`。

## 媒体呈现（media/）

素材是画面主角时的摆法：

| component | 文档 | 一句话 |
| --- | --- | --- |
| media-first | `components/media/media-first.md` | 单张主图是核心证据，文字少量辅助且不覆盖在素材上 |
| video-first | `components/media/video-first.md` | 视频 clip 是主证据，文字只留短解释 |
| viewport-reveal | `components/media/viewport-reveal.md` | 极端比例素材用移动视口沿长轴展示 |
| band | `components/media/band.md` | 超宽素材以足够高的信息横带呈现 |
| detail-callout | `components/media/detail-callout/detail-callout.md` | 保留素材全貌，局部窗口 + 外置标注 |
| comparison | `components/media/comparison.md` | 两个及以上素材同屏或分时对比 |
| continuation | `components/media/continuation.md` | 同一张技术图深入拆解时的无过场连续镜头与分区 zoom |

## 信息形态（info/）

没有真实主素材、使用 **`SVG`、`Canvas 2D`、`Three.js`** 处理非图片/视频元素来演绎 `content_plan` 时的信息结构参考（借用版式骨架时仍须把对象、关系或分步变化做成遵循 `designs` 规范的生动动画，不得退化成静态纯排版卡片；涉及真实素材控制时使用 `GSAP` 动画特效）：

| component | 文档 | 适用信息形态 |
| --- | --- | --- |
| leaderboard | `components/info/leaderboard.md` | 排名榜单（Top N / 周榜） |
| product-card | `components/info/product-card.md` | 产品 / 项目 / 论文身份卡、章节标题卡 |
| big-number | `components/info/big-number.md` | 单点冲击性核心数字 |
| data-table | `components/info/data-table.md` | 结构化多行多列表格 |
| chart | `components/info/chart/chart.md` | 趋势、分布、占比与数值对比图 |
| process-flow | `components/info/process-flow/process-flow.md` | 步骤流程、时间线、状态机 |
| architecture | `components/info/architecture/architecture.md` | 分层系统架构图、依赖关系网络 |
| list-grid | `components/info/list-grid.md` | 并列列表、功能网格、多指标数据条 |
| comparison-matrix | `components/info/comparison-matrix.md` | 多维对比矩阵、单主体优缺点 |
| code-terminal | `components/info/code-terminal.md` | 代码块、终端输出、目录文件树 |
| callout-quote | `components/info/callout-quote.md` | 要点警示标注、原文引述、术语定义、问答 |

## 决定参考后怎么查

1. 带着已经构思的画面或具体问题，从 `media/` 或 `info/` 定位主文档，只读匹配的条目。
2. 用「适用场景和触发信号」核对适用性；摆法与动效候选都可局部借用、组合或改写，坐标仍以所选 layout 的区域表（`layouts/`）为准。
3. 只有准备复用现成实现时，才继续读对应 `reference/<名>.md`，核对参数、数据形状、时间行为与适用边界；没有参考实现不妨碍完成场景。
4. 「用色」里的分主题写法覆盖在主题 token 之上；没有特殊覆盖时全部颜色只用主题 token（`designs/designs.md`）。

## 可选参考实现

| 参考实现 | 所属主文档 | 一种可运行的表达方式 |
| --- | --- | --- |
| `flow-path` | `components/info/process-flow/process-flow.md` | 有向节点渐进揭示、焦点流转与连线生长 |
| `topology-graph` | `components/info/architecture/architecture.md` | 分层模块、依赖连线与局部焦点切换 |
| `chart-build` | `components/info/chart/chart.md`、`components/info/big-number.md` | 柱状、折线面积与单点指标构建 |
| `focus-callout` | `components/media/detail-callout/detail-callout.md` | 素材局部推拉与外置引线标注 |

复用某个实现时，将其 `.html`、`.mjs`、对应 reference 文档要求的资源，以及 `components/shared/` 中被 import 的工具复制到工程 `composition/compositions/`，工程内保持平铺文件名。也可以在工程副本上改写；不复用时无需复制任何 reference 代码。

公共工具分为两类，避免把造型决策塞进所有场景：

- `components/shared/scene-utils.mjs`：视觉无关的 SVG 创建、1:1 舞台、静态主题读取、确定性文本测量与折行、字体就绪重排、时间解析、进度驱动和生命周期。
- `components/shared/craft-shapes.mjs`：纸卡、端口圆环、斜线与渐变等**可选造型原语**，只有参考实现或自主场景明确选择这种视觉语言时才引入。

`prepareStage` 默认不铺设装饰底板；参考实现需要的底板、时长和缓动由各自显式参数或局部默认值决定，不来自 design。

## 构思与 Runtime 选择

先明确观众应当看见“什么在怎样发生”，再选择能直接呈现该过程的技术与运动。以下内容类型只是构思线索，可组合，不要求在同一支视频里铺满所有技术栈：

- 数据流与机制：汇聚、分流、过滤、压缩、排队、回压，以及对象随因果发生的可追踪变化；
- 对比与演进：同一结构的连续变化、重组和前后状态追踪；
- 层级与局部剖析：保持空间连续性的视线转移、细节展开和焦点变化；
- 工程对象：槽位、泳道、时间片、波形、矩阵、光标等与实际机制相符的具象形态。

| 技术栈 | 适用角色 |
| --- | --- |
| SVG（配合时间轴） | 结构关系、路径生长、状态迁移、图表与清晰标注 |
| Canvas 2D | 高密度点列、连续波形、流场或细粒度轨迹的确定性重绘 |
| Three.js | 真实三维空间、相机运动、GLTF 或着色器模拟 |
| GSAP | 确定性时间线编排，以及真实图片 / 视频的视口推拉、平移与标注联动 |
| CSS / WAAPI 等 | 单元素轻量状态过渡或已有本地资产的补充 |

所有实现都遵循 `designs/designs.md` 的静态外观、`modules/modules.md` 的初始化和确定性时间契约；事实、区域、可读性、音画同步与阅读停留优先于技术表现力。

## 扩展约定

新增场景表达条目时先写主文档，说明内容目标、适用边界、尺寸与朝向、可选演进和用色。只有当一种实现已经稳定且确有复用价值时，才在对应条目下增加 `reference/<名>.{md,html,mjs}`；参考实现使用 `modules/modules.md` 的统一 `init(...)` 接口，并按需 import 上述共享工具。

不要仅为一种新效果建立新的标准实现。仅在当前视频里出现一次的视觉隐喻和编舞，留在该视频的 scene 子合成中即可。
