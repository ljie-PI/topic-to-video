# 设计主题：neon-plum（暗梅霓虹技术图）

近黑梅紫底色、粉紫主轨迹、高对比白色大数字与重心后方柔和暗红环境微光；适合大模型发布与训练/推理机制深度解读。源自 `MM` 主体段落（见 `modules/source-scene.md`）。

---

## 1. 配色

### 1.1 颜色角色

- **近黑梅紫底 `#0c0710`**：重心后方叠加 `8–18%` 暗红紫径向微光，画布边缘保持沉暗。
- **粉紫主焦 `#e66b9f`**：当前数据轨迹、高亮基准列与核心折线；辅助对照线使用低亮灰紫。
- **独立章节进度色**：底部五段式章节条可用陶土橙 `#bd7250`（对应 `--c-highlight`），与粉色数据焦点分层。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #0c0710;  --c-card: #17101d;  --c-surface: #241629;  --c-border: #51324f;
  --c-ink: #f4eef5;     --c-ink2: #a797b1;  --c-muted: #786685;
  --c-focus: #e66b9f;   --c-focus-tint: #3a1c35;
  --c-info: #aa91d7;    --c-warning: #f0a36f;  --c-danger: #f08191;
  --c-positive: #77cfa8;  --c-positive-solid: #5ec096;  --c-positive-tint: #18362c;  --c-positive-text: #a9edd0;
  --c-highlight: #bd7250; --c-done: #77cfa8;
  --c-chrome: #130d17;  --c-chrome-ink: #f4eef5;  --c-chrome-muted: #9e8da8;  --c-chrome-active: #e66b9f;
  --c-tile0: #29182e;   --c-tile1: #452142;  --c-tile2: #75325d;  --c-tile3: #b34d7d;  --c-tile4: #0c0710;
  --ground: radial-gradient(ellipse at 50% 42%, rgba(168, 56, 102, 0.18) 0%, rgba(28, 13, 34, 0.5) 45%, #0c0710 78%), #0c0710;
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/neon-plum-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "neon-plum-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 图解与节奏

- 大数字 `64–112px`（字重 `650–750`），常规结构用暗紫 `1px` 细线，当前激活流提亮至 `1.5–2px` 粉紫。
- 卡片薄而少，圆角 `8–16px`，靠透明度与线宽分层而非厚阴影；同章切场优先配合 `transitions/content-dissolve/`。

## 4. 避免

- 不做全屏粉色强发光或无语义装饰粒子；同一时刻不让多个大数字与密集图表互相抢焦。
