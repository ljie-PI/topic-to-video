---
id: mockup-overwhelm
scope: scene
status: verified
energy: high
runtime: module
helpers: [../shared/deterministic.mjs]
tags: [scene, deterministic, t11b, solid]
cases:
  - when: "多平台工具变为个人任务压力"
    task: "#56 多平台工具变为个人任务压力"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-56", "overwhelm"]
    sources: ["motion-list.md#56", "mockup-overwhelm.md#overwhelm"]
summary: "多平台界面过载痛点；离线确定性场景模块。"
---

# 多平台界面过载痛点

## 触发信号与边界
示意界面不是产品截图，不可作为功能存在或用户研究的证据。
需要真实产品证据时，应替换整段为归档截图或录屏。
人物用抽象圆形符号，不暗示特定真实用户。
默认文案仅展示视觉机制，不构成事实声明。

## 可调参数表
| 参数 | 默认 / 范围 | 约束 |
| --- | --- | --- |
| duration | 3.5s；建议 3.5–8s | 时间均为模块局部秒 |
| stage | 1920 × 1080 | 宿主等比缩放 |
| data.tasks | 八个默认任务 | 替换为已核实的用户工作流 |
| 任务数量 | 固定八个槽位 | 六到八个语义任务可重复归类 |
| --c-canvas | 主题背景 | 不写品牌色常量 |
| --c-ink / --c-ink2 | 主次文字 | 保证对比度 |
| --c-focus | 主题强调 | 实心块与重点文字 |
| --font-sans / --font-mono | 本地字体 | 不请求网络 |

## 承重 DOM 与通道分工
.center 固定叙事中心，不执行动画。
.window 独占窗口位移、缩放与淡出。
.avatar 独占人物显现与缩放。
.scatter 独占平台图标发散。
.pill 独占任务环位置与入场缩放。
所有图形 stroke: none；圆角和实心填色表达层次。
首拍以当前主体为中心，不为尚未出现的主体留槽。
未来元素使用绝对定位，不参与当前排版占位。

## 核心机制与协同接缝
### 局部时间与阶段
0–22%：实心窗口依次弹出，中心窗口从首帧完整呈现。
22–48%：平台图标向外散开，形成信息密度而非真实品牌墙。
48–68%：中心窗口收缩并淡化，圆形人物在同一锚点显现。
68–100%：八个任务胶囊从人物中心向椭圆环进入。
所有百分比均乘以 duration，便于旁白重新定时。
推荐保持动作顺序，只在阅读保持段增加时长。

<a id="overwhelm"></a>
### #56 · 多平台工具变为个人任务压力
此检索入口单独覆盖 motion-list.md#56。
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
import { init } from './mockup-overwhelm.mjs';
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
运行 tests/test_effects_t11b.py 中的 mockup-overwhelm 用例。
render-preview 用640×360、10fps、1.2秒验证非空与非静止。
deterministic 门禁比较正播与逆向跳转回同一局部秒的像素。
高清交付采用1920×1080、30fps、3.5秒真实H.264文件。
产物：plans/effect-renders/mockup-overwhelm.mp4。
MP4 只放本地产物目录，不加入 Git。
人工复核开场主体完整、核心字可读、动作无误裁切。
检查最终画面没有为未出现的内容保留空位。

### 改写检查
先替换语义数据，再按旁白锚点调整阶段，不把示例内容视为结论。

### 改写检查
先替换语义数据，再按旁白锚点调整阶段，不把示例内容视为结论。

### 改写检查
先替换语义数据，再按旁白锚点调整阶段，不把示例内容视为结论。
