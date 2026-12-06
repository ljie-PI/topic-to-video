# 设计主题：cream-orange（暖白纸 + 橙）

温和克制的讲义气质：纯白/暖米底配深墨正文与焦糖橙焦点；适合官方文档解读、系统方法论与长文拆解。源自 `v4`（见 `modules/source-scene.md`）。共享基线见 [`../designs.md`](../designs.md)。

---

## 1. 配色

### 1.1 颜色角色

- **焦点橙 `#c95404`**：仅标记当前焦点卡片描边、序号圆徽标、关键连线与核心大数字。
- **光晕式焦点**：以 `2px` 焦点描边 + 外圈 `6px --c-focus-tint` 替代重投影。
- **无阴影暖卡**：常规卡片采用 `#f4ece4` 暖米底 + `1px #e4e0da` 细边。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #fcfcfc;  --c-card: #f4ece4;  --c-surface: #efe5da;  --c-border: #e0d8ce;
  --c-ink: #242424;     --c-ink2: #635f5b;  --c-muted: #9a948e;
  --c-focus: #c95404;   --c-focus-tint: #fce4d0;
  --c-info: #2e6796;    --c-warning: #9e650a;  --c-danger: #b53a3a;
  --c-positive: #2d734f;  --c-positive-solid: #3a865f;  --c-positive-tint: #e4f1ea;  --c-positive-text: #20573b;
  --c-highlight: #d45c04; --c-done: #2d734f;
  --c-chrome: #211f1d;  --c-chrome-ink: #fcfcfc;  --c-chrome-muted: #b5aea8;  --c-chrome-active: #f28c38;
  --c-tile0: #f4ece4;   --c-tile1: #f9d5b8;  --c-tile2: #ed9c5e;  --c-tile3: #d45c04;  --c-tile4: #8c3800;
  --ground: #fcfcfc;
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/cream-orange-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "cream-orange-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 排版与章节变体

- 大标题推荐高字重（700–800）大号中文排版（64–72px）；标签行用橙色无衬线加宽字距；指标大数字 `72–96px` 橙色配 `26px` 说明。
- 章节内换气页可局部切换 `pastel-chapter`（粉/黄/紫）或权限/安全章节切换 `chalkboard-green`，主体章节仍回到 `#fcfcfc`。

## 4. 避免

- 不以橙色大面积铺底，不给暖卡叠加厚重黑投影。
