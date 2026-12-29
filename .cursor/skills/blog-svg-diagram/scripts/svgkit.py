"""svgkit - 生成符合 Klin's Notebook 博客风格的 SVG 流程图 / 时序图 / 结构图。

只依赖 Python 标准库。用法见同目录上级的 SKILL.md 和 examples/。

核心约定
--------
- 所有颜色、字体都写在 SVG 内部的 <style> 里，通过 CSS 变量 + prefers-color-scheme
  自动适配浅色 / 深色；SVG 自带不透明背景，所以即使读者手动切换了站点主题也依然可读。
- 文本使用简易标记：**加粗**、`行内代码`。
- 坐标单位就是 SVG 像素，默认画布宽 760。
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from html import escape

# --------------------------------------------------------------------------
# 主题：取自站点 stack 主题变量（themes/stack/assets/scss/variables.scss）
#   浅色：卡片 #fff、body #f5f5fa、accent #34495e、tag 色板 sage/rose/blue/amber/indigo
#   深色：卡片 #424242、accent #ecf0f1
# --------------------------------------------------------------------------
FONT_SANS = (
    '"IBM Plex Mono","IBM Plex Sans SC","PingFang SC","Hiragino Sans GB",'
    '"Microsoft YaHei UI","Microsoft YaHei","Noto Sans CJK SC","Noto Sans SC",'
    '"Source Han Sans SC","WenQuanYi Micro Hei",sans-serif'
)
FONT_MONO = (
    '"IBM Plex Mono",Consolas,"Cascadia Mono",Menlo,Monaco,"DejaVu Sans Mono",'
    '"Liberation Mono","IBM Plex Sans SC","PingFang SC","Microsoft YaHei",monospace'
)

KINDS = ("node", "accent", "blue", "green", "rose", "amber", "purple", "decision", "note")

CSS = f"""
:root{{--bg:#fff;--fg:#2c3e50;--fg2:#707070;--line:#95a5a6;--nbg:#f5f5fa;--nstroke:#c9d0d8;
--accent:#34495e;--accent-t:#fff;--blue:#0177b8;--green:#8ea885;--rose:#df7988;--amber:#ffb900;--purple:#6b69d6;
--tint:.13;--seg-t:#1f2d3a}}
@media (prefers-color-scheme:dark){{:root{{--bg:#424242;--fg:#ecf0f1;--fg2:rgba(255,255,255,.72);--line:#a3adb5;
--nbg:#4f4f4f;--nstroke:#707070;--accent:#ecf0f1;--accent-t:#2b2b2b;--blue:#5db4ea;--green:#a8c39d;
--rose:#ef9aa8;--amber:#ffcb47;--purple:#a3a1f2;--tint:.22}}}}
svg{{font-family:{FONT_SANS}}}
.bg{{fill:var(--bg)}}
text{{fill:var(--fg);dominant-baseline:central}}
.tt{{font-size:17px;font-weight:700}}
.st{{font-size:14.5px;fill:var(--fg2)}}
.h1{{font-size:19px;font-weight:700}}
.h2{{font-size:14px;fill:var(--fg2)}}
.sm{{font-size:13px;fill:var(--fg2)}}
.nt{{font-size:14.5px}}
.bd{{font-weight:700}}
.cd{{font-family:{FONT_MONO};font-size:.93em}}
.mono{{font-family:{FONT_MONO}}}
.on-accent text,text.on-accent{{fill:var(--accent-t)}}
.node{{fill:var(--nbg);stroke:var(--nstroke);stroke-width:1.5}}
.accent{{fill:var(--accent);stroke:var(--accent);stroke-width:1.5}}
.decision{{fill:var(--bg);stroke:var(--accent);stroke-width:1.5;stroke-dasharray:5 4}}
.note{{fill:var(--amber);fill-opacity:var(--tint);stroke:var(--amber);stroke-width:1.2}}
.blue{{fill:var(--blue);fill-opacity:var(--tint);stroke:var(--blue);stroke-width:1.5}}
.green{{fill:var(--green);fill-opacity:var(--tint);stroke:var(--green);stroke-width:1.5}}
.rose{{fill:var(--rose);fill-opacity:var(--tint);stroke:var(--rose);stroke-width:1.5}}
.amber{{fill:var(--amber);fill-opacity:var(--tint);stroke:var(--amber);stroke-width:1.5}}
.purple{{fill:var(--purple);fill-opacity:var(--tint);stroke:var(--purple);stroke-width:1.5}}
.hl{{fill:var(--blue);fill-opacity:var(--tint);stroke:none}}
.pill{{fill:var(--bg);stroke:var(--nstroke);stroke-width:1.3}}
.pill.hi{{stroke:var(--blue)}}
.ct{{fill:none;stroke:var(--nstroke);stroke-width:1.5;stroke-dasharray:2 5;stroke-linecap:round}}
.ed{{fill:none;stroke:var(--line);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}}
.ed.dash{{stroke-dasharray:6 5}}
.ed.hi{{stroke:var(--blue)}}
.ed.e-blue{{stroke:var(--blue)}}.ed.e-green{{stroke:var(--green)}}.ed.e-rose{{stroke:var(--rose)}}.ed.e-amber{{stroke:var(--amber)}}
.ah{{fill:var(--line);stroke:none}}
.ah.hi,.ah.e-blue{{fill:var(--blue)}}.ah.e-green{{fill:var(--green)}}.ah.e-rose{{fill:var(--rose)}}.ah.e-amber{{fill:var(--amber)}}
.lb{{fill:var(--bg);stroke:none}}
.ll{{stroke:var(--nstroke);stroke-width:1.5;stroke-dasharray:6 6;fill:none}}
.tick{{stroke:var(--nstroke);stroke-width:1;stroke-dasharray:3 4;fill:none}}
.axis{{stroke:var(--line);stroke-width:1.2;fill:none}}
.seg{{stroke:none}}
.seg-blue{{fill:#7fb8e0}}.seg-green{{fill:#a6c79a}}.seg-amber{{fill:#ffcd57}}.seg-gray{{fill:#cfd5da}}.seg-rose{{fill:#efa4b0}}
text.seg-t{{fill:var(--seg-t);font-size:14px;font-weight:700}}
""".strip()


# --------------------------------------------------------------------------
# 文本工具
# --------------------------------------------------------------------------
_MARK = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def _plain(s: str) -> str:
    return s.replace("**", "").replace("`", "")


def _is_wide(ch: str) -> bool:
    o = ord(ch)
    return (
        o >= 0x2E80
        or 0x2018 <= o <= 0x201D
        or o in (0x2026, 0x2014)
    )


def tw(s: str, size: float = 14.5, bold: bool = False) -> float:
    """估算文本宽度（偏保守，宁可框大一点）。"""
    w = 0.0
    for ch in _plain(s):
        if _is_wide(ch):
            w += size
        elif ch == " ":
            w += size * 0.35
        else:
            w += size * 0.6
    return w * (1.04 if bold else 1.0)


def rich(s: str) -> str:
    """把 **加粗** / `代码` 转成 tspan，其余转义。"""
    out = []
    for part in _MARK.split(s):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append(f'<tspan class="bd">{escape(part[2:-2])}</tspan>')
        elif part.startswith("`") and part.endswith("`"):
            out.append(f'<tspan class="cd">{escape(part[1:-1])}</tspan>')
        else:
            out.append(escape(part))
    return "".join(out)


def _f(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


# --------------------------------------------------------------------------
# 几何
# --------------------------------------------------------------------------
@dataclass
class Box:
    x: float
    y: float
    w: float
    h: float

    @property
    def cx(self): return self.x + self.w / 2
    @property
    def cy(self): return self.y + self.h / 2
    @property
    def top(self): return (self.cx, self.y)
    @property
    def bottom(self): return (self.cx, self.y + self.h)
    @property
    def left(self): return (self.x, self.cy)
    @property
    def right(self): return (self.x + self.w, self.cy)

    def at(self, side: str, d: float = 0):
        """side: top/bottom/left/right，d 为沿边偏移。"""
        if side == "top": return (self.cx + d, self.y)
        if side == "bottom": return (self.cx + d, self.y + self.h)
        if side == "left": return (self.x, self.cy + d)
        return (self.x + self.w, self.cy + d)


@dataclass
class Card(Box):
    rows_cy: list = None
    head_h: float = 34

    def row_left(self, i): return (self.x, self.rows_cy[i])
    def row_right(self, i): return (self.x + self.w, self.rows_cy[i])
    @property
    def head_left(self): return (self.x, self.y + self.head_h / 2)
    @property
    def head_right(self): return (self.x + self.w, self.y + self.head_h / 2)


# --------------------------------------------------------------------------
# 画布
# --------------------------------------------------------------------------
class Svg:
    def __init__(self, width: float = 760, height: float = 400, label: str = "", pad: float = 24):
        self.w = width
        self.h = height
        self.aria = label
        self.pad = pad
        self.items: list[str] = []

    # -- 基础图元 ----------------------------------------------------------
    def add(self, s: str):
        self.items.append(s)

    def rect(self, x, y, w, h, cls="node", rx=10):
        self.add(f'<rect class="{cls}" x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{rx}"/>')

    def line(self, x1, y1, x2, y2, cls="ll"):
        self.add(f'<path class="{cls}" d="M{_f(x1)} {_f(y1)} L{_f(x2)} {_f(y2)}"/>')

    def circle(self, cx, cy, r, cls="node"):
        self.add(f'<circle class="{cls}" cx="{_f(cx)}" cy="{_f(cy)}" r="{r}"/>')

    def text(self, x, y, s, cls="", anchor="middle", extra=""):
        a = "" if anchor == "start" else f' text-anchor="{anchor}"'
        c = f' class="{cls}"' if cls else ""
        self.add(f'<text{c} x="{_f(x)}" y="{_f(y)}"{a}{extra}>{rich(s)}</text>')

    def heading(self, x, y, title, sub=None):
        """图内标题（可选；文章里已有小标题时不要加）。"""
        self.text(x, y, title, "h1", "start")
        if sub:
            self.text(x, y + 26, sub, "h2", "start")

    # -- 节点 --------------------------------------------------------------
    def box(self, cx, top, lines, kind="node", w=None, minw=0, pad_x=22, pad_y=14,
            tsize=17, ssize=14.5, rx=12, align="middle") -> Box:
        """以 cx 为水平中心、top 为上边缘画一个节点。

        lines: 字符串列表；第一行为标题（粗体 17px），其余为说明（14.5px 灰字）。
               元素也可以是 (文本, css类) 二元组来覆盖样式，如 ("x", "sm")。
        返回 Box，可取 .top/.bottom/.left/.right 作为连线端点。
        """
        norm = []
        for i, ln in enumerate(lines):
            if isinstance(ln, tuple):
                norm.append(ln)
            else:
                norm.append((ln, "tt" if i == 0 else "st"))
        sizes = {"tt": tsize, "st": ssize, "nt": 14.5, "sm": 13, "h2": 14}
        heights = {"tt": 26, "st": 22, "nt": 22, "sm": 20, "h2": 22}
        need = max(tw(t, sizes.get(c, ssize), c == "tt") for t, c in norm) + 2 * pad_x
        bw = w if w else max(need, minw)
        bh = 2 * pad_y + sum(heights.get(c, 22) for _, c in norm)
        x = cx - bw / 2
        self.rect(x, top, bw, bh, kind, rx)
        y = top + pad_y
        on_acc = " on-accent" if kind == "accent" else ""
        for t, c in norm:
            hh = heights.get(c, 22)
            tx = cx if align == "middle" else x + pad_x
            self.text(tx, y + hh / 2, t, c + on_acc, align)
            y += hh
        return Box(x, top, bw, bh)

    def pill(self, cx, cy, s, kind="node", pad_x=16, h=30, size=14.5, bold=True) -> Box:
        w = tw(s, size, bold) + 2 * pad_x
        self.rect(cx - w / 2, cy - h / 2, w, h, kind, h / 2)
        self.text(cx, cy, s, ("tt " if bold else "st ") + ("on-accent" if kind == "accent" else ""), "middle",
                  f' style="font-size:{size}px"')
        return Box(cx - w / 2, cy - h / 2, w, h)

    def container(self, x, y, w, h, title=None, rx=16):
        self.rect(x, y, w, h, "ct", rx)
        if title:
            self.text(x + 18, y + 20, title, "h2 bd", "start")

    # -- 连线 --------------------------------------------------------------
    def edge(self, pts, style="", arrow="end", r=10):
        """pts: [(x,y),...] 折线端点；style: ''/dash/hi/blue/green/rose/amber，可空格组合。"""
        pts = [tuple(map(float, p)) for p in pts]
        toks = style.split()
        # 颜色 token 加 e- 前缀，避免和节点同名类（blue/green...，带 fill-opacity）冲突
        cmap = lambda t: ("e-" + t) if t in ("blue", "green", "rose", "amber") else t  # noqa: E731
        cls = "ed" + "".join(" " + cmap(t) for t in toks)
        acls = "ah" + "".join(" " + cmap(t) for t in toks if t != "dash")
        head = 9.0

        def unit(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            return dx / L, dy / L

        p = list(pts)
        heads = []
        if arrow in ("end", "both"):
            u = unit(p[-2], p[-1])
            heads.append((p[-1], u))
            p[-1] = (p[-1][0] - u[0] * (head - 1), p[-1][1] - u[1] * (head - 1))
        if arrow in ("start", "both"):
            u = unit(p[1], p[0])
            heads.append((p[0], u))
            p[0] = (p[0][0] - u[0] * (head - 1), p[0][1] - u[1] * (head - 1))
        d = f"M{_f(p[0][0])} {_f(p[0][1])}"
        for i in range(1, len(p) - 1):
            a, b, c = p[i - 1], p[i], p[i + 1]
            l1 = math.dist(a, b); l2 = math.dist(b, c)
            rr = min(r, l1 / 2, l2 / 2)
            if rr < 0.5 or l1 == 0 or l2 == 0:
                d += f" L{_f(b[0])} {_f(b[1])}"
                continue
            p1 = (b[0] + (a[0] - b[0]) * rr / l1, b[1] + (a[1] - b[1]) * rr / l1)
            p2 = (b[0] + (c[0] - b[0]) * rr / l2, b[1] + (c[1] - b[1]) * rr / l2)
            d += f" L{_f(p1[0])} {_f(p1[1])} Q{_f(b[0])} {_f(b[1])} {_f(p2[0])} {_f(p2[1])}"
        d += f" L{_f(p[-1][0])} {_f(p[-1][1])}"
        self.add(f'<path class="{cls}" d="{d}"/>')
        for (tip, u) in heads:
            nx, ny = -u[1], u[0]
            bx, by = tip[0] - u[0] * head, tip[1] - u[1] * head
            self.add(
                f'<path class="{acls}" d="M{_f(tip[0])} {_f(tip[1])} L{_f(bx + nx * 5)} {_f(by + ny * 5)} '
                f'L{_f(bx - nx * 5)} {_f(by - ny * 5)} Z"/>'
            )

    def label(self, cx, cy, s, size=13, pad=6):
        """贴在连线上的小标签（带背景，盖住连线）。"""
        w = tw(s, size) + 2 * pad
        self.rect(cx - w / 2, cy - 10, w, 20, "lb", 6)
        self.text(cx, cy, s, "sm")

    # -- 时序图 ------------------------------------------------------------
    def lifeline(self, x, y1, y2):
        self.line(x, y1, x, y2, "ll")

    def band(self, y, text, x1=None, x2=None, kind="accent"):
        """时序图里的阶段分隔条。"""
        x1 = self.pad if x1 is None else x1
        x2 = self.w - self.pad if x2 is None else x2
        self.rect(x1, y - 16, x2 - x1, 32, kind, 16)
        self.text((x1 + x2) / 2, y, text, "tt on-accent" if kind == "accent" else "tt")

    def hmsg(self, x1, x2, y, lines=(), dashed=False, num=None, style=""):
        """水平消息箭头；lines 显示在箭头上方（居中），num 为起点处的序号圆圈。"""
        st = (style + (" dash" if dashed else "")).strip()
        self.edge([(x1, y), (x2, y)], st, "end", r=0)
        mid = (x1 + x2) / 2
        n = len(lines)
        for i, ln in enumerate(lines):
            self.text(mid, y - 12 - (n - 1 - i) * 21, ln, "nt" if i else "tt", extra=' style="font-size:15px"')
        if num is not None:
            s = 1 if x2 > x1 else -1
            cx = x1 + s * 26
            self.circle(cx, y, 11, "accent")
            self.text(cx, y, str(num), "sm on-accent bd")

    # -- 结构卡片（字段表） ---------------------------------------------------
    def card(self, x, y, w, title, rows, kind="node", hl=(), row_h=28, head_h=34, mono=True) -> Card:
        h = head_h + row_h * len(rows) + 6
        self.rect(x, y, w, h, kind if kind != "node" else "node", 10)
        self.add(f'<path class="ed" d="M{_f(x)} {_f(y + head_h)} L{_f(x + w)} {_f(y + head_h)}" style="stroke-width:1.2"/>')
        self.text(x + w / 2, y + head_h / 2, title, "tt", "middle", ' style="font-size:15.5px"')
        cys = []
        for i, r in enumerate(rows):
            cy = y + head_h + 3 + row_h * i + row_h / 2
            cys.append(cy)
            if i in hl:
                self.add(f'<rect class="hl" x="{_f(x + 4)}" y="{_f(cy - row_h / 2 + 1)}" width="{_f(w - 8)}" height="{_f(row_h - 2)}" rx="5"/>')
            self.text(x + 14, cy, r, "mono", "start", ' style="font-size:13.5px"')
        return Card(x, y, w, h, cys, head_h)

    # -- 输出 --------------------------------------------------------------
    def render(self, height=None) -> str:
        h = height if height else self.h
        body = "\n".join(self.items)
        label = escape(self.aria, quote=True)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{_f(self.w)}" height="{_f(h)}" '
            f'viewBox="0 0 {_f(self.w)} {_f(h)}" role="img" aria-label="{label}">\n'
            f"<title>{escape(self.aria)}</title>\n<style>{CSS}</style>\n"
            f'<rect class="bg" width="{_f(self.w)}" height="{_f(h)}"/>\n{body}\n</svg>\n'
        )

    def save(self, path, height=None):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(self.render(height))
        print(f"wrote {path}")
