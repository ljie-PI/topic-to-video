# 设计主题：blueprint-sketch（蓝图线稿）

深海军蓝工程制图纸配 48px/240px 双层细网格、白色等距/正交线稿与暖黄编号引线；用于讲义或产品片中的结构拆解与硬件清单章节。源自 `v2` 技术章节（见 `modules/source-scene.md`），与高密度数据流蓝图 `blueprint-grid` 独立区分。

---

## 1. 配色

### 1.1 颜色角色

- **工程图纸底**：`#1c4474` 深蓝底 + 48px 浅白细网格。
- **白色线稿结构**：主体轮廓 `1.5–2px` 浅白细线 + `6–10%` 半透明白内填。
- **暖黄编号点睛**：`#ffd27a` 仅用于编号徽标与关键参数值。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #1c4474;  --c-card: #224d82;  --c-surface: #163a66;  --c-border: #557ca8;
  --c-ink: #eaf2ff;     --c-ink2: #a9c2e4;  --c-muted: #7b9bc4;
  --c-focus: #ffd27a;   --c-focus-tint: #2a5588;
  --c-info: #89c4ff;    --c-warning: #f4b494;  --c-danger: #f28b82;
  --c-positive: #74d9a6;  --c-positive-solid: #5ec793;  --c-positive-tint: #1d5162;  --c-positive-text: #b7f5d4;
  --c-highlight: #ffd27a; --c-done: #89c4ff;
  --c-chrome: #102540;  --c-chrome-ink: #eaf2ff;  --c-chrome-muted: #93b0d4;  --c-chrome-active: #ffd27a;
  --c-tile0: #2b5a91;   --c-tile1: #234c7d;  --c-tile2: #1c4474;  --c-tile3: #15355c;  --c-tile4: #0e2542;
  --ground: repeating-linear-gradient(0deg, rgba(234, 242, 255, 0.10) 0 1px, transparent 1px 48px), repeating-linear-gradient(90deg, rgba(234, 242, 255, 0.10) 0 1px, transparent 1px 48px), #1c4474;
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/blueprint-sketch-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "blueprint-sketch-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 版式与图形

- 常见构图为左栏 35–40% 材料/步骤清单 + 右侧 60–65% 线稿结构图，顶部保持与主主题统一的白色眉标与标题。
- 实拍或三维渲染图以圆角卡片嵌入，带 `1px` 浅白细框；引线用 `1.5px` 白线加端点小圆。

## 4. 避免

- 不堆叠大片不透明白卡破坏蓝图质感；网格必须明显弱于主体线稿。
- 暖黄强调色不铺大面。
