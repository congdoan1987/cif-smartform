#!/usr/bin/env python3
"""Đo bản A4 TRÊN TỆP PDF đã xuất (thẻ giả có vạch mốc).
Chạy: python3 tools/bench/run_a4pdf.py index.html [--n=3] [--out=ket-qua.json] [--png=thu_muc_anh]
Mỗi PDF được vẽ lại ở 600 dpi bằng pdftoppm rồi đo:
  - khung thẻ: vị trí 4 mép và kích thước so với thiết kế (mm)
  - vạch mốc in sẵn trên thẻ giả cách mép 3 mm: góc nghiêng còn lại (độ), mép thẻ lệch trong khung (mm), tỷ lệ co giãn
  - đọc lại mã QR trên bản A4 (thẻ có QR)
Máy đo: Chromium không giao diện trên máy chủ Linux — không phải iPhone."""
import asyncio, http.server, functools, threading, json, sys, os, base64, subprocess, tempfile, math
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
arg = {a.split("=")[0][2:]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
FILE = next((a for a in sys.argv[1:] if not a.startswith("--")), "index.html")
N = int(arg.get("n", 3)); OUT = arg.get("out", os.path.join(ROOT, "tools/bench/ket-qua-a4pdf.json")); PNG = arg.get("png", "")
DIR = os.path.dirname(os.path.abspath(FILE))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIR)); threading.Thread(target=srv.serve_forever, daemon=True).start()
DPI = 600; PX = DPI / 25.4
def raster(pdf_bytes):
    d = tempfile.mkdtemp(); p = os.path.join(d, "a.pdf"); open(p, "wb").write(pdf_bytes)
    subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-singlefile", "-png", p, os.path.join(d, "o")], check=True)
    return np.asarray(Image.open(os.path.join(d, "o.png")).convert("L"), dtype=np.float32)
def edge_scan(profile, thr=200.0):
    """vị trí (px, có phần lẻ) nơi profile lần đầu xuống dưới ngưỡng (từ trang trắng vào mép khung)"""
    idx = np.where(profile < thr)[0]
    if not len(idx): return None
    i = idx[0]
    if i == 0: return 0.0
    a, b = profile[i - 1], profile[i]
    return (i - 1) + (a - thr) / max(1e-6, a - b)
def frame(img, d):
    """d: khung thiết kế (mm) -> mép đo được (mm) trái, trên, phải, dưới"""
    L0, T0, R0, B0 = d["x"], d["y"], d["x"] + d["w"], d["y"] + d["h"]; m = 3.0
    rows = np.arange(int((T0 + d["h"] * 0.25) * PX), int((T0 + d["h"] * 0.75) * PX), 4)
    cols = np.arange(int((L0 + d["w"] * 0.25) * PX), int((L0 + d["w"] * 0.75) * PX), 4)
    def med(v): v = [x for x in v if x is not None]; return float(np.median(v)) if v else None
    x0 = int((L0 - m) * PX); left = med([edge_scan(img[r, x0:x0 + int(2 * m * PX)]) for r in rows]); left = None if left is None else x0 + left
    x1 = int((R0 + m) * PX); right = med([edge_scan(img[r, x1 - int(2 * m * PX):x1][::-1]) for r in rows]); right = None if right is None else x1 - right
    y0 = int((T0 - m) * PX); top = med([edge_scan(img[y0:y0 + int(2 * m * PX), c]) for c in cols]); top = None if top is None else y0 + top
    y1 = int((B0 + m) * PX); bot = med([edge_scan(img[y1 - int(2 * m * PX):y1, c][::-1]) for c in cols]); bot = None if bot is None else y1 - bot
    return [None if v is None else v / PX for v in (left, top, right, bot)]
def marker(img, fr, which):
    """vạch mốc 0,3 mm cách mép 3 mm: trả (độ lệch mm so với mép khung đo được, góc nghiêng độ)"""
    l, t, r, b = fr
    if None in fr: return None
    pts = []
    if which in ("top", "bottom"):
        for xm in np.arange(17.0, 60.0, 0.5):   # dọc vạch (15..62 mm trên thẻ)
            X = int((l + xm) * PX)
            lo, hi = ((t + 1.8), (t + 4.2)) if which == "top" else ((b - 4.2), (b - 1.8))
            seg = img[int(lo * PX):int(hi * PX), X]; w = np.clip(110 - seg, 0, None)
            if w.sum() < 50: continue
            pts.append((xm, lo + (np.arange(len(seg)) * w).sum() / w.sum() / PX))
    else:
        for ym in np.arange(22.0, 36.0, 0.5):   # 21..37 mm trên thẻ
            Y = int((t + ym) * PX)
            lo, hi = ((l + 1.8), (l + 4.2)) if which == "left" else ((r - 4.2), (r - 1.8))
            seg = img[Y, int(lo * PX):int(hi * PX)]; w = np.clip(110 - seg, 0, None)
            if w.sum() < 50: continue
            pts.append((ym, lo + (np.arange(len(seg)) * w).sum() / w.sum() / PX))
    if len(pts) < 8: return None
    a = np.array(pts); k, c0 = np.polyfit(a[:, 0], a[:, 1], 1); mid = np.median(a[:, 1])
    off = (mid - t) if which == "top" else (b - mid) if which == "bottom" else (mid - l) if which == "left" else (r - mid)
    return {"off": float(off - 3.0), "deg": float(math.degrees(math.atan(k))), "pos": float(mid)}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        pg = await b.new_page(); pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{os.path.basename(FILE)}"); await pg.wait_for_timeout(2500)
        for f in ["tools/bench/a4-bench.js", "tools/bench/a4pdf-bench.js"]: await pg.add_script_tag(content=open(os.path.join(ROOT, f), encoding="utf-8").read())
        first = json.loads(await pg.evaluate("a4PdfBench({n:1, kinds:['thang'], noPdf:true}).then(r=>JSON.stringify(r.rows[0]))"))   # lần đầu sau khi mở app
        R = json.loads(await pg.evaluate(f"a4PdfBench({{n:{N}}}).then(r=>JSON.stringify(r))"))
        batch = json.loads(await pg.evaluate("a4PdfBatch(20).then(r=>JSON.stringify(r))"))
        two = json.loads(await pg.evaluate("a4TwoOnOne(77).then(r=>JSON.stringify(r))"))
        await b.close()
    L = R["layout"]["design"]; rows = []
    for row in R["rows"]:
        if "pdf" not in row or not row["pdf"]: rows.append(row); continue
        img = raster(base64.b64decode(row["pdf"])); row["pdf"] = ""
        res = {}
        for side in ("front", "back"):
            d = L[side]; fr = frame(img, d)
            if None in fr: res[side] = {"frame": None}; continue
            pos = max(abs(fr[0] - d["x"]), abs(fr[1] - d["y"]), abs(fr[2] - d["x"] - d["w"]), abs(fr[3] - d["y"] - d["h"]))
            size = max(abs(fr[2] - fr[0] - d["w"]), abs(fr[3] - fr[1] - d["h"]))
            mk = {k: marker(img, fr, k) for k in (["top", "left", "right"] + (["bottom"] if side == "front" else []))}
            ok = {k: v for k, v in mk.items() if v}
            tilt = max([abs(v["deg"]) for v in ok.values()], default=None)
            shift = max([abs(v["off"]) for v in ok.values()], default=None)
            res[side] = {"pos": round(pos, 3), "size": round(size, 3), "tilt": None if tilt is None else round(tilt, 3), "shift": None if shift is None else round(shift, 3),
                         "markers": {k: (None if v is None else {"off": round(v["off"], 3), "deg": round(v["deg"], 3)}) for k, v in mk.items()}}
        row["do"] = res; rows.append(row)
        if PNG:
            os.makedirs(PNG, exist_ok=True); Image.fromarray(img.astype(np.uint8)).resize((int(img.shape[1] / 4), int(img.shape[0] / 4))).save(os.path.join(PNG, f"{row['kind']}_{row['seed']}.png"))
    if two.get("pdf"):
        img = raster(base64.b64decode(two["pdf"])); two["pdf"] = ""
        if PNG: Image.fromarray(img.astype(np.uint8)).resize((int(img.shape[1] / 4), int(img.shape[0] / 4))).save(os.path.join(PNG, "hai_mat_1_trang.png"))
        two["do"] = {}
        for side in ("front", "back"):
            fr = frame(img, L[side]); two["do"][side] = None if None in fr else {k: marker(img, fr, k) for k in ["top", "left"]}
    out = {"file": FILE, "layout": R["layout"], "first": first, "rows": rows, "batch": batch, "two": two, "may_do": "Chromium headless, Linux 2 nhân (không phải iPhone)"}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    by = {}
    for r in rows:
        k = r["kind"]; B = by.setdefault(k, {"n": 0, "pos": [], "size": [], "tilt": [], "shift": [], "t": [], "qr": [], "miss": 0})
        B["n"] += 1; B["t"].append(r.get("tSheet", 0))
        if r.get("qrBack") is not None: B["qr"].append(r["qrBack"]["ok"])
        for side, v in (r.get("do") or {}).items():
            if not v or v.get("frame", 1) is None or v.get("tilt") is None: B["miss"] += 1; continue
            B["pos"].append(v["pos"]); B["size"].append(v["size"]); B["tilt"].append(v["tilt"]); B["shift"].append(v["shift"])
    mx = lambda a: f"{max(a):.3f}" if a else "—"
    for k, B in by.items():
        print(f"{k:10} n={B['n']} khung lệch tối đa {mx(B['pos'])} mm, cỡ {mx(B['size'])} mm | nghiêng còn {mx(B['tilt'])}° | mép lệch trong khung {mx(B['shift'])} mm | không đo được {B['miss']} | QR đọc lại {sum(B['qr'])}/{len(B['qr'])} | dựng A4 {int(np.median(B['t']))} ms")
    print("lần đầu:", first.get("tSheet"), "ms; xuất PDF 20 hồ sơ:", batch, "; 2 mặt 1 trang:", {k: v for k, v in two.items() if k != "do"}, json.dumps(two.get("do"))[:300])
asyncio.run(main())
