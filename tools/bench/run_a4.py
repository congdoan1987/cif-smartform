#!/usr/bin/env python3
"""Đo độ chính xác cắt thẻ cho bản A4.  python3 tools/bench/run_a4.py [N] [-v]"""
import asyncio, json, sys, pathlib, http.server, threading, functools
ROOT = pathlib.Path(__file__).resolve().parents[2]
from playwright.async_api import async_playwright


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


async def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    N = int(args[0]) if args else 42
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(ROOT)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{s.server_address[1]}/index.html"); await pg.wait_for_timeout(1500)
        await pg.add_script_tag(content=(ROOT / "tools/bench/a4-bench.js").read_text(encoding="utf-8"))
        r = await pg.evaluate(f"a4Bench({N}, {{rot: {'true' if '--rot' in sys.argv else 'false'}}})")
        rows = r.pop("rows"); print(json.dumps(r))
        if "-v" in sys.argv:
            for x in rows: print(json.dumps(x, ensure_ascii=False))
        if errs: print("PAGE ERRORS:", errs[:3])
        await b.close()

asyncio.run(main())
