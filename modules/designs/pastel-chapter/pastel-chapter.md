# 设计主题：pastel-chapter（粉彩换气章节底）

以淡彩柔和底色（浅蓝 / 浅粉 / 浅黄 / 浅紫）为章节内容页提供「换气」信号，同时完整保留常规信息卡与排版密度。源自 `v1`、`v4` 章节内容页（见 `modules/source-scene.md`）。

---

## 1. 配色

### 1.1 颜色角色

- **默认浅蓝底 `#d4ecfc → #cfe8f9`**：可按章节在 scene 级局部变量切为浅粉 `#fce4ec`、浅黄 `#fcf4cc` 或浅紫 `#ece4fc`。
- **纯白内容卡**：卡片保持 `#ffffff` + 清晰描边，避免低对比漂浮。
- **深墨高对比**：正文保持 `#242424` / `#555c66`，绝不在粉彩底放浅灰字。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #d4ecfc;  --c-card: #ffffff;  --c-surface: #eef6fc;  --c-border: #c5d9e8;
  --c-ink: #242424;     --c-ink2: #525c68;  --c-muted: #7f8c9a;
  --c-focus: #3b58e8;   --c-focus-tint: #e4edff;
  --c-info: #2a65b8;    --c-warning: #9a650c;  --c-danger: #c03a48;
  --c-positive: #287551;  --c-positive-solid: #348a62;  --c-positive-tint: #e2f2ea;  --c-positive-text: #1c573c;
  --c-highlight: #b57b1c; --c-done: #3b58e8;
  --c-chrome: #1f242c;  --c-chrome-ink: #ffffff;  --c-chrome-muted: #b0b9c6;  --c-chrome-active: #8cb8ff;
  --c-tile0: #e8f4fd;   --c-tile1: #d4ecfc;  --c-tile2: #fce4ec;  --c-tile3: #fcf4cc;  --c-tile4: #ece4fc;
  --ground: linear-gradient(135deg, #d4ecfc 0%, #cfe8f9 100%);
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/pastel-chapter-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "pastel-chapter-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 四色换气表（scene 级覆盖 `--ground` / `--c-canvas`）

| 章节变体 | 推荐 `--ground` | 适用搭配 |
|---|---|---|
| 浅蓝（默认） | `linear-gradient(135deg, #d4ecfc 0%, #cfe8f9 100%)` | 系统窗口、架构说明 |
| 浅粉 | `#fce4ec` | 对比页、体验亮点 |
| 浅黄 | `#fcf4cc` | 卡片网格、案例列举 |
| 浅紫 | `#ece4fc` | 概念升华、工具组合 |

## 4. 避免

- 相邻两章不重复使用同一种粉彩底；粉彩页上不再叠加晃眼动态渐变。
