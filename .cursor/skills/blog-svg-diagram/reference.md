# 主题令牌与 CSS 类参考

所有值都来自站点主题 `themes/stack/assets/scss/variables.scss`，定义在 `scripts/svgkit.py` 的 `CSS` 常量里（CSS 变量 + `@media (prefers-color-scheme: dark)`）。改风格只改这一处，所有图重新运行脚本即可。

## 颜色

| 变量 | 浅色 | 深色 | 来源 / 用途 |
|---|---|---|---|
| `--bg` | `#fff` | `#424242` | 卡片背景，SVG 底色（与文章卡片同色） |
| `--fg` | `#2c3e50` | `#ecf0f1` | 正文文字（accent-color-darker / accent） |
| `--fg2` | `#707070` | `rgba(255,255,255,.72)` | 说明文字、标签 |
| `--line` | `#95a5a6` | `#a3adb5` | 连线、箭头 |
| `--nbg` | `#f5f5fa` | `#4f4f4f` | 普通节点底色（body-background） |
| `--nstroke` | `#c9d0d8` | `#707070` | 普通节点描边、容器虚线、生命线 |
| `--accent` | `#34495e` | `#ecf0f1` | 强调节点（accent-color） |
| `--accent-t` | `#fff` | `#2b2b2b` | 强调节点上的文字 |
| `--blue` | `#0177b8` | `#5db4ea` | 主路径连线、对等角色 B |
| `--green` | `#8ea885` | `#a8c39d` | 对等角色 A |
| `--rose` | `#df7988` | `#ef9aa8` | 风险、错误、反向指针 |
| `--amber` | `#ffb900` | `#ffcb47` | 说明框、提示 |
| `--purple` | `#6b69d6` | `#a3a1f2` | 第三类角色 |
| `--tint` | `.13` | `.22` | 彩色节点底色的不透明度 |

彩色节点（blue / green / rose / amber / purple / note）= 同色描边 + 该色 13%（深色 22%）透明度的填充，文字仍用 `--fg`，保证两种模式都对比充足。

时间轴色块（`seg-blue/green/amber/gray/rose`）用固定的浅色实心填充，文字固定深色 `#1f2d3a`，两种模式通用。

## 字体

- 非代码文字：`"IBM Plex Mono", "IBM Plex Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC", ...`，与站点 `--base-font-family` 一致。
- 代码：`"IBM Plex Mono", Consolas, "Cascadia Mono", Menlo, ...`，与站点 `--code-font-family` 一致。

## 文本类

| 类 | 字号 / 样式 | 用途 |
|---|---|---|
| `tt` | 17px 粗体 | 节点标题 |
| `st` | 14.5px 灰色 | 节点说明 |
| `nt` | 14.5px 正文色 | 注释框 / 时序图正文 |
| `sm` | 13px 灰色 | 连线标签、序号 |
| `h1` / `h2` | 19px 粗体 / 14px 灰色 | 图内标题（可选） |
| `cd` | 等宽 0.93em | 行内代码（`` `x` `` 标记生成） |

## 其他类

`node accent decision note blue green rose amber purple` 节点底色；`hl` 结构卡片的高亮行；`ct` 容器虚线框；`pill` 连线小标签胶囊；`ed`（连线，修饰 `dash` `hi` `e-*`）和 `ah`（箭头头部）；`ll` 生命线；`tick` 刻度虚线；`seg` `seg-*` 时间轴色块。

## 为什么是不透明背景而不是透明

站点深浅色可以手动切换，而 SVG 在 `<img>` 里只能读到系统的配色偏好。透明背景 + 随系统换字色，在“系统浅色、站点手动切深色”时会出现白字落白底。不透明背景（与卡片同色）在任何组合下都可读；代价是极少数“组合不一致”时图会像一块贴在页面上的卡片，这是可以接受的。
