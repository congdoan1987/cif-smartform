#!/usr/bin/env python3
"""Chạy bộ đo đọc QR trên Chrome không giao diện.  python3 tools/bench/run.py [N] [maxFrames]"""
import asyncio, json, sys, pathlib, http.server, threading, functools
ROOT = pathlib.Path(__file__).resolve().parents[2]
from playwright.async_api import async_playwright
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=str(ROOT))
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s
async def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 120; F = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    srv = serve()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html"); await pg.wait_for_timeout(1500)
        await pg.add_script_tag(content=(ROOT / "tools/bench/qr-bench.js").read_text(encoding="utf-8"))
        extra = sys.argv[3] if len(sys.argv) > 3 else ""
        r = await pg.evaluate(f"qrBench({N}, {F}{', ' + extra if extra else ''})")
        print(json.dumps(r, ensure_ascii=False)); 
        if errs: print("PAGE ERRORS:", errs[:5])
        await b.close()
asyncio.run(main())
