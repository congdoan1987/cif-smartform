#!/usr/bin/env python3
"""Đo toàn luồng đọc thẻ trên ảnh GIẢ có đáp án (tools/bench/flow-bench.js).
Chạy:  python3 tools/bench/run_flow.py index.html [--n=5] [--cold=5] [--batch=50] [--out=ten.json]
  --n      số thẻ mỗi bài thử (QR rõ, QR hỏng, không QR, nghiêng, mờ, lóa, tối, ảnh trùng, ghép nhầm…)
  --cold   số lần mở app mới để đo riêng thẻ ĐẦU TIÊN (lần đầu) — mỗi lần đọc 1 thẻ có QR và 1 thẻ không QR
  --batch  số hồ sơ đọc liên tiếp trong một phiên (lô)
Máy đo: Chromium không giao diện trên máy chủ Linux 2 nhân — KHÔNG phải iPhone; số đo chỉ để so trước/sau."""
import asyncio, http.server, functools, threading, json, sys, os
from playwright.async_api import async_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
arg = {a.split("=")[0][2:]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}
FILE = next((a for a in sys.argv[1:] if not a.startswith("--")), "index.html")
N, COLD, BATCH = int(arg.get("n", 5)), int(arg.get("cold", 5)), int(arg.get("batch", 0))
AI = arg.get("ai", "")   # "mock" = Claude giả (mô phỏng)
KINDS = arg.get("kinds", "")
OUT = arg.get("out", os.path.join(ROOT, "tools/bench/ket-qua-luong-doc.json"))
DIR = os.path.dirname(os.path.abspath(FILE)) if os.path.isabs(FILE) else ROOT
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIR)); threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/{os.path.basename(FILE)}"
SCRIPTS = ["tools/bench/a4-bench.js", "tools/bench/accuracy-bench.js", "tools/bench/flow-bench.js"]
async def page(b):
    pg = await b.new_page(viewport={"width": 430, "height": 932})
    pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
    await pg.goto(URL); await pg.wait_for_timeout(2500)
    for f in SCRIPTS: await pg.add_script_tag(content=open(os.path.join(ROOT, f), encoding="utf-8").read())
    return pg
async def main():
    res = {"file": FILE, "may_do": "Chromium headless, Linux 2 nhân (không phải iPhone)"}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        cold = []
        for i in range(COLD):
            for kind in ["qr_ro", "khong_qr"]:
                pg = await page(b)
                cold.append(json.loads(await pg.evaluate(f"flowBenchFirst('{kind}', {30000 + i * 7}).then(r=>JSON.stringify(r))")))
                await pg.close()
        res["lan_dau"] = cold
        pg = await page(b)
        await pg.evaluate("flowBenchFirst('khong_qr', 31999)")   # khởi động, không tính
        kk = json.dumps(KINDS.split(",")) if KINDS else "undefined"
        res["chinh"] = json.loads(await pg.evaluate(f"flowBench({{n:{N}, ai:'{AI}', kinds:{kk}}}).then(r=>JSON.stringify(r))"))
        if BATCH:
            res["lo"] = json.loads(await pg.evaluate(f"flowBenchBatch({BATCH}, 'khong_qr').then(r=>JSON.stringify(r))"))
        await b.close()
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    by = res["chinh"]["by"]
    for k, v in by.items():
        extra = f" chặn ghép {v.get('chan')}/{v['n']} lọt ghép {v.get('ghepLan')}" if "chan" in v else ""
        print(f"{k:12} n={v['n']} đủ đúng {v['perfect']} | ô sai tự điền {v['saiTuDien']} (xanh {v['saiXanh']}) | ô cần kiểm tra {v['canKiemTra']} | hiện {v['tShow']} xong {v['tDone']}{extra}")
    print("đổi thẻ:", res["chinh"]["doiThe"], " sửa tay:", res["chinh"]["suaTay"])
    if "lo" in res: print("lô:", json.dumps(res["lo"]["by"], ensure_ascii=False)[:400])
    print("lần đầu:", [(r["kind"], r["tShow"], r["tDone"]) for r in res["lan_dau"]])
asyncio.run(main())
