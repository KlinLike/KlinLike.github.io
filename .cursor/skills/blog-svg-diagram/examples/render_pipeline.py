"""示例：时间轴 / 甘特图（两块整帧缓存的渲染流水线）。

对应文章 content/posts/2026-11-12-watch-menu-60fps.md 的“原流水线时间轴”
运行（仓库根目录）：python .cursor/skills/blog-svg-diagram/examples/render_pipeline.py

要点：没有专用 API，用 rect / text / line 图元按“时间 -> x 坐标”的线性映射直接画；
      色块用 seg-* 颜色（浅色、深色模式下都用同一组，文字固定深色）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from svgkit import Svg, tw  # noqa: E402

OUT = "static/images/2026-11-12-watch-menu-pipeline.svg"

W, H = 880, 376
d = Svg(W, H, "原流水线时间轴：两块整帧缓存交替，每一轮都要对齐 TE，平均 1.5 个 TE 出一帧，约 40fps")

# 时间(ms) -> x
T0, T1 = -3.5, 108.3
X0, X1 = 150, 856
K = (X1 - X0) / (T1 - T0)
X = lambda t: X0 + (t - T0) * K  # noqa: E731

d.heading(24, 34, "原流水线：两块整帧缓存，每一轮都要对齐 TE")
d.text(24, 66, "一块缓存的一轮 = 推屏 19.5 + UI 构建 3.5 + GPU 合成 19 = 42ms，", "h2", "start")
d.text(24, 88, "超过 2 个 TE（33.4ms），只能等到第 3 个 TE 才开始推屏。", "h2", "start")

LANE_H = 42
LANES = [("整帧缓存 1", 156), ("整帧缓存 2", 226)]

# TE 刻度线（60Hz，每 16.67ms 一个）
for i in range(7):
    t = i * 100 / 6
    d.line(X(t), 150, X(t), 276, "tick")
    d.text(X(t), 136, "TE", "sm")

# 色块：(起, 止, 类型, 文字)
LABEL = {"amber": "推屏", "blue": "UI", "green": "GPU 合成", "gray": "等 TE"}
SEGS = [
    [(-3.5, 0, "gray"), (0, 19.5, "amber"), (19.5, 23, "blue"), (23, 42, "green"), (42, 50, "gray"),
     (50, 69.5, "amber"), (69.5, 73, "blue"), (73, 92, "green"), (92, 100, "gray"), (100, 108.3, "amber")],
    [(-3.5, 15.5, "green"), (15.5, 19.5, "gray"), (19.5, 39, "amber"), (42.5, 46, "blue"), (46, 65, "green"),
     (65, 69.5, "gray"), (69.5, 89, "amber"), (92.5, 96, "blue"), (96, 108.3, "green")],
]
for (name, y), segs in zip(LANES, SEGS):
    d.text(24, y + LANE_H / 2, name, "tt", "start")
    for a, b, kind in segs:
        x1, x2 = X(a), X(b)
        d.rect(x1 + 0.6, y, x2 - x1 - 1.2, LANE_H, f"seg seg-{kind}", 6)
        if kind == "gray" and b - a < 5:
            continue  # 太窄的灰块不写字
        d.text((x1 + x2) / 2, y + LANE_H / 2, LABEL[kind], "seg-t")

# 图例
lx, ly = 24, 316
for kind, text in (("blue", "UI 构建"), ("green", "GPU 合成，写这块整帧缓存"),
                   ("gray", "合成完了，空等下一个 TE"), ("amber", "推屏，读这块整帧缓存")):
    d.rect(lx, ly - 8, 16, 16, f"seg seg-{kind}", 4)
    d.text(lx + 24, ly, text, "nt", "start")
    lx += 24 + tw(text, 14.5) + 28

d.text(24, 350, "两块缓存交替，平均 1.5 个 TE 才出一帧，约 40fps。GPU 必须等整块缓存推完才能开始写下一帧。", "tt", "start",
       ' style="font-size:15px"')

d.save(OUT)
