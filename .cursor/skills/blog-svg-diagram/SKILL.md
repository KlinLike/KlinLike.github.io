---
name: blog-svg-diagram
description: Draws blog diagrams (flowcharts, swimlane flows, sequence diagrams, struct/pointer diagrams, timelines) as SVG in the Klin's Notebook theme, with automatic light/dark mode, using the bundled Python helper svgkit.py. Use when the user asks to draw, redraw, or convert a diagram/flowchart/示意图/流程图/时序图/结构图 for a blog post, or to replace a PNG diagram with SVG. Not for screenshots, photos, or data/curve plots.
---

# 博客 SVG 图表（Klin's Notebook 风格）

站点是 Hugo + stack 主题，自托管 IBM Plex 字体。图表用 SVG 的原因：可无限放大、体积小（一张图约 8–15 KB）。
主题色、字体、深色模式都已封装在 `scripts/svgkit.py` 里，**不要手写颜色和 `<style>`**，直接用它出图。

## 什么时候用 SVG，什么时候保持 PNG

| 用 SVG | 保持 PNG |
|---|---|
| 流程图、泳道图、时序图 | 终端 / IDE / 运行结果截图 |
| 数据结构、指针结构图 | 带坐标轴的曲线图、数据图（如 TE 扫描线图、arctan 曲线） |
| 时间轴 / 甘特色块图 | 照片、第三方文章里的原图（没有源文件，不重画） |

拿不准时：图的主体是“方框 + 文字 + 箭头”就用 SVG，主体是“像素 / 曲线 / 截图”就保持 PNG。

## 工作流

```
- [ ] 1. 选最接近的示例作为模板（见下表），复制到 .cursor/skills/blog-svg-diagram/examples/<新名字>.py
- [ ] 2. 改内容并运行：python .cursor/skills/blog-svg-diagram/examples/<新名字>.py
- [ ] 3. 渲染检查：python .cursor/skills/blog-svg-diagram/scripts/render_check.py static/images/<图>.svg
- [ ] 4. 用 Read 工具看打印出的 .light.png 和 .dark.png，修正重叠 / 截断 / 箭头指错
- [ ] 5. 文章里引用：![一句话描述图的内容](/images/<图>.svg)
- [ ] 6. 不提交截图；如果是替换旧 PNG，用户确认后再删旧 PNG
```

- 输出路径固定为 `static/images/<日期>-<英文短名>.svg`，沿用文章文件名更好（如 `2026-12-29-review-flow.svg`）。文件名只用 ASCII，不要中文和空格。
- 脚本（`examples/*.py`）就是图的“源码”，以后改图改脚本再重新生成，不要手改 SVG。
- 文章里已有小标题时，图内不要再放标题（`d.heading` 只在图本身需要独立成立时用）。

## 示例（按图类型选模板）

| 图类型 | 示例脚本 | 用到的接口 |
|---|---|---|
| 双泳道流程图 | `examples/socket_flow.py` | `container` `pill` `box` `edge` `label` |
| 时序图 | `examples/tcp_seq_ack.py` | `lifeline` `band` `hmsg` `box(kind="note")` |
| 结构 / 指针图 | `examples/ui_tree.py` | `card` + `Card.row_right(i)` / `head_left` |
| 时间轴 / 甘特 | `examples/render_pipeline.py` | `rect` `line` `text`，自己做 时间→x 映射 |

示例都在仓库根目录运行。已有 SVG 的文章：socket 基础 1、TCP seq/ack、UI 树、手表 60fps 流水线。

## 接口速查（`from svgkit import Svg, tw`）

```python
d = Svg(width=760, height=400, label="给读屏软件的图描述")
b = d.box(cx, top, ["标题", "说明1", "说明2"], kind="green", w=None)   # 返回 Box
d.pill(cx, cy, "文字", kind="accent")                                    # 胶囊（阶段条、端点）
d.edge([b1.bottom, b2.top], style="", arrow="end")                      # 折线连线，自动圆角 + 箭头
d.label(cx, cy, "是")                                                   # 连线上的小标签（盖住连线）
d.container(x, y, w, h, "泳道标题")                                      # 虚线分组框
d.save("static/images/xxx.svg", height=None)
```

- `Box` 有 `.top/.bottom/.left/.right/.cx/.cy` 和 `.at(side, d)`，直接当连线端点。
- 连线 `style`：`""`（灰）、`hi`（蓝，强调主路径或回路）、`dash`、`green`/`rose`/`amber`，可空格组合，如 `"hi dash"`。
- 文本标记：`**加粗**`、`` `行内代码` ``（等宽字体）。行内写 `x+1` 这类变量用反引号。
- `box` 的 `lines`：第一行是标题（粗体 17px），其余是说明（灰色 14.5px）；传 `(文本, "nt")` 得到不灰的正文行（注释框、时序图说明里用）。
- 节点 `kind` 的语义（颜色见 [reference.md](reference.md)）：

| kind | 用途 |
|---|---|
| `node` | 普通步骤（中性灰） |
| `green` / `blue` | 两个对等角色，如 Server / Client、主 Agent / 审查 Agent |
| `accent` | 起点、终点、需要强调的结论（深色实心） |
| `decision` | 判断 / 分支（虚线框） |
| `note` | 说明、批注（琥珀色浅底） |
| `rose` / `amber` / `purple` | 风险、警告、第三类角色，少用 |

## 版式规则

- 画布宽度 **760**（泳道 / 结构图可到 ~860），文章内容区显示时约 700px，所以正文字号不要小于 14px。
- 外边距 24px，节点间纵向间距 30–50px，箭头不小于 24px 长，否则箭头头部会挤在一起。
- 一个节点的说明不超过 2 行；单行中文不超过约 22 个字；放不下就拆成两个节点，不要缩字号。
- 连线尽量横平竖直，转角由 `edge` 自动圆角；两条线避免交叉，必须交叉时用不同样式区分。
- 回路（循环、反馈）用 `hi` 样式并走外圈，让主路径保持一眼可见。
- 颜色的语义要在整篇文章内保持一致（同一角色同一种 kind）。

## 常见坑

- **不要给连线用 `blue`/`green` 这类类名自己拼**：节点类名带 `fill-opacity`，`edge()` 已经把连线颜色类加了 `e-` 前缀，直接传 style 即可。
- **文字宽度是估算的**（中文按 1em，ASCII 按 0.6em），`box` 会自动撑宽，但手写 `w=` 时要留余量，渲染后检查有没有字溢出框。
- **字体**：SVG 在 `<img>` 里加载不到页面的网页字体，所以实际显示的是读者系统里的 Plex（若装了）或苹方 / 微软雅黑。不要为了“像网站”去嵌入字体，体积会暴涨。
- **深色模式**跟随系统的 `prefers-color-scheme`，而站点右上角的手动切换 SVG 感知不到；所以 SVG 自带不透明背景（浅色 `#fff`、深色 `#424242`，和卡片同色），任何组合下都可读。
- 不要使用 `foreignObject`、外链图片 / 字体、JavaScript、CSS `@import`：`<img>` 里的 SVG 会忽略或拦截它们。
- `render_check.py` 里 Blink 的 `preferredColorScheme` 枚举是 `0=dark, 1=light`，不要“纠正”它。
- 渲染检查依赖本机的 Edge 或 Chrome；找不到时脚本会提示。

## 迁移旧 SVG / 旧 PNG

- 旧 PNG 没法自动转 SVG（描摹会把文字变成一团轮廓），需要照着重画一遍：先 Read 原图，把文字和结构抄进脚本，保持文字内容一致，再按“版式规则”整理。
- 原图明显的笔误（比如指针指向和字段值对不上）在重画时可以顺手修正，但要在回复里告诉用户。
- 外部来源的 SVG（如 ChatGPT / Mermaid 导出）风格不统一，重画时只复用其文字和布局坐标。
