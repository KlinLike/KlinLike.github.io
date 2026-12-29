"""示例：双泳道流程图（Server / Client 调用流程）。

对应文章 content/posts/2024-12-29-socket-programming-basics-1.md
运行（仓库根目录）：python .cursor/skills/blog-svg-diagram/examples/socket_flow.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from svgkit import Svg  # noqa: E402

OUT = "static/images/2024-12-29-socket-programming-basics-1.svg"

d = Svg(820, 886, "Socket 通信流程：Server 依次调用 bind、listen、accept、read、write、close，Client 调用 connect、write、read、close")

# 泳道容器
d.container(24, 24, 360, 838)
d.container(516, 380, 280, 482)
d.pill(204, 58, "Server", "accent", pad_x=26)
d.pill(656, 414, "Client", "accent", pad_x=26)

# Server 侧
SX, SW = 204, 320
bind = d.box(SX, 92, ["`bind()`", "将socket绑定到本地IP"], "green", w=SW)
listen = d.box(SX, 198, ["`listen()`", "进入监听状态，从主动套接字", "转为被动套接字。", "`listen()`不阻塞，只改变状态"], "green", w=SW)
accept = d.box(SX, 348, ["`accept()`", "从监听套接字的连接队列中提取第一个", "连接请求并为请求建立新套接字"], "green", w=SW)
read = d.box(SX, 566, ["`read()`", "从socket读取信息"], "green", w=SW)
write = d.box(SX, 672, ["`write()`", "向socket写入信息"], "green", w=SW)
close = d.box(SX, 778, ["`close()`"], "green", w=SW)

# Client 侧
CX, CW = 656, 240
connect = d.box(CX, 458, ["`connect()`", "连接到指定端口 (IP:Port)"], "blue", w=CW)
cwrite = d.box(CX, 577, ["`write()`"], "blue", w=CW)
cread = d.box(CX, 683, ["`read()`"], "blue", w=CW)
cclose = d.box(CX, 777, ["`close()`"], "blue", w=CW)

# 纵向流程
for a, b in ((bind, listen), (listen, accept), (accept, read), (read, write), (write, close),
             (connect, cwrite), (cwrite, cread), (cread, cclose)):
    d.edge([a.bottom, b.top])

# 跨泳道：三次握手 / 数据收发
y = connect.cy
d.edge([connect.left, (SX, y)], "hi")
d.label(450, y - 34, "三次握手，")
d.label(450, y - 15, "中止 accept 的阻塞", size=13)
d.edge([cwrite.left, read.right], "hi")
d.edge([write.right, cread.left], "hi")

d.save(OUT)
