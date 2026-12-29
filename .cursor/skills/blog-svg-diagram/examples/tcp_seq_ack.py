"""示例：时序图（TCP 三次握手 + 数据传输中的 seq / ack）。

对应文章 content/posts/2025-08-17-seq-num-meaning-in-handshake-and-transfer.md
运行（仓库根目录）：python .cursor/skills/blog-svg-diagram/examples/tcp_seq_ack.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from svgkit import Svg  # noqa: E402

OUT = "static/images/2025-08-17-seq-num-meaning-in-handshake-and-transfer.svg"

W = 760
C, S = 190, 570          # 两条生命线的 x
MID = (C + S) / 2

d = Svg(W, 1130, "TCP 序列号 seq 与确认号 ack 的工作流程：三次握手阶段和数据传输阶段的报文与说明")


def note(cx, top, lines, kind="note"):
    return d.box(cx, top, [(t, "nt") for t in lines], kind, pad_y=10, rx=10)


# 生命线（先画，后面的节点会盖在上面）
TOP, BOTTOM = 36, 1100
d.lifeline(C, TOP, BOTTOM)
d.lifeline(S, TOP, BOTTOM)
d.pill(C, TOP, "客户端 (Client)", "accent", pad_x=22, h=34)
d.pill(S, TOP, "服务器 (Server)", "accent", pad_x=22, h=34)
d.pill(C, BOTTOM, "客户端 (Client)", "accent", pad_x=22, h=34)
d.pill(S, BOTTOM, "服务器 (Server)", "accent", pad_x=22, h=34)

# ---- 三次握手 ----
d.band(100, "三次握手阶段 (Handshake Phase)", kind="blue")
n = note(C + 150 + 20, 124, ["客户端选择一个初始序列号 (ISN) `x`"])
y = n.y + n.h + 14 + 44
d.hmsg(C, S, y, ["[SYN]", "`seq = x`"], num=1)

n = note(MID, y + 22, ["**SYN包逻辑长度为1**", "服务器收到了客户端的同步请求。", "它将客户端的序列号 `x` 加 1 作为确认号。"])
y = n.y + n.h + 14 + 65
d.hmsg(S, C, y, ["[SYN, ACK]", "`seq = y`", "`ack = x + 1`"], dashed=True, num=2)

n = note(MID, y + 22, ["客户端确认收到了服务器的同步请求。", "确认号 `y+1` 表示收到了服务器的SYN包。", "下一个要发送的数据包序列号为 `x+1`。"])
y = n.y + n.h + 14 + 65
d.hmsg(C, S, y, ["[ACK]", "`seq = x + 1`", "`ack = y + 1`"], num=3)

p = d.pill(MID, y + 42, "连接已建立 (Connection ESTABLISHED)", "green", pad_x=22, h=34)

# ---- 数据传输 ----
yb = p.y + p.h + 44
d.band(yb, "数据传输阶段 (Data Transfer Phase)", kind="blue")
y = yb + 16 + 14 + 86
d.hmsg(C, S, y, ["[PSH, ACK] (携带10字节数据)", "`seq = x + 1`", "`ack = y + 1`", "`len = 10`"], num=4)

n = note(MID, y + 22, ["服务器成功接收到从 `x+1` 到 `x+10` 的10个字节。", "**ack号 = 接收到的起始seq + 数据长度**", "因此，期望客户端下一个字节从 `(x+1) + 10` 开始。"])
y = n.y + n.h + 14 + 44
d.hmsg(S, C, y, ["[ACK]", "`ack = x + 11`"], dashed=True, num=5)

n = note(MID, y + 22, ["客户端收到了确认。", "下一次发送数据将从 `seq = x + 11` 开始。"])

d.save(OUT, height=BOTTOM + 34)
print("content bottom:", n.y + n.h, "(底部参与者在", BOTTOM, ")")
