---
id: proof-takeover-chain
scope: scene
status: verified
energy: moderate
runtime: module
helpers: [kinetic-text.mjs, deterministic.mjs]
tags: [native, solid, deterministic]
aliases: [physical-takeover, proof-takeover, proof-logo-chain]
cases:
  - when: "旧方案被明确替代"
    task: "新对象撞飞旧对象；见 #physical-takeover"
    requires: [明确的旁白锚点, 获授权的输入数据]
    avoid: "无来源证据、长段精读和不适当的因果暗示"
    aliases: [physical-takeover, physical-displacement, motion-38]
    sources: ["motion-list.md#38", "proof-takeover-chain.md#physical-displacement"]
  - when: "滚词铺垫后只保留一个答案"
    task: "滚词结束后 Logo 撞入；见 #ticker-logo-takeover"
    requires: [明确的旁白锚点, 获授权的输入数据]
    avoid: "无来源证据、长段精读和不适当的因果暗示"
    aliases: [proof-takeover, ticker-takeover, motion-58]
    sources: ["motion-list.md#58", "proof-takeover-chain.md#ticker-takeover"]
  - when: "有来源的合作品牌背书"
    task: "解密标题、滚词、Logo、头像云和伙伴条；见 #logo-chain"
    requires: [明确的旁白锚点, 获授权的输入数据]
    avoid: "无来源证据、长段精读和不适当的因果暗示"
    aliases: [proof-logo-chain, motion-57]
    sources: ["motion-list.md#57", "proof-takeover-chain.md#logo-chain"]
summary: "滚词撞飞与品牌背书链；原生离线确定性模块"
---

# 滚词撞飞与品牌背书链

## 1. 触发信号与边界
旁白有明确的结构变化或证据递进时使用。
不将动画强度当作数据可信度，不把演示身份当作真实背书。
长段精读、法规条款与密集引用不使用运动主体。
保持主视觉与观众当前需要理解的语义一致。

## 2. 可调参数表
| 参数 | 类型/范围 | 默认与约束 |
| --- | --- | --- |
| mode | 默认碰撞 / logo-chain | 共存时禁用碰撞 |
| data.items | 字符串数组 | 滚词候选 |
| data.partners | 字符串数组 | 合作来源必须核实 |
| data.source | 字符串 | 引用与说明 |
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
默认分支保留 buildVerticalTicker 与原有碰撞轨迹。
接触发生在新对象边界遇到旧对象实测占位的位置。
logo-chain 使用固定字符表和离散时间索引解密，不读取随机状态。
滚词完成才让中心品牌稳定，之后出现头像与伙伴条。
所有头像只是示意缩写，不冒充真实用户肖像。
合作伙伴必须获得授权；指标必须携带时间窗、单位、数据源。
finiteWave 是有限数据脉冲，不可将节奏波动解释成业务增长。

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

<a id="physical-displacement"></a>
### physical-takeover
检索覆盖：#38 / physical-takeover。
触发：旧方案被明确替代。
执行：新对象撞飞旧对象。
交付前检查旁白与动作落点是否同步，来源说明是否可读。

<a id="ticker-takeover"></a>
### ticker-logo-takeover
检索覆盖：#58 / proof-takeover。
触发：滚词铺垫后只保留一个答案。
执行：滚词结束后 Logo 撞入。
交付前检查旁白与动作落点是否同步，来源说明是否可读。

<a id="logo-chain"></a>
### logo-chain
检索覆盖：#57 / proof-logo-chain。
触发：有来源的合作品牌背书。
执行：解密标题、滚词、Logo、头像云和伙伴条。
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
