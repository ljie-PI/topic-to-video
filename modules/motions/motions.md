# Motions：独立动效原语库

`modules/motions/` 是**独立的纯文本动效原语层**，只描述属性如何随局部时间演进，不绑定具体场景内容、设计主题或画布布局。何时选用与内容演绎顺序见 [composition 基础指令第四部分](../../references/delegation/composition/base-instructions.md#四内容演绎与模板选择)。

它有两条平等的使用路径：
1. **独立调用**：即便当前场景完全即时生成、不借用任何 `modules/components/`，也可以按需直接读取 1–3 个 `motions/*.md`，用来编排自创 `SVG` / `Canvas 2D` / `Three.js` / `HTML` 元素的运动节奏与缓动。
2. **与 `modules/components/` 联动引用**：每篇 `components/` 配方文档都会列出原视频实际搭配的 `modules/motions/<name>.md` 链接；采用或参考某个 component 方案时，顺着链接即可复现原片一致的动作手感与节奏基线。

---

## 全片节奏基线（原视频实测）

对 5 支 rednote 讲解视频（v1–v5）逐帧计算帧间差（`tblend` 差分 + `signalstats`），并对照 3 支 bilibili 视频（GLM / QW / MM）的截帧节奏：

| 视频 | 活动区间中位 | 活动区间 p90 | 最长活动 | 静止间隔中位 | 静止间隔 p90 |
| --- | --- | --- | --- | --- | --- |
| v1（DeepSeek Super-agent） | 0.20 s | 1.17 s | 6.90 s | 0.23 s | 0.83 s |
| v2（MiniMax M4 浏览器） | 0.20 s | 1.73 s | 13.43 s | 0.20 s | 0.87 s |
| v3（Obsidian Pele） | 0.28 s | 1.43 s | 9.70 s | 0.23 s | 0.90 s |
| v4（Claude 常驻智能体） | 0.20 s | 1.17 s | 6.53 s | 0.20 s | 0.73 s |
| v5（Claude 桌面应用） | 0.20 s | 1.13 s | 8.73 s | 0.23 s | 0.97 s |

读法与核心结论：
- **单次动作短促**：中位活动区间仅 `0.20 s`（约 6 帧），入场、弹出、焦点切换都是「一下到位」，不是慢动作拖拽。
- **短促动作 + 明确阅读停留**：动作结束后必须留足阅读停顿（关键状态 `0.6–2.0 s`），不要让标题、数据或卡片一直呼吸、漂浮、抖动。
- **长活动区间（6–13 s）**只出现在持续演进的内容页（像素场景、图表多段构建、逐行输出、长网页滚动、3D 镜头漫游），由真实旁白锚点分段驱动，不靠匀速硬拉。

---

## 24 个独立动效原语一览

### 1. 入场与显现

| Motion | 文档 | 一句话 | 默认节奏起点 | 原视频适用场景 |
| --- | --- | --- | --- | --- |
| `rise-fade` | `motions/rise-fade.md` | 上移 + 淡入 | 0.20–0.40 s | v1/v4/v5 标题、卡片、窗口外框的干脆入场 |
| `stagger-reveal` | `motions/stagger-reveal.md` | 同级元素有序错峰入场（含快/慢双档） | 快档 0.05–0.10 s；叙事档 0.12–0.30 s | v2 指示牌卡、GLM 任务卡/时间线、MM 价格项、勾选列表 |
| `pop-badge` | `motions/pop-badge.md` | 小徽标 / 对勾 / 编号轻过冲弹出 | 0.20–0.35 s | v1 对勾、v2 指示牌角标、v4 编号徽标、来源链接 chip |
| `type-on` | `motions/type-on.md` | 终端与代码离散逐行 / 逐字输出 | 每行 0.15–0.50 s | v1 WATCHDOG 终端、v2 Rust 输出、v3 CSS 变量代码块 |
| `ambient-formation` | `motions/ambient-formation.md` | 固定种子颗粒聚形 / 芯片轻落位 | 1.5–3.0 s 后停稳 | QW S01 颗粒聚环封面、MM S01 芯片封面 |

### 2. 数据与度量构建

| Motion | 文档 | 一句话 | 默认节奏起点 | 原视频适用场景 |
| --- | --- | --- | --- | --- |
| `count-up` | `motions/count-up.md` | 数字从 0 到目标值确定性计数 | 0.6–1.2 s | v1/v2/v4/v5 核心参数、耗时、百分比与倍率 |
| `grow-bar` | `motions/grow-bar.md` | 条形 / 柱形从零基线生长 | 0.3–0.5 s（实测快速到位可至 0.07–0.13 s） | v1 注意力/价值柱条、v2 显存柱图、v4 成本条 |
| `progress-fill` | `motions/progress-fill.md` | 进度条 / 环形填充（先空轨后填充） | 0.5–1.0 s | v1 价值条、v2 显存占比、v5 应用进度条 |
| `metric-build` | `motions/metric-build.md` | 数字 + 几何 + 仪表指针同进度同步构建 | 0.6–1.4 s | GLM S02/S14–S16 与 MM S04–S12 基准、面积、双仪表 |

### 3. 连接、路径与状态切换

| Motion | 文档 | 一句话 | 默认节奏起点 | 原视频适用场景 |
| --- | --- | --- | --- | --- |
| `draw-connector` | `motions/draw-connector.md` | 连线 / 折线 / 引线从起点向终点生长 | 短线 0.3–0.5 s；折线 0.6–1.0 s | v1 等距标注引线与折线图、v4 流程连线 |
| `path-flow` | `motions/path-flow.md` | 路径生长 + 信号沿同一真实曲线流动 | 生长 0.7 s + 流动 0.8 s | GLM 循环回路/残差流、MM MoE 路由/芯片总线 |
| `path-scrub` | `motions/path-scrub.md` | 游标沿路线/波形按锚点分段停靠触发阶段 | 按锚点分段，每站停 ≥0.35 s | MM S17 地图路线、MM S29 MSynth 波形、训练阶段线 |
| `dim-highlight` | `motions/dim-highlight.md` | 同位灰阶 ↔ 强调态切换（不移动位置） | 0.6–0.9 s（v1 实测 0.85 s） | v1 四能力卡与开放问题卡聚焦、表格行对比 |
| `state-morph` | `motions/state-morph.md` | 常规 ↔ 焦点 ↔ 完成态及窗口层级连续变形 | 0.25–0.45 s | GLM 节点焦点迁移、MM S34 窗口覆盖焦点 |
| `focus-pulse` | `motions/focus-pulse.md` | 信号到达或关键节点激活的一次性外圈扩散 | 0.3–0.7 s，仅 1 次 | GLM 路径端点与 MM 关键节点到达反馈 |

### 4. 版面与容器编排

| Motion | 文档 | 一句话 | 默认节奏起点 | 原视频适用场景 |
| --- | --- | --- | --- | --- |
| `panel-reflow` | `motions/panel-reflow.md` | 同一媒体框平滑缩放停靠 + 副面板错峰入场 | 0.5–0.9 s | QW 演示缩左停靠与章节卡扩展、GLM/MM 面板重排 |
| `paper-fanout` | `motions/paper-fanout.md` | 多页文档从堆叠扇形展开后再连线 | 0.45–0.8 s | MM S14–S16 财务报表与多工作表交付展开 |
| `tracked-scroll` | `motions/tracked-scroll.md` | 固定视口内按阅读停点匀速滚动内容 | 线性滚动 + 0.6–1.2 s 停顿 | QW 长网页演示与评分榜单寻行、GLM 长内容展示 |

### 5. 空间与特殊媒材

| Motion | 文档 | 一句话 | 默认节奏起点 | 原视频适用场景 |
| --- | --- | --- | --- | --- |
| `camera-journey` | `motions/camera-journey.md` | 确定性 3D 相机位置/目标/FOV 关键帧旅程 | 大轨道 3–8 s；推近 1.2–3 s | QW S06 黑洞 / S09 体素城市、GLM S18–S21 3D 演示 |
| `sprite-move` | `motions/sprite-move.md` | 像素角色按整数栅格离散步进与换姿 | 每 2–4 帧步进 12/24 px | v4 夜班机器人、v2 指示牌、v3 像素对比 |
| `bg-drift` | `motions/bg-drift.md` | 渐变主题底层的羽化色块极慢漂移 | 8–15 s 往返（≤40 px/s） | `pastel-chapter` 渐变背景 |

### 6. 动态排版与对比聚焦

| Motion | 文档 | 一句话 | 默认节奏起点 | 适用场景 |
| --- | --- | --- | --- | --- |
| `shared-text-morph` | `motions/shared-text-morph.md` | 共享核心词锚定不动，仅替换前后修饰语 | 0.35–0.55 s | 机制对比、概念演进与方案切换标题 |
| `prefix-swap` | `motions/prefix-swap.md` | 前缀与基线锁死，槽位内干脆切换后缀/指标 | 0.20–0.35 s | 多档参数对照、状态切换与结论对比 |
| `inline-slot-expand` | `motions/inline-slot-expand.md` | 短句左右让位开缝，槽内浮现关键图示/数值并可接管主区 | 开缝 0.25–0.40 s | 破题短句引出核心图表、徽标或证据卡 |

---

## 缓动与技术载体约定

| 用途 | 推荐缓动 | 典型实现载体 |
| --- | --- | --- |
| 入场（`rise-fade` / `pop-badge`） | 强 ease-out（如 `cubic-bezier(0.16, 1, 0.3, 1)`、`power3.out`、`back.out(1.4)`） | GSAP timeline / CSS transform |
| 状态切换（`dim-highlight` / `state-morph`） | `power2.inOut` 或近线性 | GSAP / SVG / CSS 属性插值 |
| 生长与度量（`draw-connector` / `grow-bar` / `progress-fill` / `metric-build`） | `power2.out`；连续曲线可用 `none` | SVG `stroke-dashoffset` / Canvas 2D 纯函数 `seek(t)` |
| 布局重排与展开（`panel-reflow` / `paper-fanout`） | `power3.inOut` / `power3.out` | GSAP timeline |
| 长滚动与背景漂移（`tracked-scroll` / `bg-drift`） | `none`（线性）或 `sine.inOut` | GSAP / `seek(t)` 局部时间计算 |
| 3D 相机与粒子（`camera-journey` / `ambient-formation`） | `sine.inOut` / `power3.out` | Three.js / Canvas 2D（固定种子 PRNG） |

---

## 共同约束（HyperFrames 确定性铁律）

1. **禁止循环与墙钟**：严禁 `repeat: -1`、`Date.now()`、`performance.now()`、`setTimeout`/`setInterval`/`requestAnimationFrame`。所有持续变化均由有限局部时长内的 `timeline` 或 `seek(t)` 确定性驱动。
2. **固定种子与可正反 seek**：同一局部时间 `t` 无论正向播放、倒放还是随机跳转都必须渲染出完全一致的画面；粒子/星点/抖动必须使用显式固定种子。
3. **以旁白锚点驱动，不抄源秒数**：各原语给出的时长只是复现起点，所有切点与触发秒数必须对齐当前视频的 `timeline.json` / `subtitle-units.json`。
4. **一次只动一组，结束后停稳**：同一时刻不要让多组无关元素同时运动；关键信息呈现后保留足够阅读停留，避免无意义呼吸与脉冲。
5. **非必需与组合自由**：motion 原语可独立施加在任何即时生成图形上，也可与 `modules/components/` 的方案自由搭配，不必为了凑原语而添加多余动画。
