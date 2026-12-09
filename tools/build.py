#!/usr/bin/env python3
"""Tạo 2 bản Smartform từ một nguồn chung: src/index.src.html

  python3 tools/build.py web                      -> index.html (GitHub Pages, mẫu CIF mã hoá)
  python3 tools/build.py claude TPL.b64 OUT.html  -> bản chạy trong Claude (nhúng mẫu CIF)

Khối chỉ dành cho một bản nằm giữa các dòng đánh dấu:
  #@claude ... #@end   |   #@web ... #@end
Tệp mẫu CIF gốc (TPL.b64) KHÔNG được đưa lên GitHub.
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

def build(target, tpl=None):
    out, mode = [], None
    for n, line in enumerate((ROOT / "src/index.src.html").read_text(encoding="utf-8").split("\n"), 1):
        s = line.strip()
        if s in ("#@claude", "#@web"):
            if mode: sys.exit(f"dòng {n}: khối lồng nhau")
            mode = s[2:]; continue
        if s == "#@end":
            if not mode: sys.exit(f"dòng {n}: #@end thừa")
            mode = None; continue
        if mode is None or mode == target: out.append(line)
    if mode: sys.exit("thiếu #@end")
    html = "\n".join(out)
    if target == "claude":
        if not tpl: sys.exit("bản claude cần tệp mẫu .b64")
        html = html.replace("@@TPL_B64@@", pathlib.Path(tpl).read_text().strip())
    elif "@@TPL_B64@@" in html:
        sys.exit("bản web không được chứa mẫu CIF gốc")
    return html

if __name__ == "__main__":
    t = sys.argv[1]
    if t == "web":
        (ROOT / "index.html").write_text(build("web"), encoding="utf-8"); print("-> index.html")
    elif t == "claude":
        pathlib.Path(sys.argv[3]).write_text(build("claude", sys.argv[2]), encoding="utf-8"); print("->", sys.argv[3])
    else: sys.exit(__doc__)
