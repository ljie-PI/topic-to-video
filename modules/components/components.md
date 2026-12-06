# Components：场景表达库

components 是**文档优先、代码可选**的场景表达库，统一提供媒体呈现、信息结构、空间组织与时间演进思路。采用条件与借用记录见 [composition 基础指令第四部分](../../references/delegation/composition/base-instructions.md#四内容演绎与模板选择)。

默认先理解旁白中的主体、关系、变化与因果，再决定是否需要查阅某个 component。Component 的主文档提供多种可能性，不规定唯一画面；`reference/` 下如有代码，也只是可运行的一种实现，不是采用该 component 的必要条件，更不是全片默认模板。

每份主文档通常包含：适用场景和触发信号 / 区域尺寸建议 / 横屏摆法 / 竖屏摆法 / 动效候选与应避免 / 用色 / 可选参考实现。转场仍按场景交接需要查阅 `transitions/transitions.md`。

## 媒体呈现（media/）

素材是画面主角时的摆法：

| component | 文档 | 一句话 |
| --- | --- | --- |
| media-first | `components/media/media-first.md` | 单张主图是核心证据，文字少量辅助且不覆盖在素材上（含桌面窗口外框与纸面浏览器停靠方案） |
| video-first | `components/media/video-first.md` | 视频 clip 是主证据，文字只留短解释（含真实片段蒙太奇方案） |
| viewport-reveal | `components/media/viewport-reveal.md` | 极端比例素材用移动视口沿长轴展示 |
| band | `components/media/band.md` | 超宽素材以足够高的信息横带呈现 |
| detail-callout | `components/media/detail-callout/detail-callout.md` | 保留素材全貌，局部窗口 + 外置标注（含地图轨迹与高程误差证据方案） |
| comparison | `components/media/comparison.md` | 两个及以上素材同屏或分时对比 |
| continuation | `components/media/continuation.md` | 同一张技术图深入拆解时的无过场连续镜头与分区 zoom |
| illustration-scene | `components/media/illustration-scene.md` | 缺可读实拍时，用等距插画/蓝图线稿 + 外置编号标注呈现空间结构 |
| logo-lockup | `components/media/logo-lockup.md` | 品牌标识 + 正式名称 + 定位行 + 属性 chip 的紧凑身份组合 |
| pixel-scene | `components/media/pixel-scene.md` | 严格整数像素栅格场景叙事与角色舞台，配正文白卡与状态条 |
| document-stack | `components/media/document-stack.md` | 扇形展开报表/文档纸堆 + 跨页指标折线 + 规模验证数字 |

## 信息形态（info/）

没有真实主素材、使用 **`SVG`、`Canvas 2D`、`Three.js`** 处理非图片/视频元素来演绎 `content_plan` 时的信息结构参考（借用版式骨架时仍须把对象、关系或分步变化做成遵循 `designs` 规范的生动动画，不得退化成静态纯排版卡片；涉及真实素材控制时使用 `GSAP` 动画特效）：

| component | 文档 | 适用信息形态 |
| --- | --- | --- |
| leaderboard | `components/info/leaderboard.md` | 排名榜单（Top N / 周榜 / 完整基准计分板 / 杂志式评分纸卡） |
| product-card | `components/info/product-card.md` | 产品 / 项目 / 论文身份卡、章节标题卡、平台/版本 chip 行 |
| big-number | `components/info/big-number.md` | 单点冲击性核心数字、紧凑 KPI 指标卡行、基线对照证据锁组 |
| data-table | `components/info/data-table.md` | 结构化多行多列表格 |
| chart | `components/info/chart/chart.md` | 趋势、分布、占比、横向指标条与多档基准/双仪表对比图 |
| process-flow | `components/info/process-flow/process-flow.md` | 步骤流程、页内步骤 chip、批次排队、里程碑、长链推理、波形分工流 |
| architecture | `components/info/architecture/architecture.md` | 分层系统架构图、依赖关系网络 |
| list-grid | `components/info/list-grid.md` | 并列列表、卡片网格/编号墙、焦点循环、API 价格三栏锁组 |
| comparison-matrix | `components/info/comparison-matrix.md` | 多维对比矩阵、左右并排指标卡、✓/✗ 清单、同尺度对照证据、任务扩展矩阵 |
| code-terminal | `components/info/code-terminal.md` | 代码块、深色终端逐行演绎、目录文件树 |
| callout-quote | `components/info/callout-quote.md` | 要点警示标注、原文引述、术语定义、问答 |
| mechanism-loop | `components/info/mechanism-loop.md` | 循环调用、共享权重、多轮精修与硬件—软件验证闭环图 |
| expert-routing | `components/info/expert-routing.md` | MoE 稀疏路由、总参数池与 Top-k 激活专家网格对照图 |
| memory-pipeline | `components/info/memory-pipeline.md` | KV 缓存驻留、GPU/SSD 页对齐与跨层异步预取流水线 |
| fanout-aggregation | `components/info/fanout-aggregation.md` | 多领域/多教师扇出分发再汇聚到统一结果模型的双向映射图 |

## 页内辅助与标注（chrome/）

仅负责场景内部的页眉、来源说明或覆盖式字幕/进度视觉规范；全局常驻控件代码仍由 `widgets/` 提供：

| component | 文档 | 适用形态 |
| --- | --- | --- |
| section-heading | `components/chrome/section-heading.md` | 页眉章节标签、论点主标题、眉标/大标题锁组、杂志式章节标记 |
| caption-and-progress | `components/chrome/caption-and-progress.md` | 浮动圆角胶囊字幕（瞬时切句）、纯文字无底字幕与极细底部进度线 |
| source-credits | `components/chrome/source-credits.md` | 片尾居中/双栏大来源卡与技术发布收尾引用条 |

## 整页场景编排蓝图（scene-blueprints/）

按典型讲义、模型发布、前端评测整理的整页组合参考（纯文本规格，不含固定代码；每个蓝图可单独借用，不绑定全片模板或风格）：

| 蓝图系列 | 蓝图文档 | 典型用途 |
| --- | --- | --- |
| 章节讲解（explainer） | `components/scene-blueprints/explainer-chapter-divider.md` | 章节编号 + 大标题（0.63s 标题态缩入页眉或独立分隔页） |
| 章节讲解（explainer） | `components/scene-blueprints/explainer-title-slide.md` | 眉标 + 主视觉标题 + 副标题封面 |
| 章节讲解（explainer） | `components/scene-blueprints/explainer-diagram-slide.md` | 4–8 节点流程图示页，按旁白逐路径点亮 |
| 章节讲解（explainer） | `components/scene-blueprints/explainer-chart-slide.md` | 1–3 张趋势/面积/柱图或时钟仪表页 |
| 章节讲解（explainer） | `components/scene-blueprints/explainer-terminal-slide.md` | 深色终端/代码逐行演绎页（可左图右码） |
| 章节讲解（explainer） | `components/scene-blueprints/explainer-compare-slide.md` | 等宽两栏「激活 vs 灰阶」对比页 |
| 章节讲解（explainer） | `components/scene-blueprints/explainer-source-slide.md` | 片尾出处与作者来源页 |
| 模型发布（release） | `components/scene-blueprints/release-model-hero.md` | 超大型号 + 核心差异 + 单次机制主视觉封面 |
| 模型发布（release） | `components/scene-blueprints/release-mechanism-diagram.md` | 可追踪对象/路径/轮次的机制分步图解 |
| 模型发布（release） | `components/scene-blueprints/release-evidence-board.md` | 同尺度基准/对照/误差证据板 + 单一放大结论 |
| 模型发布（release） | `components/scene-blueprints/release-application-showcase.md` | 真实录屏/文档堆/地图/硬件交付展示 |
| 模型发布（release） | `components/scene-blueprints/release-pricing-summary.md` | API 价格、开放状态、限制与来源收尾 |
| 前端评测（benchmark） | `components/scene-blueprints/benchmark-review-cover.md` | 系列评测对象、范围与章节线索封面 |
| 前端评测（benchmark） | `components/scene-blueprints/benchmark-demo-run.md` | 章节标记 + 大幅可 seek 真实演示框 |
| 前端评测（benchmark） | `components/scene-blueprints/benchmark-score-review.md` | 原演示缩停左侧证据 + 右侧评分与滚动排名 |
| 前端评测（benchmark） | `components/scene-blueprints/benchmark-leaderboard.md` | 焦点模型总分/分项摘要 + 完整可滚动总榜 |
| 前端评测（benchmark） | `components/scene-blueprints/benchmark-session-recap.md` | 多章节缩略画廊静态回顾收尾 |

## 易混项与多方案分流指南

部分场景会同时命中两个以上条目，或单份主文档内含多套可选方案（文档内按「扩展方案」列出，任选最贴合当前旁白的一套即可，禁止堆叠全部方案）：

- **标题与身份类**：
  - 页面顶部眉标、章节编号 + 论点主标题、杂志式章节角标 → 看 `chrome/section-heading.md`（页内页眉骨架）；
  - 独立主体卡片（产品/开源项目/论文摘要卡、平台与版本 chip 列表） → 看 `info/product-card.md`；
  - 品牌 Logo + 正式名称 + 一句话定位的居中/焦点视觉锁组 → 看 `media/logo-lockup.md`。
- **对比类**：
  - 对比的是**两张以上真实截图、照片或视频录屏** → 看 `media/comparison.md`；
  - 对比的是**纯文字、特性 ✓/✗ 清单、多维参数表、同尺度基准或两栏方案卡** → 看 `info/comparison-matrix.md`（需要完整多行多列结构化数值表时看 `info/data-table.md`）。
- **数字与排名类**：
  - 强调**1 个冲击性大数字或 2–4 个并列 KPI 指标卡** → 看 `info/big-number.md`；
  - 强调**趋势变化、分布、多模型基准柱/折线或双仪表** → 看 `info/chart/chart.md`；
  - 强调**名次序列、Top N 榜单、滚动定位排名卡** → 看 `info/leaderboard.md`。
- **流程与机制类**：
  - 通用线性步骤、页内步骤切换 chip、排队与里程碑 → 看 `info/process-flow/process-flow.md`；
  - 系统分层与多节点依赖网络 → 看 `info/architecture/architecture.md`；
  - 特定算法/硬件深层机理（循环共享权重、MoE 稀疏路由、KV 缓存预取、扇出汇聚） → 直接看对应专图：`mechanism-loop` / `expert-routing` / `memory-pipeline` / `fanout-aggregation`。
- **整页蓝图 vs 局部 component**：
  - `scene-blueprints/` 提供的是整页级别的组合起点（可照整页参考，也可拆解局部）；若场景有独特叙事结构，直接组合上面的 `media/`、`info/`、`chrome/` 局部条目或即时自创更合适。

## 决定参考后怎么查

1. 带着已经构思的画面或具体问题，从 `media/`、`info/`、`chrome/` 或 `scene-blueprints/` 定位主文档，只读匹配的条目。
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
