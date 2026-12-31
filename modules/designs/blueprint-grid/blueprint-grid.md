# 设计主题：blueprint-grid（工程网格蓝图）

深海军蓝工程底、极淡 56px 网格、实心功能块与负形通道、亮青主数据流与明黄当前标记，深色工程与开发者界面，网格和路径感清晰；适合架构、算法、性能分析与系统内部机制类选题，让「当前讲到哪一步」始终可见。

---

## 1. 配色

### 1.1 颜色角色

- **深蓝底 `#071a30`**：仅以极淡 56px 底层网格表工程感，不画安全框。
- **三色语义分工**：白色结构文字、青蓝（`#78bcff` / `#61d4df`）数据主路径、明黄（`#f2c94c`）当前步骤与焦点 token。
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
  --cb-bg: transparent; --cb-border: none; --cb-shadow: none;
  --nb-bg: rgba(7,26,48,0.9); --nb-border-bottom: 1px solid var(--c-info); --nb-shadow: none;
  --el-radius: 2px; --el-border: none; --el-shadow: none;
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

## 3. 造型与排字语义规则

- 正文裸排，深蓝底上的实心青/亮蓝功能块承载重点，用负形通道表示模块边界；不采用固定细线职责卡，不给节点描边或端口环。
- 真实证据保留原貌；仅数据路线与坐标有线，配实心端点。可点击控件用短距离按压，不将所有功能块变成按钮。
- 仅极淡 #ground 网格表工程感；顶栏深蓝透底配 1px 青色底边。
- 标题/正文 1.6×–2.2×，数字/标签 2.0×–3.0×；右上保留图名或「第 N / 总数」元信息。
- 与浅色主题切换时优先使用 `transitions/grid-layer-reveal/` 保持空间轮廓连续。

## 4. 避免

- 不做全屏高亮霓虹泛光；不让背景网格亮度逼近真实数据路径。
