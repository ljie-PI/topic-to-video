---
id: state-morph
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [state-morph.html, state-morph.mjs]
tags: [motion, deterministic, native, evidence]
cases:
  - when: "Focus moves. Context stays."
    task: "在实心无边框画面中建立清晰的时序证据"
    avoid: "循环假进度、随机运动与依赖历史状态的动画"
    requires: []
    aliases: [state-morph]
    sources: [a868553]
summary: "Focus moves. Context stays.；离线原生可改写模块，双向确定性 seek。"
---

# state-morph：节点 / 控件 / 窗口连续状态变形

## 适用场景

- **何时选用**：工程机制图中的节点在「未激活 → 当前焦点 → 中性完成态」间平滑迁移，或基准表高亮行移动、币种切换、新窗口平滑覆盖旧窗口建立层级。
  - Loop 轮次切换、门控/KV 状态迁移、基准表当前行高亮移动、产品入口开放态落位。
  - 显存块占用、16-token 对齐 4KiB 块替换、窗口覆盖焦点切换、国内/海外 API 币种切换但列位不动。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `from` / `to` | 必填 | 明确的实心底色（V2 不使用边框）、文字色、标记或覆盖层位置 |
| `duration` | `0.25–0.45 s`（默认 `0.30 s`） | 短促平滑，不做硬跳 |
| `ease` | `power2.inOut` | 双向可逆，正反 seek 一致 |
| `recedeOpacity` | `1`（正文文字不降对比度） | 已完成节点退回 `--c-card` 底，保留空间记忆 |

## 组合与用法

- 窗口焦点切换时，新窗口从边缘平移覆盖并提升明度，旧窗口退居底层仍保留位置关系。
- 常被 `designs/designs.md`、`designs/designs.md`、`designs/designs.md` 引用。

## 应避免

- 用五颜六色的「完成紫框」「成功绿框」与当前焦点争抢视线。
- 让已讲完的结构节点彻底消失，破坏观众空间心智图。

## V2 可运行原生骨架

演示由 `state-morph.html` 的 template 和 `state-morph.mjs` 的 ES module 组成。
无图片、网络字体、CDN、边框卡片或实时 ticker；所有块均为实心色。
本地 stage 固定 1920×1080，宿主负责等比适配画布。
导入 `init(root, {params, data, duration, gsap})` 后等待 `ready`。
以秒调用 `seek(t)`；时间被限制在 `[0, duration]`。
每次 seek 都从绝对时间重算几何和文本，不累计上一次状态。
`destroy()` 会 kill timeline 并清空 root；可以重复挂载。

```js
const instance = init(root, { duration: 3, gsap });
await instance.ready;
instance.seek(1.5);
instance.seek(0); // reverse seek restores the initial pose
instance.destroy();
```

### 改写入口

- HTML 中修改标题、语义标签和实心卡片内容，不改变 root 的本地坐标系。
- MJS 中的 `render(t)` 是唯一几何入口；`u=t/duration` 为局部归一化时间。
- 调整阈值与目标值时保留同一共享进度，避免数字与几何脱节。
- 所有显示值都是示意值；用于真实评测前应替换为可追溯数据。
- 数字通过 tabular-nums 锁定字宽；正文保持足够对比度。
- SVG 线仅表达路径或数据量，不作为卡片装饰边框。
- 结束姿态不持续漂浮；反向访问不产生新的 DOM 或随机数据。

### 验证

先 seek 起点、中点、终点，再倒序 seek 并重复截图比较。
检查空轨道/未激活状态完整，终态停留，无 overshoot。
浏览器真实渲染由 module-catalog 的 render-preview 命令完成。
配套回归位于 `tests/test_effects_restore_motions_b.py`。
参照 `designs/designs.md` 统一颜色、字号、可读性与实心视觉规范。
