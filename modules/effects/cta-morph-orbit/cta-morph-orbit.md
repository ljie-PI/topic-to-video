---
id: cta-morph-orbit
scope: scene
status: verified
energy: high
runtime: module
helpers: [../shared/markers.mjs, ../shared/deterministic.mjs]
tags: [scene, deterministic, t11b, solid]
cases:
  - when: "同中心缩放交换"
    task: "#39 同中心缩放交换"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-39", "center-scale-swap"]
    sources: ["motion-list.md#39", "cta-morph-orbit.md#center-scale-swap"]
  - when: "有限呼吸悬浮"
    task: "#40 有限呼吸悬浮"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-40", "finite-breath"]
    sources: ["motion-list.md#40", "cta-morph-orbit.md#finite-breath"]
  - when: "Logo 变形 CTA 按钮点击"
    task: "#50 Logo 变形 CTA 按钮点击"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-50", "morph-press"]
    sources: ["motion-list.md#50", "cta-morph-orbit.md#morph-press"]
  - when: "图标3D环绕坍缩演示"
    task: "#51 图标3D环绕坍缩演示"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-51", "orbit-collapse"]
    sources: ["motion-list.md#51", "cta-morph-orbit.md#orbit-collapse"]
summary: "同中心形变与环绕坍缩 CTA；离线确定性场景模块。"
---

# 同中心形变与环绕坍缩 CTA

## 触发信号与边界
中性报道无行动引导时不补营销 CTA。
演示卡仅为示意结果，真实产品演示必须换为授权素材。
同中心缩放交换可以单独用于非营销概念替换。
默认文案仅展示视觉机制，不构成事实声明。

## 可调参数表
| 参数 | 默认 / 范围 | 约束 |
| --- | --- | --- |
| duration | 3.5s；建议 3.5–8s | 时间均为模块局部秒 |
| stage | 1920 × 1080 | 宿主等比缩放 |
| params.mode | morph-press / orbit-collapse | 默认 morph-press |
| data.cta | Try the demo | 仅有真实行动目的时提供 |
| data.logo | GO | 只作示意标识 |
| --c-canvas | 主题背景 | 不写品牌色常量 |
| --c-ink / --c-ink2 | 主次文字 | 保证对比度 |
| --c-focus | 主题强调 | 实心块与重点文字 |
| --font-sans / --font-mono | 本地字体 | 不请求网络 |

## 承重 DOM 与通道分工
.hero 独占徽标呼吸与退出。
.cta 仅负责同中心交接缩放。
.button 仅由点击 helper 控制按压，不与父层抢写。
.icon-pos 负责闭式公转、深度缩放与坍缩。
.overlay 是不受任何镜头缩放影响的光标层。
.demo 独占结果卡缩放显现。
所有图形 stroke: none；圆角和实心填色表达层次。
首拍以当前主体为中心，不为尚未出现的主体留槽。
未来元素使用绝对定位，不参与当前排版占位。

## 核心机制与协同接缝
### 局部时间与阶段
morph-press：首拍徽标居中，有限呼吸只作用于独立父层。
25–42%：同中心缩小旧主体、放大新按钮，形成重叠交接。
40–62%：光标抵达，62%同一时刻触发物理按压。
orbit-collapse：类别图标以深度缩放绕按钮公转。
67–83%：点击释放后，半径与图标尺度同时归零。
80–94%：坍缩末段叠入产品演示卡，形成能量转移。
所有百分比均乘以 duration，便于旁白重新定时。
推荐保持动作顺序，只在阅读保持段增加时长。

<a id="center-scale-swap"></a>
### #39 · 同中心缩放交换
此检索入口单独覆盖 motion-list.md#39。
调用时保持一个叙事焦点，不必叠加所有变体。
从上一阶段的最终中心与尺度接续，不重新猜测布局。
短内容可缩短停留，但不可移除因果动作与阅读间隙。

<a id="finite-breath"></a>
### #40 · 有限呼吸悬浮
此检索入口单独覆盖 motion-list.md#40。
调用时保持一个叙事焦点，不必叠加所有变体。
从上一阶段的最终中心与尺度接续，不重新猜测布局。
短内容可缩短停留，但不可移除因果动作与阅读间隙。

<a id="morph-press"></a>
### #50 · Logo 变形 CTA 按钮点击
此检索入口单独覆盖 motion-list.md#50。
调用时保持一个叙事焦点，不必叠加所有变体。
从上一阶段的最终中心与尺度接续，不重新猜测布局。
短内容可缩短停留，但不可移除因果动作与阅读间隙。

<a id="orbit-collapse"></a>
### #51 · 图标3D环绕坍缩演示
此检索入口单独覆盖 motion-list.md#51。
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
import { init } from './cta-morph-orbit.mjs';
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
运行 tests/test_effects_t11b.py 中的 cta-morph-orbit 用例。
render-preview 用640×360、10fps、1.2秒验证非空与非静止。
deterministic 门禁比较正播与逆向跳转回同一局部秒的像素。
高清交付采用1920×1080、30fps、3.5秒真实H.264文件。
产物：plans/effect-renders/cta-morph-orbit.mp4。
MP4 只放本地产物目录，不加入 Git。
人工复核开场主体完整、核心字可读、动作无误裁切。
检查最终画面没有为未出现的内容保留空位。
