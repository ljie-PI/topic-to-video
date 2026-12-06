# 设计主题：signal-white（白底信号图解）

近白高对比工程画布 + 粗黑标题 + 明亮蓝色主路径 + 极浅蓝灰面板；大量留白包围技术图示，信息直接落在纸面上。源自 `GLM` 白底全段（见 `modules/source-scene.md`）。

---

## 1. 配色

### 1.1 颜色角色

- **黑 / 蓝 / 浅蓝灰三级体系**：黑色正文、蓝色当前步骤与主路径、浅蓝灰按需分组容器。
- **语义克制**：绿只表提升与通过，红只表缺口与风险。
- **无网格清爽纸面**：不铺高对比满屏网格，面板几乎无阴影。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #f8fafc;  --c-card: #ffffff;  --c-surface: #edf3fa;  --c-border: #d5e1ee;
  --c-ink: #111820;     --c-ink2: #586577;  --c-muted: #8291a3;
  --c-focus: #226fd6;   --c-focus-tint: #e8f2ff;
  --c-info: #226fd6;    --c-warning: #9e6b0f;  --c-danger: #c74242;
  --c-positive: #198763;  --c-positive-solid: #1f9b73;  --c-positive-tint: #e3f5ee;  --c-positive-text: #126148;
  --c-highlight: #c9861a; --c-done: #198763;
  --c-chrome: #171d25;  --c-chrome-ink: #ffffff;  --c-chrome-muted: #9faab8;  --c-chrome-active: #62a5ff;
  --c-tile0: #eef4fb;   --c-tile1: #d4e6fc;  --c-tile2: #9cc4f7;  --c-tile3: #5796eb;  --c-tile4: #226fd6;
  --ground: #f8fafc;
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/signal-white-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "signal-white-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 排版与容器

- 封面大标题 `64–104px`（字重 700–800），场景主标题 `56–72px`，正文 `26–32px`，常规线 `1px`、焦点路径 `1.5–2px`，圆角 `10–16px`。
- 顶部常配黑色小胶囊章节标 + 双语主标题 + `1px` 细分隔线，底部常配居中深色字幕胶囊。

## 4. 避免

- 不铺重玻璃拟态、厚投影或满屏渐变；不把所有元素都染成焦点蓝。
