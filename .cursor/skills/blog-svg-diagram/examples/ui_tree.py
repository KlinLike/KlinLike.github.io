"""示例：结构图（数据结构字段卡片 + 指针连线）。

对应文章 content/posts/2025-12-06-ui-tree-design.md
运行（仓库根目录）：python .cursor/skills/blog-svg-diagram/examples/ui_tree.py

要点：card() 返回的 Card 带 row_left(i)/row_right(i)/head_left/head_right，
      指针连线直接从“字段所在行”拉到“目标卡片标题行”。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from svgkit import Svg  # noqa: E402

OUT = "static/images/2025-12-06-UI-Tree.svg"

d = Svg(856, 870, "UI树指针结构图：mainPage 包含 titlePage 和 scrollPage，页面通过 head/tail 管理子控件的双向链表")

# ---- 类型定义 ----
d.container(12, 12, 452, 196, "类型定义")
d.card(36, 44, 190, "UIBase", ["parent : Page*", "next : UIBase*", "prev : UIBase*", "isPage : bool"], "blue")
d.card(250, 44, 190, "Page", ["UIBase : (Base)", "head : UIBase*", "tail : UIBase*", "win : Win*"], "green")

# ---- 对象实例 ----
d.container(12, 232, 832, 612, "对象实例（高亮行是继承自 UIBase 的字段）")
HL = {0, 1, 2, 3}
main = d.card(36, 276, 190, "mainPage (Page)",
              ["parent = NULL", "next = NULL", "prev = NULL", "isPage = TRUE", "head", "tail", "win = (Win)"],
              "green", hl=HL)
title = d.card(300, 276, 190, "titlePage (Page)",
               ["parent = mainPage", "next", "prev = NULL", "isPage = TRUE", "head", "tail"], "green", hl=HL)
scroll = d.card(300, 514, 190, "scrollPage (Page)",
                ["parent = mainPage", "next = NULL", "prev", "isPage = TRUE", "head", "tail"], "green", hl=HL)

BX, BW = 580, 200
back = d.card(BX, 266, BW, "backBtn (Btn)", ["parent = titlePage", "next", "prev = NULL"], "blue", hl={0})
ttext = d.card(BX, 414, BW, "titleText (Text)", ["parent = titlePage", "next = NULL", "prev"], "blue", hl={0})
btn1 = d.card(BX, 562, BW, "Btn", ["parent = scrollPage", "next", "prev = NULL"], "blue", hl={0})
btn2 = d.card(BX, 710, BW, "Btn", ["parent = scrollPage", "next = NULL", "prev"], "blue", hl={0})

# 页面 -> 子页面（head / tail）
HEAD, TAIL = 4, 5
d.edge([main.row_right(HEAD), (256, main.rows_cy[HEAD]), (256, title.head_left[1]), title.head_left], "hi")
d.edge([main.row_right(TAIL), (270, main.rows_cy[TAIL]), (270, scroll.head_left[1]), scroll.head_left], "hi")
# 页面 -> 子控件（head / tail）
d.edge([title.row_right(HEAD), (522, title.rows_cy[HEAD]), (522, back.head_left[1]), back.head_left], "hi")
d.edge([title.row_right(TAIL), (552, title.rows_cy[TAIL]), (552, ttext.head_left[1]), ttext.head_left], "hi")
d.edge([scroll.row_right(HEAD), (522, scroll.rows_cy[HEAD]), (522, btn1.head_left[1]), btn1.head_left], "hi")
d.edge([scroll.row_right(TAIL), (552, scroll.rows_cy[TAIL]), (552, btn2.head_left[1]), btn2.head_left], "hi")


def sibling_links(a, b, a_next_row, b_prev_row):
    """兄弟之间的 next / prev 双向链表：右侧绕出去再回来。"""
    d.edge([a.row_right(a_next_row), (798, a.rows_cy[a_next_row]), (798, b.head_right[1]), b.head_right], "green")
    d.edge([b.row_right(b_prev_row), (822, b.rows_cy[b_prev_row]), (822, a.head_right[1]), a.head_right], "rose")


sibling_links(back, ttext, 1, 2)
sibling_links(btn1, btn2, 1, 2)

d.save(OUT, height=868)
