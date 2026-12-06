# 转场：content-dissolve（主内容区短溶解）

同一长章内的轻量场景切换（**浅/深主题通用**）：背景底板与常驻底部进度/导航条完全静止不闪烁，仅主内容区在 `0.3–0.6 s` 内完成交叠淡出与淡入（默认 `at - 0.2` 旧层淡出 `0.3 s`、`at` 新层淡入 `0.35 s`）。天然适合配合 `params.region` 仅作用于主舞台区，也支持在全屏模式下通过 `data.preserve` 保持常驻节点不动。

## 文件

- `transitions/content-dissolve/content-dissolve.md`：本文档。
- `transitions/content-dissolve/content-dissolve.html`：静态标记和样式（`data-composition-id="content-dissolve"`）。
- `transitions/content-dissolve/content-dissolve.mjs`：导出 `init`，依赖 `transitions/shared/transition-region.mjs`。

## 参数（`params`）与数据（`data`）

| 键 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸 |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]`（如仅覆盖 `main` 区） |
| `at` | `0.4`（最小等于 `overlap`） | 新层开始淡入时刻（局部秒） |
| `outDuration` / `inDuration` | `0.3` / `0.35` | 旧层淡出与新层淡入时长 |
| `overlap` | `0.2` | 旧层提前淡出量 |
| `data.outgoing` / `data.incoming` | 可选 | 旧主内容与新主内容 |
| `data.preserve` | `[]` | 可选不参与淡化的常驻节点列表（`destroy()` 时归还原父节点） |

## 避免

- 背景与页脚随场景闪烁。
- 长时间叠加两套高密度文字；若素材差异极大可直接硬切。

## 来源

`MM` 全片大多数机制/图表/案例段间交接（例如 `t=124.2 s` 基准表 → 文档堆，详见 `source-scene.md`）。
