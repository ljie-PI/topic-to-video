# 设计主题：dark-dev（深色开发者紫）

近黑 IDE / 终端界面配分层灰黑面板与紫色焦点；适合代码、渲染器、性能基准与开发工具解析。源自 `v3`（见 `modules/source-scene.md`）。共享基线见 [`../designs.md`](../designs.md)。

---

## 1. 配色

### 1.1 颜色角色

- **深灰分层**：底 `#141414`、次面板 `#1c1c1c`、主卡 `#242424`、`1px #2e2e2e` 细线。
- **焦点紫 `#8c5cf4`**：当前激活节点、代码关键字、连线与指标高亮。
- **可选浅色对比页变体**：双对象横向跑分对比页允许单页覆写为暖纸 `#fbf8eb` + 对比橙 `#dc742c`。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #141414;  --c-card: #242424;  --c-surface: #1c1c1c;  --c-border: #323232;
  --c-ink: #f2f2f2;     --c-ink2: #a8a8a8;  --c-muted: #757575;
  --c-focus: #a178ff;   --c-focus-tint: #2a2140;
  --c-info: #6cb4ff;    --c-warning: #e5a34d;  --c-danger: #f06e74;
  --c-positive: #5fd194;  --c-positive-solid: #47b87d;  --c-positive-tint: #1b3328;  --c-positive-text: #9df0c2;
  --c-highlight: #dc742c; --c-done: #a178ff;
  --c-chrome: #0f0f10;  --c-chrome-ink: #f2f2f2;  --c-chrome-muted: #989898;  --c-chrome-active: #a178ff;
  --c-tile0: #2b2b2e;   --c-tile1: #3b2d59;  --c-tile2: #5b3f96;  --c-tile3: #7852cf;  --c-tile4: #141414;
  --ground: #141414;
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/dark-dev-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "dark-dev-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 面板与代码规范

- 窗口面板圆角 `12–14px`，可配顶部交通灯栏（参见 `components/media/media-first.md` 方案 B）。
- 代码块行高 `1.5`，不超过 12 行；语法以紫（关键字）、绿（字符串）、橙（数字）、灰（注释）克制区分。

## 4. 避免

- 不使用纯黑 `#000000` 压扁面板层次；不把紫色铺成整屏背景。
