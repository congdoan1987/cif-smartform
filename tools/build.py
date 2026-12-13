#!/usr/bin/env python3
"""Tạo 2 bản Smartform từ một nguồn chung: src/index.src.html

  python3 tools/build.py web                      -> index.html (GitHub Pages, mẫu CIF mã hoá)
  python3 tools/build.py claude TPL.b64 OUT.html  -> bản chạy trong Claude (nhúng mẫu CIF)

Khối chỉ dành cho một bản nằm giữa các dòng đánh dấu:
  #@claude ... #@end   |   #@web ... #@end
Tệp mẫu CIF gốc (TPL.b64) KHÔNG được đưa lên GitHub.

Bộ đọc mã QR zxing-cpp (gói zxing-wasm, vendor/zxing-wasm) được nhúng thẳng vào trang
(@@ZXING_JS@@, @@ZXING_WASM_GZ@@) để chạy offline, không tải gì từ mạng.
"""
import sys, pathlib, gzip, base64, hashlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

ZX = ROOT / "vendor/zxing-wasm"
ZX_WASM_SHA256 = "98354cd653ca45dd875673c34ab4b0e995672f3eda758d6ab79a1ed8b77811f1"   # zxing-wasm 3.1.9 (reader)
# thêm hàm đọc ĐỒNG BỘ (sau khi đã nạp xong module) để dùng chung với bộ đọc QR cũ — đặt cùng phạm vi với hàm đọc gốc Se()
ZX_SYNC = ("var __zxm=null;function __zxSync(t,o){let r=__zxm;if(!r)return null;let n=j({},w,o||w),a=me(n),d=t.data,"
           "s=d.byteLength/4,c=r._malloc(s),i;if(!c)return null;try{O(d,r.HEAPU8.subarray(c,c+s));i=r.readBarcodesFromPixmap(c,t.width,t.height,a)}"
           "finally{r._free(c)}try{let e=[],z=i.size();for(let k=0;k<z;++k)e.push(ge(i.get(k)));return e}finally{i.delete()}}")
ZX_EXPORT = "e.__zxSetModule=function(m){__zxm=m},e.readBarcodesSync=__zxSync,"

def zxing():
    js = (ZX / "zxing_reader.iife.js").read_text(encoding="utf-8")
    a, b = "async function Se(e,t){", "return e.BARCODE_FORMATS="
    if js.count(a) != 1 or js.count(b) != 1: sys.exit("zxing: không tìm thấy chỗ chèn hàm đọc đồng bộ")
    js = js.replace(a, ZX_SYNC + a).replace(b, "return " + ZX_EXPORT + b[len("return "):])
    if "</script" in js.lower(): sys.exit("zxing: mã có </script>")
    wasm = (ZX / "zxing_reader.wasm").read_bytes()
    if hashlib.sha256(wasm).hexdigest() != ZX_WASM_SHA256: sys.exit("zxing: tệp wasm không đúng bản")
    gz = gzip.compress(wasm, compresslevel=9, mtime=0)
    return js, base64.b64encode(gz).decode()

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
    zjs, zgz = zxing()
    if html.count("@@ZXING_JS@@") != 1 or html.count("@@ZXING_WASM_GZ@@") != 1: sys.exit("thiếu chỗ nhúng zxing")
    html = html.replace("@@ZXING_JS@@", zjs).replace("@@ZXING_WASM_GZ@@", zgz)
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
