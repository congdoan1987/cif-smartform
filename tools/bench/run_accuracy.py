#!/usr/bin/env python3
"""Đo độ chính xác đọc CCCD trên bộ dữ liệu GIẢ có đáp án (tools/bench/accuracy-bench.js).
Chạy:  python3 tools/bench/run_accuracy.py [index.html] [số_thẻ_mỗi_điều_kiện=10] [--qr]
In: số hồ sơ đúng toàn bộ, sai-mà-báo-xanh, cần kiểm tra tay, thời gian TB / P95, đúng từng trường."""
import asyncio, http.server, functools, threading, json, sys, os
from playwright.async_api import async_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
FILE = args[0] if args else "index.html"; N = int(args[1]) if len(args) > 1 else 10; QR = "--qr" in sys.argv
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
        pg = await b.new_page(); await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{FILE}"); await pg.wait_for_timeout(2500)
        for f in ["tools/bench/a4-bench.js", "tools/bench/accuracy-bench.js"]:
            await pg.add_script_tag(content=open(os.path.join(ROOT, f), encoding="utf-8").read())
        r = json.loads(await pg.evaluate(f"accuracyBench({{n:{N}, qr:{'true' if QR else 'false'}}}).then(r=>JSON.stringify(r))"))
        await b.close()
    print(json.dumps({k: r[k] for k in ["n", "perfect", "silentWrongRecords", "needManual", "avgMs", "p95Ms"]}, ensure_ascii=False))
    for k, v in r["byField"].items(): print(f"  {k:11} đúng {v['dung']}/{sum(v.values())}  sai-báo-xanh {v['SAI_XANH']}  sai-báo-vàng {v['sai_vang']}  trống {v['trong']}")
    print("  theo điều kiện:", json.dumps(r["byCond"], ensure_ascii=False))
    out = os.path.join(ROOT, "tools/bench", "ket-qua-do-chinh-xac" + ("-qr" if QR else "") + ".json"); json.dump(r, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
asyncio.run(main())
