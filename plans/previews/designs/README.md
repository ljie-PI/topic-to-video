# Design theme previews

每个注册主题一张 **1920×1080** 静态页面。页面直接读取 `modules/designs/<主题>/<主题>.md` 的 CSS tokens，示例文字与数据仅用于展示视觉效果。

## 查看

- 总览：[`index.html`](index.html)
- 拼图：[`shots/contact-sheet.jpg`](shots/contact-sheet.jpg)
- 单页 PNG：[`shots/`](shots/)

| 主题 | 示例内容 |
|---|---|
| default | 产品观点：降低选择成本 |
| github | GitHub 本周热榜 |
| producthunt | 新产品发现与投票 |
| editorial-paper | 全球市场专题报道 |
| blueprint-grid | 推理系统内部机制 |
| neon-plum | 新一代模型发布 |
| chalkboard-green | 凯利公式板书推导 |
| pastel-chapter | AI 工具分类地图 |

## 重新生成

主题 token 或 `build.py` 中的内容修改后运行：

```bash
bash plans/previews/designs/render.sh
```

脚本重新生成 HTML，并调用系统 Chrome 输出 PNG。可用 `CHROME=/path/to/chrome` 指定浏览器；系统有 ImageMagick `montage` 时同时更新拼图。
