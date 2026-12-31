---
id: path-scrub
scope: scene
status: verified
energy: moderate
runtime: module
helpers: [deterministic.mjs]
tags: [native, solid, deterministic]
aliases: [path-scrub]
cases:
  - when: "旁白逐阶段解释职责"
    task: "游标沿连续轨迹分段停靠；见 #narration-stops"
    requires: [明确的旁白锚点, 获授权的输入数据]
    avoid: "无来源证据、长段精读和不适当的因果暗示"
    aliases: [path-scrub]
    sources: ["motion-list.md #path-scrub"]
summary: "旁白阶段轨迹与分段停靠；原生离线确定性模块"
---

# 旁白阶段轨迹与分段停靠

## 1. 触发信号与边界
旁白有明确的结构变化或证据递进时使用。
不将动画强度当作数据可信度，不把演示身份当作真实背书。
长段精读、法规条款与密集引用不使用运动主体。
保持主视觉与观众当前需要理解的语义一致。

## 2. 可调参数表
| 参数 | 类型/范围 | 默认与约束 |
| --- | --- | --- |
| data.stages | 阶段字符串数组 | 建议四站以内 |
| data.anchors | 秒数组 | 递增且留出停靠 |
| duration | 秒 | 至少站数×0.35 |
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
所有阶段采样自同一连续 SVG 曲线，不使用离散直线跳跃。
每站先停靠 0.35 秒，再平滑移动到下一旁白锚点。
默认锚点按可用时长均分，最后一站保留阅读间隙。
职责说明在对应站激活，其余降到 0.32 不透明度。
seek 使用绝对时间查当前区间，逆跳不会保留后站高亮。
调用方必须验证自定义 anchors 单调递增且间隔大于 0.35。
持续信号循环用 path-flow；只画线条用 svg-path-draw。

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

### narration-stops
检索覆盖：#path-scrub / path-scrub。
触发：旁白逐阶段解释职责。
执行：游标沿连续轨迹分段停靠。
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
检查输入长度与主题字号，优先减字而非缩小到不可读。
检查输入长度与主题字号，优先减字而非缩小到不可读。
检查输入长度与主题字号，优先减字而非缩小到不可读。
检查输入长度与主题字号，优先减字而非缩小到不可读。
