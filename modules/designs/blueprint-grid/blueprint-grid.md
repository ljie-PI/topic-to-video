# 设计主题：blueprint-grid（工程网格蓝图）

深海军蓝工程底、低对比 56px 网格、1px 细白安全框、亮青主数据流与明黄当前 token 标记；用于门控更新、KV 缓存、稀疏注意力等可逐步点亮的硬核机制剖析。源自 `GLM` 深蓝段（S09–S10 / S16 / S19，见 `modules/source-scene.md`）。

---

## 1. 配色

### 1.1 颜色角色

- **深蓝底 `#071a30`**：配低对比 56px 主网格与安全框。
- **三色语义分工**：白色稳定结构框、青蓝（`#78bcff` / `#61d4df`）数据主路径、明黄（`#f2c94c`）当前步骤与焦点 token。
- **克制微光**：微光仅附着在移动信号点或当前激活节点上。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #071a30;  --c-card: #0d2946;  --c-surface: #123557;  --c-border: #416b91;
  --c-ink: #f2f7fc;     --c-ink2: #a5bdd3;  --c-muted: #6e8fad;
  --c-focus: #78bcff;   --c-focus-tint: #173f65;
  --c-info: #61d4df;    --c-warning: #f2c94c;  --c-danger: #f17878;
  --c-positive: #65d6a5;  --c-positive-solid: #4ec492;  --c-positive-tint: #103b3e;  --c-positive-text: #a5f0ce;
  --c-highlight: #f2c94c; --c-done: #65d6a5;
  --c-chrome: #101820;  --c-chrome-ink: #ffffff;  --c-chrome-muted: #93a7bd;  --c-chrome-active: #78bcff;
  --c-tile0: #163c63;   --c-tile1: #103052;  --c-tile2: #0c2642;  --c-tile3: #071a30;  --c-tile4: #04101f;
  --ground: repeating-linear-gradient(0deg, rgba(120, 188, 255, 0.08) 0 1px, transparent 1px 56px), repeating-linear-gradient(90deg, rgba(120, 188, 255, 0.08) 0 1px, transparent 1px 56px), #071a30;
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/blueprint-grid-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "blueprint-grid-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 工程构图规范

- 主机制居左或中央，右侧配置解释与状态职责卡，右上保留图名或「第 N / 总数」元信息。
- 与 `signal-white` 切换时优先使用 `transitions/grid-layer-reveal/` 保持空间轮廓连续。

## 4. 避免

- 不做全屏高亮霓虹泛光；不让背景网格亮度逼近真实数据路径。
