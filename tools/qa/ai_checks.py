#!/usr/bin/env python3
"""Kiểm tra phần AI KHÔNG cần mạng: thay hàm gọi AI bằng câu trả lời giả (đúng định dạng prompt V10),
rồi kiểm tra app kiểm tra kiểu/giá trị, xử lý mâu thuẫn, ảnh có 2 người, không gửi gì ra ngoài.
Chạy: python3 tools/qa/ai_checks.py index.html"""
import asyncio, http.server, functools, threading, json, sys, os
from playwright.async_api import async_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FILE = sys.argv[1] if len(sys.argv) > 1 else "index.html"
DIR = os.path.dirname(os.path.abspath(FILE))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIR)); threading.Thread(target=srv.serve_forever, daemon=True).start()
CASES = r"""
(async () => {
  const out = [], T = (id, name, pass, info) => out.push({ id, name, pass: !!pass, info: info === undefined ? "" : String(info).slice(0, 220) });
  const N = AIReader.normalize, sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const base = { so_cccd: "064195012345", ho_ten: "NGUYỄN THỊ MỸ DUYÊN", gioi_tinh: "Nữ", ngay_sinh: "15/08/1995", ngay_cap: "20/07/2021", ngay_het_han: "15/08/2035",
    loai_the: "CĂN CƯỚC CÔNG DÂN", que_quan_hoac_noi_dkks: "Xã Đông, Kbang, Gia Lai", noi_thuong_tru_hoac_cu_tru: "Thôn 3, Xã Sơn Lang, Huyện Kbang, Gia Lai", mrz: null, so_cmnd_cu: null };
  let r = N(base);
  T("AI01", "Định dạng AI bản gốc (so_cccd, ho_ten…) -> nhận đủ, giữ số 0 đầu, giữ dấu, đổi ngày đúng", r && r.cccd === "064195012345" && /MỸ/i.test(r.nameVN) && r.dob === "19950815" && r.issueDate === "20210720", JSON.stringify(r && { cccd: r.cccd, nameVN: r.nameVN, dob: r.dob }));
  r = N(Object.assign({}, base, { ngay_het_han: "KHÔNG THỜI HẠN" }));
  T("AI02", "Hết hạn 'KHÔNG THỜI HẠN' -> nhận đúng", r && isKTH(r.expiryDate), r && r.expiryDate);
  // AI đọc trên ảnh khác bộ đọc trên máy -> TỰ CHỌN (như bản gốc), không để trống chờ xác nhận
  const off = { cccd: "064195012345", nameVN: "Nguyễn Thị My Duyên", dob: "19950815", src: { cccd: "MRZ", nameVN: "chữ in", dob: "MRZ" }, ok: { cccd: true, nameVN: false, dob: true } };
  const c = AIReader.combine([N(base)], off);
  T("AI03", "AI và bộ đọc trên máy khác nhau -> tự điền 1 giá trị (không bỏ trống chờ chọn)", c && c.nameVN && c.cccd === "064195012345", c && (c.nameVN + " • " + c.src.nameVN));
  try { localStorage.setItem("cccdAiOn", "1"); localStorage.setItem("cccdAiConsent", "1"); sessionStorage.setItem("cccdAiKeyS", "khoa-gia-de-thu"); } catch (e) {}
  let calls = 0, net = 0; const of = window.fetch; window.fetch = async (...a) => { net++; return of(...a); };
  const { person, front, back, shoot } = __accb, p = person(321);
  AIReader.read = async () => { calls++; return base; };
  resetSides(); await ingestSideCanvas("front", shoot(front(p, true), 321, "tot"), "f.jpg"); await ingestSideCanvas("back", shoot(back(p), 821, "tot"), "b.jpg");
  for (let i = 0; i < 300 && readingNow() > 0; i++) await sleep(50);
  T("AI04", "Thẻ có mã QR -> dùng mã QR, không gọi AI, không gửi ảnh ra ngoài", calls === 0 && net === 0, `gọi AI ${calls} lần, mạng ${net}`);
  // không QR: AI đọc SONG SONG với bộ đọc trên máy và tự điền vào ô, không hỏi xác nhận
  const q = person(654); calls = 0;
  AIReader.read = async () => { calls++; await sleep(300); return { so_cccd: q.cccd, ho_ten: q.nameVN.toUpperCase(), gioi_tinh: q.gender, ngay_sinh: q.dob.slice(6) + "/" + q.dob.slice(4, 6) + "/" + q.dob.slice(0, 4),
    ngay_cap: null, ngay_het_han: null, loai_the: "CĂN CƯỚC CÔNG DÂN", que_quan_hoac_noi_dkks: q.origin, noi_thuong_tru_hoac_cu_tru: q.address, mrz: null, so_cmnd_cu: null }; };
  resetSides(); clearForm(true); await ingestSideCanvas("front", shoot(front(q, false), 654, "loa"), "f.jpg");
  for (let i = 0; i < 300 && readingNow() > 0; i++) await sleep(50); await sleep(200);
  const v = (id) => document.getElementById(id).value;
  T("AI05", "Không QR -> AI đọc song song, tự điền vào ô Thông tin, không có bước xác nhận", calls >= 1 && v("inpCCCD") === q.cccd && v("inpNameVN") && !document.querySelector("[data-confirm]"), `gọi AI ${calls} lần, cccd=${v("inpCCCD") === q.cccd}, tên=${v("inpNameVN")}`);
  // AI lỗi mạng -> vẫn điền bằng bộ đọc trên máy
  AIReader.read = async () => { calls++; throw new TypeError("Failed to fetch"); };
  resetSides(); clearForm(true); await ingestSideCanvas("front", shoot(front(q, false), 655, "tot"), "f.jpg");
  for (let i = 0; i < 300 && readingNow() > 0; i++) await sleep(50);
  T("AI06", "AI lỗi mạng -> vẫn tự điền bằng bộ đọc trên máy, báo rõ", v("inpCCCD") === q.cccd, `cccd=${v("inpCCCD")} cần ${q.cccd} trạng thái=${document.getElementById("statusText").textContent.slice(0,90)}`);
  window.fetch = of; AIReader.settings.enabled = false; resetSides();
  return out;
})()
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 430, "height": 932})
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{os.path.basename(FILE)}"); await pg.wait_for_timeout(2500)
        for f in ["tools/bench/a4-bench.js", "tools/bench/accuracy-bench.js"]:
            await pg.add_script_tag(content=open(os.path.join(ROOT, f), encoding="utf-8").read())
        res = await pg.evaluate(CASES)
        await b.close()
    for r in res: print(r["id"], "PASS" if r["pass"] else "FAIL", r["name"], "—", r["info"])
    print("==", sum(r["pass"] for r in res), "/", len(res), "đạt")
    json.dump(res, open(os.path.join(ROOT, "tools/qa/ket-qua-ai.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(0 if all(r["pass"] for r in res) else 1)
asyncio.run(main())
