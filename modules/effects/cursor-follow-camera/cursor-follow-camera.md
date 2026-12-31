---
id: cursor-follow-camera
scope: technique
status: verified
energy: moderate
runtime: module
helpers: [camera.mjs]
tags: [camera, viewport, focus, deterministic]
cases:
  - when: "长命令或搜索语句需要在输入时持续可见"
    task: "光标追踪虚拟镜头"
    requires: [bounded-stage, loaded-fonts, paused-timeline]
    avoid: [dense-reading, competing-camera]
    aliases: [camera-cursor-tracking]
    sources:
      - "hyperframes-motion/rules/camera-cursor-tracking.md"
summary: "光标追踪虚拟镜头；实测坐标，离线渲染，可逆局部秒。"
---

# 光标追踪虚拟镜头
覆盖：#22。

## 1. 触发信号与边界
- 适用：长命令或搜索语句需要在输入时持续可见。
- 总览应先让观众建立方向感，再进入焦点。
- 禁用于逐行精读、密集条款或同时存在第二个主镜头的场景。
- 保留字幕安全区；文字必须可读，不能靠剧烈缩放掩盖排版。

## 2. 参数与数据契约
| 字段 | 默认值 | 约束与用途 |
| --- | --- | --- |
| duration | 4 秒 | 正数；所有时间按比例缩放 |
| params.width | 1920 | 根舞台逻辑宽度；演示针对全高清 |
| params.height | 1080 | 根舞台逻辑高度 |
| params.mode | target | target-zoom 可选择 viewport |
| params.scale | 2.15 | target-zoom 受 maxScale 限制 |
| params.drift | false | multi-phase-camera 开启 7px 有限波形 |
| data.text | 内置命令 | cursor-follow-camera 支持替换输入 |
| gsap | 调用方注入 | 禁止加载外部运行时 |

- 所有颜色读取 var(--c-*)，不复制参考视频色号。
- 字体读取 var(--font-sans) 与 var(--font-mono)。
- 图形为实心块，stroke: none，不依赖边框分隔。
- 圆角与留白维持主次层级；弱化次要卡片而不是增加装饰。
- data = {} 可直接获得完整默认演示。

## 3. 承重 DOM 与通道所有权
```text
#root [position:relative; overflow:hidden]
  ├─ camera / outer [舞台大小、中心原点]
  │   └─ inner / drift / world [内容坐标]
  │       └─ card / input / typed [实心内容]
  └─ footer / vignette [屏幕空间叠层]
```
- world 只负责横移；typed 只负责字符；cursor 只负责局部秒闪烁。
- wrapper 在测量前必须没有动画变换。
- 每个通道只能有一个 owner，避免两条 tween 同时抢写 transform。
- 摄像机与世界共享舞台原点，不能擅自增加居中 translate。
- 屏幕空间标签不跟着世界缩放，保证阅读定位。
- multi-phase-camera 的 vignette 是 camera 的兄弟，不能放到内部。
- overflow:hidden 属于最外层视口，不能剪掉镜头前景内部元素。

## 4. 核心机制与 Seams
1. 坐标关系：平移量为 -max(0, cursorX - anchorX)，前半段不改变 world。
2. init 同步返回实例，异步 ready 等待 document.fonts.ready。
3. setup 完成真实布局测量，再注册 paused timeline。
4. 测量结果缓存；播放和 seek 不触发布局读取。
5. 模块只操作 root 内节点，不使用全局选择器。
6. 时间全为局部秒，调用方决定挂载到总片的哪个时间段。
7. 不使用墙上时钟、无限循环或不受控随机数。
8. 任意 seek 顺序必须回到同一确定性画面。
9. 字符序列按 Unicode code point 拆分，不拆坏代理对。
10. 跟随位移与打字共用同一组时间点。
11. 光标追踪前半段 world 始终为零位移。
12. 字体测量异常时清空跟随 stops，保持固定构图继续打字。
13. target 的测量包含真实宽高，不以假定的网格列宽推断中心。
14. maxScale 由目标尺寸和舞台 headroom 联合限制。
15. 单点聚焦停稳后再复位，不连续折返制造眩晕。
16. 视口变体复用同一世界，逐点平移而非复制卡片切换。
17. 三阶段镜头之间留短阅读间隙，避免每一帧都在运动。
18. finiteWave 有明确 duration 包络，首尾归零。
19. drift 写独立 wrapper，不污染三段主镜头的插值。
20. destroy 即便发生在字体 ready 之前也不会重新注册动画。

### 字体实测与光标锁定
- 命令栏 left=160，padding=62；提示符和光标间隙由静态 DOM 提供。
- 字号 64px，字体 var(--font-mono)，输入栏宽 4400px。
- 字符帧 at=d×(.08+.84×i/N)，总长 N 按 code point 计算。
- setup 创建隐藏 probe，继承输入栏字体与 white-space:pre。
- 每个前缀仅在 setup 测一次宽度，随后立即移除 probe。
- 舞台 CSS 缩放通过 logicalWidth / stageRect.width 抵消。
- 默认锚点为 284 + 第半程前缀的逻辑宽度。
- at<.5d 不生成跟随 stop，保留前半段的静止构图。
- 每个后半程 stop 的 x 为 max(0,284+prefixWidth-anchor)。
- buildCursorFollowCamera 内部取负号，切勿在传入前再反号。
- stop 时长 .84d/N，与字符节拍一致，ease:none 避免每字急停。
- 字符是离散显示，镜头在相邻字符之间连续插值。
- buildDiscreteTyping 根据时间重建文本，逆跳不会多留后续字符。
- 闪烁由局部时间计算，没有 CSS animation 时钟。
- probe 测量为零或舞台缩放非法时，清空 stops 并保持 typing。
- 自定义长文应控制在单条命令长度；正文精读不属于该镜头职责。

## 5. 原生代码接入骨架
```js
const text = await (await fetch(moduleHtml)).text();
const doc = new DOMParser().parseFromString(text, 'text/html');
host.append(doc.querySelector('template').content.cloneNode(true));
const { init } = await import(moduleJs);
const root = host.querySelector('#root');
const instance = init(root, {
  params: { width: 1920, height: 1080 },
  data: {},
  duration: 4,
  gsap,
});
await instance.ready;
instance.seek(0);
instance.seek(2);
instance.seek(0.5);
instance.destroy();
```
- 示例 URL 由宿主本地解析，不通过 CDN 导入 GSAP。
- timeline 暴露给高级组合；seek 同时驱动附属确定性渲染。
- teardown kill 时间线，移除运行期节点和样式，恢复原始模板。
- 宿主自行卸载 root；模块不删除宿主拥有的外层节点。

## 6. Top 5 翻车点与验收
1. **坐标符号**：双层 T=-offset 与单层 T=-scale×offset 不能混用。
2. **字体时机**：未等 ready 的测量会在最终字体加载后偏离目标。
3. **通道冲突**：漂移与主镜头不能对同一 transform 各写一遍。
4. **屏幕遮罩**：vignette 放进 camera 会随缩放裁切并露出边缘。
5. **残留状态**：逆跳、重复挂载与 setup 中途销毁均需覆盖。

### 自动化与真实视频证据
- 测试入口：tests/test_effects_t08.py。
- Chrome 正向、反向、乱序 seek 快照必须一致。
- destroy 后 DOM 必须恢复静态模板，不能残留 probe。
- 非对称 target 聚焦时，中心误差不超过一个逻辑像素。
- preview 使用本地浏览器逐帧截图及 ffmpeg 编码。
- 低分辨率回归：1.2 秒、10fps、640×360。
- 交付视频：3 秒、30fps、1920×1080，存放 gitignored renders。
- 检查 ffprobe_valid / deterministic / non_static / non_blank 全为 true。
- MP4 不能加入 Git；仅提交模板、模块、配方和测试。

### 编辑建议
- 修改标签优先改变 data，而不是重写镜头数学。
- 增加内容先验证测量，再扩大 scale，最后调整时长。
- 加快节奏不能取消首次建立构图和末尾阅读停留。
- 禁止 CSS infinite；光标闪烁也必须由局部秒决定。
- 零依赖离线模板便于主题替换与并行帧采样。
