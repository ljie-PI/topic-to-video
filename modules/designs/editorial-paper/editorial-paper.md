# 设计主题：editorial-paper（米色纸张评测）

温暖米色纸张、暗红章节号、细灰分隔线与近直角白纸浏览器/评分卡；整体像排版克制的评测杂志而非后台仪表盘。源自 `QW` 全片（S01–S12，见 `modules/source-scene.md`）。

---

## 1. 配色

### 1.1 颜色角色

- **暖米纸面 `#eee9d8`**：极低对比自然明暗，无重复强网格。
- **暗红重点 `#a6463b`**：仅用于章节编号、当前模型分数、当前榜单行与印章式标尺。
- **直角纸卡**：圆角 `0–6px`、`1px` 灰线与克制右下投影。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #eee9d8;  --c-card: #f8f5eb;  --c-surface: #e5deca;  --c-border: #c6bea9;
  --c-ink: #29261f;     --c-ink2: #6b6558;  --c-muted: #948d7e;
  --c-focus: #a6463b;   --c-focus-tint: #ead9cf;
  --c-info: #486b82;    --c-warning: #9e6c1a;  --c-danger: #a6463b;
  --c-positive: #456b58;  --c-positive-solid: #567967;  --c-positive-tint: #e2ebe5;  --c-positive-text: #2e4d3e;
  --c-highlight: #a6463b; --c-done: #456b58;
  --c-chrome: #302d27;  --c-chrome-ink: #f8f5eb;  --c-chrome-muted: #b0aa9c;  --c-chrome-active: #d97a6e;
  --c-tile0: #f2ede0;   --c-tile1: #e5deca;  --c-tile2: #d9c2b8;  --c-tile3: #c2786d;  --c-tile4: #a6463b;
  --ground: radial-gradient(ellipse at 50% 40%, #f3efe2 0%, #eee9d8 70%, #e6dfc9 100%);
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/editorial-paper-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "editorial-paper-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 杂志排版基线

- 顶部通栏章节标：暗红编号 `28–36px` + 章节名 `22–28px` + `1px` 贯穿细线。
- 评分侧栏顶部暗红等宽大分数，下方普通榜单行使用中性灰条，仅当前模型用暗红条和 `--c-focus-tint` 底。

## 4. 避免

- 不使用现代大圆角、深色玻璃态或亮蓝科技风；不把整张榜单都染成红色。
