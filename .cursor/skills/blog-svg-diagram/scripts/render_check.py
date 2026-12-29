"""用 Edge / Chrome 无头模式把 SVG 截成 PNG，便于在改图时检查浅色 / 深色效果。

用法（在仓库根目录）:
    python .cursor/skills/blog-svg-diagram/scripts/render_check.py static/images/xxx.svg [更多svg...]

输出到系统临时目录下的 svgcheck/，文件名 <svg名>.light.png / .dark.png，
终端打印出路径，用 Read 工具查看即可。截图用完不需要提交。
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_browser():
    for p in CANDIDATES:
        if os.path.exists(p):
            return p
    sys.exit("找不到 Edge / Chrome，请手动安装或修改 CANDIDATES")


def size_of(svg: Path):
    head = svg.read_text(encoding="utf-8")[:600]
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', head)
    return (int(float(m.group(1))), int(float(m.group(2)))) if m else (800, 600)


def main(args):
    if not args:
        sys.exit(__doc__)
    browser = find_browser()
    out = Path(tempfile.gettempdir()) / "svgcheck"
    out.mkdir(exist_ok=True)
    for a in args:
        svg = Path(a).resolve()
        w, h = size_of(svg)
        # Blink 的枚举是 kDark=0、kLight=1（与直觉相反）。显式指定两种模式，不依赖系统当前主题。
        for scheme, flag in (("light", ["--blink-settings=preferredColorScheme=1"]),
                             ("dark", ["--blink-settings=preferredColorScheme=0"])):
            png = out / f"{svg.stem}.{scheme}.png"
            cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                   "--force-device-scale-factor=1", f"--window-size={w},{h}",
                   f"--screenshot={png}", *flag, svg.as_uri()]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
            print(png)


if __name__ == "__main__":
    main(sys.argv[1:])
