---
id: lower-thirds-social
scope: scene
status: verified
energy: moderate
runtime: module
helpers: []
tags: [overlay, native, annotation]
cases:
  - when: "A name. A role. Room to read."
    task: "Four native surfaces · one subtitle-safe contract"
    requires: [local-scene]
    avoid: "未经核实的事实、统计与来源"
    aliases: [lower-thirds-social]
    sources: []
summary: "Four native surfaces · one subtitle-safe contract"
---
# lower-thirds-social

## 1. 触发信号与边界
适用于需要把叙事焦点固定在画面对象、身份或来源上的段落。
不以动效替代证据，不把演示输入当成真实识别或互动统计。
优先选择一个信息中心，避免同时叠加多个相互争抢的注释。
字幕、来源和图形由父级画面统一排期；本模块不管理音频。

## 2. 可调参数表
| 字段 | 默认 / 范围 | 用途 |
| --- | --- | --- |
| duration | 3 秒，正数 | 全部时间按比例缩放 |
| params.width / height | 1920 / 1080 | 设计坐标约定，父容器负责预览缩放 |
| --c-canvas | 主题注入 | 全景底色 |
| --c-card | 主题注入 | 实心卡片 |
| --c-focus | 主题注入 | 追踪角、注释和重点 |
| --c-ink / --c-ink2 | 主题注入 | 主次文字 |
| --c-muted | 主题注入 | 来源与辅助说明 |
| --font-sans | 主题注入 | 正文和标题 |
| --font-mono | 主题注入 | 刻度和元信息 |
| --el-radius | 主题注入 | 表面圆角 |

### 此效果的数据契约
variant：lower-third、callout-pin、social-card、macos-toast 四种有限枚举。
reservedBottom：字幕预留区像素，高度默认 150，安全间隔另加 32px。
name/role/handle：由 data 提供，均以 textContent 写入，禁止 HTML 注入。
人名条遮罩独占裁切，内部 card 独占横移，badge 独占缩放。
社媒形态仅表示通知或身份 UI；展示真实社媒原文时路由 news-tweet-cards。
macOS 形态只借用通知卡片层级，不复制品牌标志或系统私有资源。
字幕区归父画面调度；本组件仅在预留边界上方放置，不覆盖字幕。

## 3. 承重 DOM 与渲染分层树
```text
#root  固定设计坐标与全景裁切
├─ eyebrow / h1 / deck  静态编辑说明
└─ stage / viewport / asset / post  主效果容器
   ├─ object / screen / card  视觉主体
   ├─ overlay / annotations  与主体同坐标注释
   └─ source / label  阅读信息
```
父级 host 只负责整体输出尺寸缩放，不应再次改变内部目标相对位置。
图形都采用填充形状，禁止给卡片加一圈描边伪造层次。
层级靠实心主题色差表达，不依赖外部图片纹理。
可交互产品中应另由宿主提供键盘和辅助技术阅读顺序。

## 4. 核心机制与协同接缝
### Setup 阶段
1. 宿主克隆同名 HTML 中的 template 到独立根节点。
2. 调用 init 并传入本地 gsap 实例。
3. ready 等待 document.fonts.ready，确保文字测量稳定。
4. 必要时读取一次 getBoundingClientRect，建立本地锚点。
5. 将时间轴定位到零，才允许宿主开始采样。
### 时间坐标
所有 at 和 duration 均使用局部秒，不读取墙上时钟。
输入总时长 D 时，入场约占前 0.3D，高亮与标注随后接入。
长镜头后半段保留阅读间隙，不强迫循环回到初态。
小于标准镜头的测试时长仍应包含可见的真实位置变化。
### 确定性
顺播、倒序和随机 seek 均从 timeline 的固定初值求值。
文本始终来自输入与明确标注的默认数据，不在更新回调抓取网络。
有状态数字使用 fromTo 的显式起始值，确保逆向跳转可恢复。
手绘随机感来自共享 helper 的固定种子，不来自运行时随机数。
### 合成接缝
摄像机和标注必须共用同一局部坐标系。
若父级重新裁切画面，先重建实例并重新测量，而非逐帧追测。
图像生产流程先归档再定位，避免渲染阶段 URL 内容变化。
来源文本与原文同时入场，不可晚到导致短暂误归属。

## 5. 可改写原生代码骨架
```js
import { init } from './lower-thirds-social.mjs';
// template 已挂载；gsap 由宿主离线提供。
const instance = init(root, {
  params: {},
  data: {},
  duration: 3,
  gsap,
});
await instance.ready;
instance.seek(0.9);
instance.seek(0.2);
instance.seek(2.4);
instance.destroy();
```
### 生命周期契约
init 不自动播放，不创建全局 timeline 注册表。
返回 timeline 供高级宿主集成，同时暴露 seek(t)。
seek 将时间限制在 [0, duration] 内，更新回调不能被抑制。
destroy 杀死时间轴并清空根节点，重复调用安全。
ready 之前销毁将跳过 setup，宿主仍应等待 ready 再 seek。
根节点销毁后由宿主重新克隆 template，不复用空根初始化。
默认数据无需网络即可产生完整可读的演示舞台。

## 6. Top 5 翻车点与验收
1. 未等待字体：字距和定位会在首次渲染后跳动。
   修复：所有测量放在 ready 的字体等待之后。
2. 变换通道冲突：父摄像机和卡片同时修改同一个 transform。
   修复：位移、缩放、裁切分别放在独立 wrapper。
3. 把未知当成零或默认可信值。
   修复：缺少置信度与已核实互动数时隐藏对应字段。
4. 只看首尾静帧，忽视倒跳时回调未执行。
   修复：使用 seek(t, false) 并验证随机时间点像素一致。
5. 预留字幕空间不足或源图片 contain 后锚点漂移。
   修复：在最终 1920×1080 舞台复核安全区和实测坐标。
### 自动验收清单
- render-preview 输出可播放 MP4，ffprobe_valid=true。
- 短片抽帧 non_static=true，non_blank=true。
- 随机跳转 deterministic=true，不使用时间相关外部状态。
- 真实输出为 1920×1080、30fps、3 秒。
- MP4 只放 plans/effect-renders，不提交二进制到模块。
- HTML 保留 template，模块导出标准 init，资源无 CDN。
- 所有正文、来源与数字均可由数据接口替换。
- 本配方验证的是表现与运行契约，不替输入资料背书。
