---
id: terminal-demo
scope: scene
status: verified
energy: [moderate, high]
runtime: module
helpers: [kinetic-text.mjs, camera.mjs]
tags: [scene, deterministic, t11b, solid]
cases:
  - when: "解密标题转横摇打字演示"
    task: "#49 解密标题转横摇打字演示"
    requires: [short-copy, local-timeline]
    avoid: "密集精读与未经核实的运行结果"
    aliases: ["motion-49", "decode-pan"]
    sources: ["motion-list.md#49", "terminal-demo.md#decode-pan"]
  - when: "本地CLI提示词逐字演示"
    task: "#8 Claude CLI风格倾斜终端打字"
    requires: [local-copy, reviewed-output]
    avoid: "真实命令执行与远端文案提交"
    aliases: [motion-8, cli-tilt]
    sources: ["motion-list.md#8", "terminal-demo.md#cli-tilt"]
summary: "解密标题横摇与本地CLI倾斜打字；离线确定性模块。"
---

# 解密标题横摇打字演示

## 触发信号与边界
解密是文字视觉比喻，不进行任何密码学计算。
命令、输出明确标记示意，不冒充真实运行日志。
法规精读与长输出应使用平视静态终端而非横摇。
默认文案仅展示视觉机制，不构成事实声明。

## 可调参数表
| 参数 | 默认 / 范围 | 约束 |
| --- | --- | --- |
| duration | 3.5s；建议 3.5–8s | 时间均为模块局部秒 |
| stage | 1920 × 1080 | 宿主等比缩放 |
| data.concept | AUTOMATE | 建议不超过12个字符 |
| data.command | studio render 示例 | 展示文字，永不执行 |
| tracking | 0–180px | 由真实字体测量宽度裁定 |
| --c-canvas | 主题背景 | 不写品牌色常量 |
| --c-ink / --c-ink2 | 主次文字 | 保证对比度 |
| --c-focus | 主题强调 | 实心块与重点文字 |
| --font-sans / --font-mono | 本地字体 | 不请求网络 |

## 承重 DOM 与通道分工
.viewport 只裁切，不参与动画。
.strip 是横摇与光标追踪唯一镜头，禁止嵌套第二镜头。
.concept 内部视差仅为内容位移，不负责视口变换。
.terminal 为深色实心终端，不作为第二相机。
.typed 由离散打字表更新文字，.cursor 用方波闪烁。
所有图形 stroke: none；圆角和实心填色表达层次。
首拍以当前主体为中心，不为尚未出现的主体留槽。
未来元素使用绝对定位，不参与当前排版占位。

## 核心机制与协同接缝
### 局部时间与阶段
0–34%：核心概念词逐字3D翻牌，固定种子字符稳定。
34–56%：单一strip横摇一个1920px画幅。
56–60%：预留短暂的视觉重新定位阅读时间。
60–87%：离散状态表逐字输入命令。
62–87%：相同strip继续进行有限光标跟随。
88–94%：输出显现；其余时间留给结果阅读。
所有百分比均乘以 duration，便于旁白重新定时。
推荐保持动作顺序，只在阅读保持段增加时长。

<a id="decode-pan"></a>
### #49 · 解密标题转横摇打字演示
此检索入口单独覆盖 motion-list.md#49。
调用时保持一个叙事焦点，不必叠加所有变体。
从上一阶段的最终中心与尺度接续，不重新猜测布局。
短内容可缩短停留，但不可移除因果动作与阅读间隙。

<a id="cli-tilt"></a>
### #8 · 本地 CLI 微倾终端
params.mode='cli-tilt'选择独立倾斜终端，不改变默认#49模式。
data.prompt或data.command提供输入，data.output提供确定性输出。
终端实心深色外框，父层perspective，终端独占rotateX/Y。
0–62%逐字输入，66–92%显露输出，末尾留阅读保持。
文字只作本地展示，绝不执行命令或向远端发送文案。
输出明确是示意，不冒充已运行的测试或真实工具日志。
光标由局部秒方波驱动，没有CSS常驻动画。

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
import { init } from './terminal-demo.mjs';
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
运行 tests/test_effects_t11b.py 中的 terminal-demo 用例。
render-preview 用640×360、10fps、1.2秒验证非空与非静止。
deterministic 门禁比较正播与逆向跳转回同一局部秒的像素。
高清交付采用1920×1080、30fps、3.5秒真实H.264文件。
产物：plans/effect-renders/terminal-demo.mp4。
MP4 只放本地产物目录，不加入 Git。
人工复核开场主体完整、核心字可读、动作无误裁切。
检查最终画面没有为未出现的内容保留空位。

### 改写检查
先替换语义数据，再按旁白锚点调整阶段，不把示例内容视为结论。

### 改写检查
先替换语义数据，再按旁白锚点调整阶段，不把示例内容视为结论。
