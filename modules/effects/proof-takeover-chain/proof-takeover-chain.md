---
id: proof-takeover-chain
scope: scene
status: verified
energy: high
runtime: module
helpers: [../shared/kinetic-text.mjs, ../shared/deterministic.mjs]
tags: [scene, deterministic, t11b, solid]
cases:
  - when: "物理碰撞挤走退场"
    task: "#38 物理碰撞挤走退场"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-38", "physical-displacement"]
    sources: ["motion-list.md#38", "proof-takeover-chain.md#physical-displacement"]
  - when: "滚词铺垫后徽标撞飞旧语境"
    task: "#58 滚词铺垫后徽标撞飞旧语境"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-58", "ticker-takeover"]
    sources: ["motion-list.md#58", "proof-takeover-chain.md#ticker-takeover"]
summary: "滚词铺垫与物理撞飞；离线确定性场景模块。"
---

# 滚词铺垫与物理撞飞

## 触发信号与边界
共存方案禁止演成撞飞淘汰。
只有旁白明确表示替代、淘汰或清除旧负担才选用。
兼容多个工具时应使用并列布局，不表达排他关系。
默认文案仅展示视觉机制，不构成事实声明。

## 可调参数表
| 参数 | 默认 / 范围 | 约束 |
| --- | --- | --- |
| duration | 3.5s；建议 3.5–8s | 时间均为模块局部秒 |
| stage | 1920 × 1080 | 宿主等比缩放 |
| data.items | switching / waiting / busywork | 建议三条短痛点 |
| data.logo | ONE | 通用徽标文字，不伪装成品牌证据 |
| 受害者时长比例 | .45 | 必须保持40–50% |
| --c-canvas | 主题背景 | 不写品牌色常量 |
| --c-ink / --c-ink2 | 主次文字 | 保证对比度 |
| --c-focus | 主题强调 | 实心块与重点文字 |
| --font-sans / --font-mono | 本地字体 | 不请求网络 |

## 承重 DOM 与通道分工
.center 是固定的舞台锚点。
.victim 是旧文字整体碰撞父组。
.ticker 内部 track 仅负责垂直换词。
.hero 仅负责徽标水平入场。
.badge 仅负责入场结束后的呼吸缩放。
所有图形 stroke: none；圆角和实心填色表达层次。
首拍以当前主体为中心，不为尚未出现的主体留槽。
未来元素使用绝对定位，不参与当前排版占位。

## 核心机制与协同接缝
### 局部时间与阶段
0–50%：旧痛点垂直滚动，两次换词后短暂停留。
50–57%：徽标从右侧高速切入，尚未接触时旧组不动。
57–68%：接触后旧组加速向左撞飞并淡出。
68–78%：主角减速归中，撞飞已在入场时长的45%内完成。
78–100%：有限包络呼吸，结束返回静态中心。
所有百分比均乘以 duration，便于旁白重新定时。
推荐保持动作顺序，只在阅读保持段增加时长。

<a id="physical-displacement"></a>
### #38 · 物理碰撞挤走退场
此检索入口单独覆盖 motion-list.md#38。
调用时保持一个叙事焦点，不必叠加所有变体。
从上一阶段的最终中心与尺度接续，不重新猜测布局。
短内容可缩短停留，但不可移除因果动作与阅读间隙。

<a id="ticker-takeover"></a>
### #58 · 滚词铺垫后徽标撞飞旧语境
此检索入口单独覆盖 motion-list.md#58。
调用时保持一个叙事焦点，不必叠加所有变体。
从上一阶段的最终中心与尺度接续，不重新猜测布局。
短内容可缩短停留，但不可移除因果动作与阅读间隙。

### 初始化与测量
init 同步创建 paused timeline；ready 等待 document.fonts.ready。
依赖字体的 ticker 宽高或终端字符宽度在 setup 期实测。
播放期间不进行逐帧 DOM 测量，不以布局反馈驱动相机。
纯时间函数必须在任何跳转方向都完整重写属性。
闭式进度 c((t-start)/span) 在0与1两端钳制。
smoothstep 使用 p²(3−2p)，端点速度归零。
有限正弦由包络淡入淡出，不能改为无终点循环。

### 组合接缝
主题变量由宿主提供，本模块不覆盖全局 :root。
字幕属于独立轨道，保留底部阅读区域。
与上一镜拼接时先确认中心主体具有独立完整意义。
若下一镜取消，本镜仍应具有有效终态与可读叙事。
同一 DOM 的 transform 仅由一个明确的驱动拥有。
镜头、位移、交接和按压需要时用父子 wrapper 隔离。

## 可改写原生代码骨架
```js
import { init } from './proof-takeover-chain.mjs';
const instance = init(root, {
  params: {},
  data: {},
  duration: 3.5,
  gsap,
});
await instance.ready;
instance.seek(0);
instance.seek(2.1);
instance.seek(.3);
instance.destroy();
```
真实源码为同目录 html 和 mjs；静态 template 由宿主挂载。
不要在模板里加载外部字体、脚本或远程图片。
ready resolve 前不要截图，否则可能捕获未测量的布局。
destroy 杀死本地 timeline 并清空 root，不影响其它场景。

## Top 5 翻车点
1. 反向跳转残留：每个时间分支必须写回初始 opacity 和 transform。
2. transform 抢写：呼吸与按压不能落在同一个变形节点上。
3. 字体抖动：等待字体并开启 tabular-nums。
4. 遮罩漏画：viewport overflow:hidden，离场内容不能越过舞台。
5. 证据误读：示意文案不能充当真实产品结果或实测数据。

## 自动化与交付验收
运行 tests/test_effects_t11b.py 中的 proof-takeover-chain 用例。
render-preview 用640×360、10fps、1.2秒验证非空与非静止。
deterministic 门禁比较正播与逆向跳转回同一局部秒的像素。
高清交付采用1920×1080、30fps、3.5秒真实H.264文件。
产物：plans/effect-renders/proof-takeover-chain.mp4。
MP4 只放本地产物目录，不加入 Git。
人工复核开场主体完整、核心字可读、动作无误裁切。
检查最终画面没有为未出现的内容保留空位。
