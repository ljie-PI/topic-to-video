---
id: flow-path
family: effects
runtime: module
status: verified
energy: medium
tags: [flow-path]
summary: "flow-path 场景与使用说明"
---

# 可选参考实现：flow-path（流程与状态流转）

**用有向节点与渐进描边连线演绎步骤链路、时间线或状态机流转。**

1. 内容直接落在 `#ground` 纸纹上，不默认铺设舞台外框或微网格；SVG `viewBox` 与宿主像素 `1:1` 对齐。
2. 每个节点在各自的语音时刻 `at` 浮现并过渡到当前焦点态（`--c-focus-tint` 实心无边框色面）；标题字重 600、说明 400、编号 500。
3. 指向下一节点的 `1.5px` 有向连线通过 `pathLength="1"` 与 `strokeDashoffset` 从源端口生长至目标端口；下一节点激活后，前一节点平滑沉淀为中性完成态（中性实心无边框色面、中性小圆点与 `--c-ink2` 标题），不再铺紫色框。
4. `status: "positive" / "warning" / "danger"` 只改变节点右上角 `8px` 状态圆点，不改变整卡边框、底色或编号胶囊；默认焦点蓝仍是唯一主色。
5. 根据容器宽高比（或显式 `direction`）自动切换横屏横向链路（多节点自动折为双行蛇形链路以保证框宽）与竖屏纵向堆叠链路，长标题与说明按确定性字宽模型自动折行并撑开节点框。

## 文件

- `effects/flow-path/flow-path.md`：本文档。
- `effects/flow-path/flow-path.html`：静态标记和样式。
- `effects/flow-path/flow-path.mjs`：导出 `init`（接口见 `modules.md` 的「模块初始化接口」）。
- `effects/shared/scene-utils.mjs`：视觉无关的文本测量、折行、时间与舞台工具。
- `effects/shared/craft-shapes.mjs`：本实现选用的纸卡与端口造型原语。

上述两个共享 `.mjs` 与本实现的 `.html`、`.mjs` 一同复制到工程 `compositions/`，保持平铺文件名。

## 依赖（来自设计主题，视频的 `index.html` 必须提供）

| 变量 | 用在哪里 |
|---|---|
| `--c-card` / `--c-surface` | 实心节点底色、步骤编号胶囊底 |
| `--c-border` | 语义连线辅助色；节点、编号与标签默认无描边 |
| `--c-ink` / `--c-ink2` | 节点主标题（`>= 26px`）/ 补充说明与连线标签（`>= 22px` UI） |
| `--c-focus` / `--c-focus-tint` | 当前激活节点实心色面、连线主色与高亮浅底 |
| `--c-positive-solid` / `--c-warning` / `--c-danger` | 成功 / 警示 / 失败分支的局部小圆点，不铺到整卡 |
| `--font-sans` / `--font-mono` | 正文与编号字体 |

## 安装与挂载

1. 把本实现的 `.html`、`.mjs` 与共享的 `scene-utils.mjs`、`craft-shapes.mjs` 一起复制到视频工程的 `compositions/`，保持平铺文件名 `flow-path.html`、`flow-path.mjs`、`scene-utils.mjs`、`craft-shapes.mjs`。
2. 在当前视觉 scene 的目标 content 区域挂载（可直接将宿主元素定位到该区域，或挂全画布并通过 `params` 传入 `x`、`y`、`width`、`height`）：
   - `data-composition-id="flow-path"`，`data-composition-src="compositions/flow-path.html"`；
   - `data-start` 为场景起点，`data-duration` 为场景时长。
3. 在工程 adapter 中调用 `init(root, { params, data, duration, gsap })` 并按局部秒驱动返回的暂停 `timeline`。

## 参数（`init` 的 `params`）

| 参数 | 默认 | 说明 |
|---|---|---|
| `x`, `y` | `0, 0` | 舞台相对 `#root` 左上角的像素偏移（全画布挂载时可传 content 区域的 `x, y`） |
| `width`, `height` | 宿主像素宽高（回退 `1048, 788`） | 舞台像素尺寸，SVG 自动设置 `viewBox="0 0 width height"` |
| `revealMode` | `"reflow"` | 按已出场节点集合居中，新增节点时平滑让位；显式 `"static"` 保持全图固定布局 |
| `direction` | `"auto"` | `"auto"`（竖长或窄于 `760px` 时纵向堆叠，否则横向排布；横向节点过多时自动折双行蛇形）、`"horizontal"` 或 `"vertical"` |
| `title` | `""` | 可选舞台顶部标题（`>= 30px`），留空不占高度 |
| `enterDuration` | `0.4` | 本参考实现的默认入场时长，单位为局部秒；可按场景覆盖 |
| `easing` | `"power2.out"` | 本参考实现的默认 GSAP 缓动名；可按场景覆盖 |
| `data` | `"flowPath"` | 工程数据（`window.VIDEO`）中对应的键名，由 adapter 取出后传入 `init` 的 `data` |

## 数据（`init` 的 `data`，工程里通常来自 `window.VIDEO.flowPath`）

```js
flowPath: {
  nodes: [
    { id: "parse", label: "解析输入源码", detail: "提取 AST 与依赖边", at: 0.2 },
    { id: "check", label: "静态契约校验", detail: "核对区域与字号下限", at: 1.4 },
    { id: "render", label: "确定性帧编码", detail: "输出 H.264 成片", at: 2.8, status: "positive" },
  ],
  // 可选：省略时默认按 nodes 顺序串联相邻节点
  edges: [
    { from: "parse", to: "check", label: "AST", at: 1.1 },
    { from: "check", to: "render", label: "通过", at: 2.5 },
  ],
}
```

- `nodes[].at` 与 `edges[].at` 为相对挂载点起点的**局部秒**。
- `nodes[].status` 可选：`"default"`（默认随焦点推进为激活 → 完成）、`"focus"`、`"done"`、`"positive"`、`"warning"`、`"danger"`。

## 场景判断

# Component：process-flow（流程 / 时间线 / 状态机）

步骤、pipeline、用户旅程、发布时间线、状态流转。

## 适用场景和触发信号

- 旁白出现「第一、第二、然后、最后、步骤、链路、流程」→ 流程。
- 旁白出现「过去、现在、未来、从 X 到 Y、演进、版本、发布、时间线、历史、阶段、里程碑」→ 时间线。
- 旁白出现「状态、生命周期、重试、失败恢复、状态流转、agent loop」→ 状态机。
- 典型信息要素：step label、输入、输出、时间点、状态。

## 区域尺寸建议

- 3–5 个节点最容易读；节点再多建议分页、分时或拆 scene。
- 每个节点放得下 label + 一行 detail；节点宽度不够时减节点数，不缩字号。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **有向流程图**
  - **横屏**
    - 圆角节点（`180–320px × 64–96px`，间距横 `60–120px`/纵 `40–72px`，单页 `4–8` 节点）+ `1.5–2px` 圆角折线与实心箭头。按旁白先节点（`0.3–0.6s` 错峰）后连线（`effects/effects.md`），一次仅高亮当前路径，其余 `effects/effects.md` 灰阶；分支异常处 `effects/effects.md` 弹 `24px` 徽标。
  - **竖屏**
    - 节点链改纵向（节点占内容区全宽 `320–940px` × 高 `64–96px`，纵向间距 `40–72px`），连线向下并保留 `1.5–2px` 圆角折线与实心箭头；单页 `4–8` 节点降到 `4–6`；先节点后连线、一次仅高亮当前路径、其余 `effects/effects.md` 灰阶、分支异常处弹徽标的规则不变。
- **页内步骤 chip 组 + 累积演示**
  - **横屏**
    - `main` 顶部排 `3–5` 枚胶囊 chip（高 `36–44px`，可选前置 `22px` 编号圆，每 chip ≤ 6 汉字；支持视角组、步骤组、链路组、阶段箭头组），下方大画布随切换累积演进——上一步内容灰阶留在原地而非清空，每步停留 ≥ 2s，chip 只变状态不位移。
  - **竖屏**
    - `3–5` 枚 chip 改为可换行的两行（每枚高 `36–44px`）或纵向排布在画布上方，大画布占满剩余高度；chip 只变状态不位移、上一步内容灰阶留在原地、每步停留 ≥ 2s 的累积演进规则不变。
- **批次槽与排队时间轴**
  - **横屏**
    - `2px` 水平主轴 + 最多 `8–12` 个**等宽**槽位（宽 `48–120px`、高 `40–64px`，空槽虚线、已占浅填、当前实填），排队溢出末端弹 `+N` 徽标；可选等宽数字计时牌随旁白跳变。不把不同时间尺度画在同轴上。
  - **竖屏**
    - 主轴改纵向，最多 `8–12` 个等宽槽改为等高（高 `40–64px`、宽 `120–200px`）纵向排布，空槽虚线 / 已占浅填 / 当前实填不变；排队溢出的 `+N` 徽标放轴末端；等宽数字计时牌放轴右侧或下方；仍不把不同时间尺度画在同轴上。
- **历史与训练里程碑时间线**
  - **横屏**
    - 水平轴 `3–6` 个里程碑（已完成 `--c-ink2`、当前 `--c-focus`、未来 `--c-border` 虚线），每节点下只展开一个代表图或对应上下文/算力指标；非等距时间必须明确标示，不暗示假比例。
  - **竖屏**
    - 时间轴改纵向：`3–6` 个里程碑自上而下排布（已完成 `--c-ink2`、当前 `--c-focus`、未来 `--c-border` 虚线），每节点右侧或下方只展开一个代表图或对应上下文 / 算力指标；非等距时间仍必须明确标示，不暗示假比例。
- **长链推理与跨节点弧线**
  - **横屏**
    - `6–14` 节点的水平/蛇形链逐点点亮后，绘 `1–3` 条跨节点长弧表达全局逻辑一致；与单遍基线对照时左右共享完全一致的节点尺度，仅以反馈弧与轮次区分。
  - **竖屏**
    - `6–14` 节点改纵向或蛇形链逐点点亮；`1–3` 条跨节点长弧改沿左 / 右侧绕行的纵向弧表达全局逻辑一致；与单遍基线对照时改为上下对照并共享完全一致的节点尺度，仅以反馈弧与轮次区分。
- **波形阶段与双角色分工流**
  - **横屏**
    - 一条横向起伏曲线在波峰/波谷放置 `2–4` 阶段节点（如出题→解题→审核），小方块沿曲线经 `effects/path-scrub/path-scrub.md` 前进并点亮经过段；双角色（如学生/教师）加镜像曲线围绕同一轨迹操作，终审完即停稳。
  - **竖屏**
    - 横向起伏曲线保持横向（内容区宽约 `940px` 足够），`2–4` 个阶段节点下移到波峰 / 波谷下方；双角色镜像曲线改为上下两条共享同一横轴；小方块沿曲线经 `effects/path-scrub/path-scrub.md` 前进并点亮经过段、终审完即停稳的规则不变。
- **通用摆法（兜底）**
  - **横屏**
    - 流程：横向节点链或纵向步骤列均可，配 connector 线；状态机可用明确的状态块 + 转移箭头。
    - 时间线：横向时间轴，当前阶段高亮。
    - 动效与配色：节点 `effects/effects.md` 错峰入场，连线 `effects/effects.md` 生长，当前路径用 `effects/effects.md` 突出。默认节点与连线用 `--c-border` / `--c-ink2`，当前节点用 `--c-focus` / `--c-focus-tint`。
  - **竖屏**
    - 优先纵向节点链 / 路径、分页或分时；避免 3 个以上横向窄节点。
    - 状态机在竖屏用纵向堆叠的状态块 + 向下的转移箭头。
    - 动效与配色（竖屏）：竖屏优先纵向节点链：节点 `effects/effects.md` 错峰入场后，连线 `effects/effects.md` 向下生长，当前路径仍用 `effects/effects.md` 突出；节点占内容区全宽，状态机用纵向堆叠的状态块 + 向下的转移箭头。默认节点与连线 `--c-border` / `--c-ink2`、当前节点 `--c-focus` / `--c-focus-tint` 不变。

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
| github | 当前节点与主路径用 `--c-focus`；成功 / 失败只使用对应语义色小圆点；讲完节点回归中性实心面与小标记，不铺紫色整框。 |
| producthunt | 发布步骤用 `--c-focus`；注册 / 上手步骤用 `--c-info`；maker 认证用 `--c-positive`；`--c-highlight` 只做节点外形点缀。 |

## 可选参考实现

以下仅是一种可运行示例；不读取或复制它，也可以按上述思路自主实现。

- `effects/flow-path/`（文档见 `effects/flow-path/flow-path.md`）：有向流程、时间线与状态机节点渐进揭示、焦点流转及 `pathLength="1"` 连线生长，支持横竖屏自动排布，可直接挂载或拷入工程改写。
