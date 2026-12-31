# 设计主题：neon-plum（暗梅霓虹技术图）

近黑梅紫底色、粉紫主轨迹、高对比白色大数字与重心后方柔和暗红环境微光，带舞台光的高级感，情绪先于细节；适合新品发布、科技快讯与年度回顾类选题。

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
  --c-chrome: #130d17;  --c-chrome-ink: #ffffff;  --c-chrome-muted: #9e8da8;  --c-chrome-active: #e66b9f;
  --cb-bg: transparent; --cb-border: none; --cb-shadow: none;
  --nb-bg: transparent; --nb-border-bottom: none; --nb-shadow: none;
  --el-radius: 0px; --el-border: none; --el-shadow: none;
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

## 3. 造型与排字语义规则

- 正文裸排，暗场高对比实心大色块承载重点，超大无框主角字配遮罩切面；不用假毛玻璃、碎细框或透明卡片。
- 真实证据干净承托，不切碎原图；可点击控件用短促下压，不给标题伪交互。
- 字幕极简透明无底，纯白字可加极轻文字微影（不是容器投影），实际背景保持 4.5:1；顶栏同样克制。
- 标题/正文 1.6×–2.2×，数字/标签 2.0×–3.0×；单点 120–136px 数字配 36–44px 说明。同章切场可用 `transitions/crossfade/`。

## 4. 避免

- 不做全屏粉色强发光或无语义装饰粒子；同一时刻不让多个大数字与密集图表互相抢焦。
