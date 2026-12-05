# 可选参考实现：topology-graph（分层架构与拓扑关系图）

先阅读 `components/info/architecture/architecture.md` 判断内容是否适合这类表达；本文只描述一种可运行实现，不要求所有架构场景采用。

**用于演绎系统分层架构、模块依赖网络、请求路由与局部焦点切换。**

1. 内容直接使用 `#ground` 纸纹与 `1:1` 像素 SVG `viewBox`，不默认叠加舞台外框或微网格。
2. 模块卡片采用 `1px` 中性细框；主标题字重 600（`>= 26px`），说明 400（`>= 22px` UI），按确定性字宽模型折行并适配高度。语义强调只显示局部状态圆点。
3. 依赖连线在各自 `at` 时刻以 `pathLength="1"` 贝塞尔曲线生长，并附带沿曲线推进的信号圆点；关键路径（`emphasis`）使用 `1.5px --c-focus`，真实异常语义可使用对应细线色。
4. 端口圆环只在实际连线端点绘制，半径 `3px`、描边 `1px`；不再给每个节点顶底固定铺设。
5. 可选 `focusSequence` 按旁白节奏以 `0.3s` 平滑 tween 切换焦点并支持正反向确定性 `seek`；非聚焦节点保持 `opacity: 1`，通过中性浅底、细框与次要文字色退后。

## 文件

- `components/info/architecture/reference/topology-graph.md`：本文档。
- `components/info/architecture/reference/topology-graph.html`：静态标记和样式。
- `components/info/architecture/reference/topology-graph.mjs`：导出 `init`（接口见 `modules.md` 的「模块初始化接口」）。
- `components/shared/scene-utils.mjs`：视觉无关的文本测量、折行、时间与舞台工具。
- `components/shared/craft-shapes.mjs`：本实现选用的纸卡、端口与印刷纹理原语。

上述两个共享 `.mjs` 与本实现的 `.html`、`.mjs` 一同复制到工程 `compositions/`，保持平铺文件名。

## 依赖（来自设计主题，视频的 `index.html` 必须提供）

| 变量 | 用在哪里 |
|---|---|
| `--c-card` / `--c-surface` | 半透明舞台、模块节点底与分层标签底 |
| `--c-border` | 模块、分层标签与连线标签的 `1px` 细框及辅助虚线 |
| `--c-ink` / `--c-ink2` | 模块名称 / 职责说明、常规依赖连线 |
| `--c-focus` / `--c-focus-tint` | 关键路径连线、脉冲点、聚焦模块边框与浅底 |
| `--c-positive-solid` / `--c-warning` / `--c-danger` | 可选局部状态圆点或真实语义细线，不铺整张卡片 |
| `--font-sans` / `--font-mono` | 模块文字与标签字体 |

## 安装与挂载

1. 把本实现的 `.html`、`.mjs` 与共享的 `scene-utils.mjs`、`craft-shapes.mjs` 一起复制到视频工程的 `compositions/`。
2. 在当前视觉 scene 的目标 content 区域挂载：
   - `data-composition-id="topology-graph"`，`data-composition-src="compositions/topology-graph.html"`；
   - `data-start` 为场景起点，`data-duration` 为场景时长。
3. 在工程 adapter 中调用 `init(root, { params, data, duration, gsap })`，按局部秒驱动返回的暂停 `timeline`。

## 参数（`init` 的 `params`）

| 参数 | 默认 | 说明 |
|---|---|---|
| `x`, `y` | `0, 0` | 舞台相对 `#root` 左上角的像素偏移 |
| `width`, `height` | 宿主像素宽高（回退 `1048, 788`） | 舞台像素尺寸，SVG 自动设置 `viewBox="0 0 width height"` |
| `title` | `""` | 可选架构图顶部标题（`>= 30px`） |
| `enterDuration` | `0.4` | 本参考实现的默认入场与连线时长基准，单位为局部秒；可按场景覆盖 |
| `easing` | `"power2.out"` | 本参考实现的默认 GSAP 缓动名；可按场景覆盖 |
| `data` | `"topologyGraph"` | 工程数据（`window.VIDEO`）中对应的键名 |

## 数据（`init` 的 `data`，工程里通常来自 `window.VIDEO.topologyGraph`）

```js
topologyGraph: {
  layers: [
    { id: "edge", label: "接入层" },
    { id: "core", label: "编排核" },
    { id: "store", label: "存储层" },
  ],
  nodes: [
    { id: "gw", label: "API Gateway", detail: "鉴权与限流", layer: "edge", at: 0.2 },
    { id: "router", label: "任务调度器", detail: "DAG 拓扑分发", layer: "core", at: 0.9, emphasis: true },
    { id: "worker", label: "执行沙箱", detail: "隔离渲染进程", layer: "core", at: 1.2 },
    { id: "cache", label: "构件缓存", detail: "内容寻址存储", layer: "store", at: 2.0 },
  ],
  links: [
    { from: "gw", to: "router", label: "RPC", at: 0.7, emphasis: true },
    { from: "router", to: "worker", at: 1.5, emphasis: true },
    { from: "worker", to: "cache", at: 2.2 },
  ],
  focusSequence: [
    { nodeIds: ["gw", "router"], at: 1.0 },
    { nodeIds: ["router", "worker", "cache"], at: 2.3 },
  ],
}
```

- 也支持直接把 `nodes` 内嵌在 `layers[].nodes` 中，或为 `nodes[]` 提供归一化坐标 `x, y`（`0..1`）自定义自由拓扑位置。
- 所有 `at` 均为相对挂载点起点的**局部秒**。
