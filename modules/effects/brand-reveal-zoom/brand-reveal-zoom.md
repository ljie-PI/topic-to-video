---
id: brand-reveal-zoom
scope: scene
status: verified
energy: moderate
runtime: module
helpers: [camera.mjs, deterministic.mjs]
tags: [native, solid, deterministic]
aliases: [brand-reveal-assemble-zoom, logo-reveal]
cases:
  - when: "品牌发布开头"
    task: "副文案汇编后镜头推进；见 #brand-opener"
    requires: [明确的旁白锚点, 获授权的输入数据]
    avoid: "无来源证据、长段精读和不适当的因果暗示"
    aliases: [brand-reveal-assemble-zoom]
    sources: ["motion-list.md #47"]
  - when: "片尾品牌签名"
    task: "分片汇合、标语与网址定版；见 #brand-outro"
    requires: [明确的旁白锚点, 获授权的输入数据]
    avoid: "无来源证据、长段精读和不适当的因果暗示"
    aliases: [logo-reveal]
    sources: ["motion-list.md #96"]
summary: "品牌汇编推镜与片尾定版；原生离线确定性模块"
---

# 品牌汇编推镜与片尾定版

## 1. 触发信号与边界
旁白有明确的结构变化或证据递进时使用。
不将动画强度当作数据可信度，不把演示身份当作真实背书。
长段精读、法规条款与密集引用不使用运动主体。
保持主视觉与观众当前需要理解的语义一致。

## 2. 可调参数表
| 参数 | 类型/范围 | 默认与约束 |
| --- | --- | --- |
| mode | opener / outro | 默认 opener |
| data.logo | 品牌短名 | 必须获授权 |
| data.tagline | 标语 | 一行 |
| data.url | 网址 | 不自动联网 |
| duration | 有限正数 | 由宿主注入，秒 |
| 颜色 | CSS variables | --c-canvas / --c-ink / --c-ink2 / --c-focus |
| 字体 | CSS variables | --font-sans |
| 圆角 | CSS variables | --radius-card |

## 3. 承重 DOM 与通道
```text
#root  [固定 1920×1080，overflow hidden]
 ├─ heading  [只负责标题，不跟随镜头]
 ├─ graphics [SVG 路径 / 实心内容]
 │   ├─ position [局部坐标或外层 camera]
 │   └─ entry    [缩放、淡入，互不抢 transform]
 └─ note      [来源与免责声明，不被放大]
```
主题只控制颜色、字体和造型，参数只控制语义与运动。
路径允许语义描线，节点和 Logo 均为实心无边框。

## 4. 核心机制与协同接缝
camera wrapper 独占全局 scale，Logo wrapper 独占有限浮动。
buildMultiPhaseCamera 连接 0.8→1.08→1 的三段镜头。
opener 副文案先建立上下文，在中心品牌出现时退出。
outro 四个实心象限从不同方向汇合，再揭示完整字标。
品牌尺寸默认 440×270，不让字标占满 1920 宽画面。
推镜最大值 1.08，确保主题品牌安全区不被截断。
有限浮动使用 finiteWave，在两端精确归零。

### 初始化与测量
1. init 只接收当前 root，绝不查询其他场景。
2. await document.fonts.ready 后再安装 timeline。
3. SVG getTotalLength 在 setup 期缓存，不逐帧重测。
4. 字体尺寸需要自适应时，只在 setup 测一次边界。
5. 播放期只查局部秒，禁止读取实际时钟。
6. 反向 seek 必须覆盖 opacity、transform 与高亮状态。

### 时间与缓动
入场使用归一化 smoothstep，两个端点速度为零。
数据计数与空间位移共享同一局部时间基准。
结束至少留 0.2 秒阅读余量；阶段游标停靠至少 0.35 秒。
宿主压缩时长之前须检查语义停顿，不能机械挤压站点。
动画只执行有限轮次，不依赖 ticker 外部回调。

### brand-opener
检索覆盖：#47 / brand-reveal-assemble-zoom。
触发：品牌发布开头。
执行：副文案汇编后镜头推进。
交付前检查旁白与动作落点是否同步，来源说明是否可读。

### brand-outro
检索覆盖：#96 / logo-reveal。
触发：片尾品牌签名。
执行：分片汇合、标语与网址定版。
交付前检查旁白与动作落点是否同步，来源说明是否可读。

## 5. 可改写原生代码骨架
```js
export function init(root, { params, data, duration, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  let dead = false;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    // 缓存节点、路径长度和排版测量。
    // 安装有限时长的 fromTo；使用 absolute local time。
    timeline.seek(0, false);
  });
  return { timeline, ready,
    seek(t) { if (!dead) timeline.seek(t, false); },
    destroy() { dead = true; timeline.kill(); root.replaceChildren(); }
  };
}
```
可运行实现见同目录 .html 与 .mjs，不需要远程脚本。
模板只提供本场景样式和静态容器，动态列表使用 textContent。

## 6. Top 5 翻车点与验收
1. 数字跳宽：必须使用 tabular-nums，避免计数造成布局抖动。
2. 主题丢失：不得把品牌原片颜色硬编码到组件。
3. 路径偏离：点与线必须读取同一 SVG 坐标系。
4. 逆跳残影：每次 render 都写完整状态，不追加历史位移。
5. 资源泄漏：destroy 杀 timeline，清空 root，等待字体后检查 dead。

### 交付检查
- 用真实浏览器检查初始、高潮、结束三个构图。
- 小分辨率预览检查帧间差和非空画面。
- 高清输出 1920×1080，30fps，三秒可播放 MP4。
- 顺播、逆跳和随机跳转相同秒必须得到相同像素。
- 不提交视频到 git；产物放 plans/effect-renders。
- 不把示例数据用于真实商业或科学结论。
- 标题、节点、说明应在安全区，不裁掉关键文字。
- 无 CDN、无全局 timeline、无无限循环。
