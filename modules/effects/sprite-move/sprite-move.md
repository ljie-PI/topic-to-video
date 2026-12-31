---
id: sprite-move
scope: technique
status: verified
runtime: module
energy: [calm, moderate]
helpers: [sprite-move.html, sprite-move.mjs]
tags: [motion, deterministic, native, evidence]
cases:
  - when: "Small steps. Exact state."
    task: "在实心无边框画面中建立清晰的时序证据"
    avoid: "循环假进度、随机运动与依赖历史状态的动画"
    requires: []
    aliases: [sprite-move]
    sources: [a868553]
summary: "Small steps. Exact state.；离线原生可改写模块，双向确定性 seek。"
---

# sprite-move：像素角色按整数栅格步进

## 适用场景（结合原视频）

- **何时选用**：像素风喻体场景（夜班机器人、工程倒计时指示牌、像素桌面交互），通过克制的离散步进和姿态切换讲述拟人化机制故事。
- **原视频场景**：
  - `v4 t≈51–60`：夜班机器人沿地面走到床边躺下、弹出 `zZ`（表达常驻智能体平时「睡着不花 token」，有事件才唤醒）。
  - `v2 t≈30–40`：日落空目录前工程指示牌与角色交互。
  - `v3 t≈95–105` / `v5 t≈90–100`：像素机器人对比与像素桌面应用图标交互。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 步长 | 整数像素栅格（`12 px` 或 `24 px`） | 严格对齐场景 8/12 px 网格 |
| 步频 | 每 2–4 帧跳一格（离散步进，**不平滑插值**） | 保持原生像素动画质感 |
| 姿态 | 2–4 套离散姿态（站 / 走 / 躺 / 举牌） | 瞬时切换，零混合 |
| 停留 | 到达目标交互点后停 `1–2 s` | 同步点亮终端/指示牌等道具状态 |

## 组合与用法

- 角色只沿地面带水平移动，不斜飞或浮空；交互道具（如屏幕点亮、状态条切换）与到达帧严格对齐。
- 常被 `designs/designs.md` 引用。

## 应避免

- 对像素角色做亚像素平滑插值位移或抗锯齿缩放。
- 多个像素角色同时乱动抢走主叙事焦点。

## V2 可运行原生骨架

演示由 `sprite-move.html` 的 template 和 `sprite-move.mjs` 的 ES module 组成。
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
