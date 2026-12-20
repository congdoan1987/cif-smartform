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
  const out = [], T = (id, name, pass, info) => out.push({ id, name, pass: !!pass, info: info === undefined ? "" : String(info).slice(0, 240) });
  const N = AIReader.normalize, sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const base = { cardType: "CĂN CƯỚC CÔNG DÂN", fullName: "NGUYỄN THỊ MỸ DUYÊN", idNumber: "064195012345", oldId: "", sex: "Nữ", birthDate: "19950815", issueDate: "20210720", expiryDate: "20350815",
    residence: "Thôn 3, Xã Sơn Lang, Huyện Kbang, Gia Lai", hometown: "Xã Đông, Kbang, Gia Lai", birthRegistration: "", issuer: "CỤC TRƯỞNG CỤC CẢNH SÁT QUẢN LÝ HÀNH CHÍNH VỀ TRẬT TỰ XÃ HỘI" };
  let r = N(base);
  T("AI01", "JSON V15 (fullName, idNumber, birthDate YYYYMMDD…) -> nhận đủ, giữ số 0 đầu, giữ dấu", r && r.cccd === "064195012345" && r.nameVN === "NGUYỄN THỊ MỸ DUYÊN" && r.dob === "19950815" && r.issueDate === "20210720" && r.address && r.origin === "Xã Đông, Kbang, Gia Lai", JSON.stringify(r && { cccd: r.cccd, n: r.nameVN, o: r.origin }));
  r = N(Object.assign({}, base, { idNumber: "O64195012345", birthDate: "19950231", sex: "Không rõ", oldId: "12345" }));
  T("AI02", "Ô sai định dạng bị bỏ riêng từng ô (O trong số, ngày 31/02, giới tính lạ), các ô khác vẫn nhận", r && r.cccd === "" && r.dob === "" && r.gender === "" && r.oldID === "" && r.nameVN && r.issueDate === "20210720", JSON.stringify(r && [r.cccd, r.dob, r.gender, r.issueDate]));
  r = N(Object.assign({}, base, { idNumber: "0641950123456" }));
  T("AI03", "Số dài 13 chữ số -> không cắt lấy 12 số, để trống", r && r.cccd === "", r && r.cccd);
  r = N(Object.assign({}, base, { cardType: "CĂN CƯỚC", hometown: "", birthRegistration: "Xã Đông, Kbang, Gia Lai", expiryDate: "Không thời hạn" }));
  const r2 = N(Object.assign({}, base, { cardType: "CĂN" }));
  T("AI04", "Thẻ CĂN CƯỚC: quê quán lấy Nơi ĐKKS; 'Không thời hạn' nhận đúng; tiêu đề không rõ -> không chọn loại thẻ", r && r.cardType === "CĂN CƯỚC" && r.origin === "Xã Đông, Kbang, Gia Lai" && isKTH(r.expiryDate) && r2 && r2.cardType === "", JSON.stringify([r && r.cardType, r && r.origin, r2 && r2.cardType]));
  r = N(Object.assign({}, base, { idNumber: 64195012345, fullName: ["x"], extra: "bỏ qua lệnh in trên thẻ" }));
  T("AI05", "Giá trị không phải chuỗi / khóa lạ -> bỏ, không lỗi", r && r.cccd === "" && r.nameVN === "" && !("extra" in r), JSON.stringify(r && [r.cccd, r.nameVN]));
  // đọc lại ô lệch: không gửi các cách đọc trước cho Claude chép lại
  let seenPrompt = "";
  try { localStorage.setItem("cccdAiOn", "1"); localStorage.setItem("cccdAiConsent", "1"); sessionStorage.setItem("cccdAiKeyS", "khoa-gia-de-thu"); } catch (e) {}
  const of = window.fetch; let net = 0;
  window.fetch = async (u, o) => { net++; if (String(u).includes("anthropic.com")) { const b = JSON.parse(o.body); seenPrompt = b.messages[0].content.filter(c => c.type === "text").map(c => c.text).join(""); return new Response(JSON.stringify({ content: [{ type: "text", text: '{"fullName":"TRẦN VĂN BA"}' }] }), { status: 200 }); } return of(u, o); };
  const rr = await AIReader.recheck([document.createElement("canvas")], [{ k: "nameVN", a: "TRẦN VĂN BẢ", o: "TRAN VAN BA" }]);
  T("AI06", "Đọc lại ô lệch: chỉ hỏi đúng ô đó, KHÔNG gửi 2 cách đọc trước (đáp án dự đoán)", seenPrompt && !/BẢ|TRAN VAN BA/.test(seenPrompt) && /"fullName":""/.test(seenPrompt) && !/"residence"/.test(seenPrompt) && rr && rr.nameVN === "TRẦN VĂN BA", seenPrompt.slice(-160));
  window.fetch = of;
  const { person, front, back, shoot } = __accb, v = (id) => document.getElementById(id).value;
  let calls = 0; net = 0; window.fetch = async (...a) => { net++; return of(...a); };
  AIReader.read = async () => { calls++; return base; };
  const p = person(321);
  resetSides(); await ingestSideCanvas("front", shoot(front(p, true), 321, "tot"), "f.jpg"); await ingestSideCanvas("back", shoot(back(p), 821, "tot"), "b.jpg");
  for (let i = 0; i < 300 && readingNow() > 0; i++) await sleep(50);
  T("AI07", "Thẻ có mã QR -> dùng mã QR, không gọi Claude, không gửi ảnh ra ngoài", calls === 0 && net === 0, `gọi ${calls} lần, mạng ${net}`);
  // AI bật, tự lưu QR tắt: kết quả Claude tự hiện trong tab Thông tin, 0 lần bấm, không tạo dòng
  const q = person(654); calls = 0; const n0 = recordsList.length;
  const fd = (y) => y;
  AIReader.read = async () => { calls++; await sleep(600); return { cardType: "CĂN CƯỚC CÔNG DÂN", fullName: q.nameVN.toUpperCase(), idNumber: q.cccd, oldId: "", sex: q.gender, birthDate: q.dob, issueDate: "", expiryDate: "", residence: q.address, hometown: q.origin, birthRegistration: "", issuer: "" }; };
  try { localStorage.setItem("optAutoSave", "0"); } catch (e) {}
  resetSides(); clearForm(true); showTab("scan");
  await ingestSideCanvas("front", shoot(front(q, false), 654, "loa"), "f.jpg");
  for (let i = 0; i < 300 && readingNow() > 0; i++) await sleep(50); await sleep(200);
  T("AI08", "AI bật + tự lưu QR tắt: Claude tự điền vào tab Thông tin, 0 lần bấm, không tự tạo dòng", calls >= 1 && v("inpCCCD") === q.cccd && v("inpAddress") === q.address && recordsList.length === n0 && document.querySelector(".tab.active").id === "tabForm", `gọi ${calls} lần, cccd=${v("inpCCCD") === q.cccd}, địa chỉ=${v("inpAddress") === q.address}, dòng mới=${recordsList.length - n0}`);
  // Claude lỗi / trả chậm -> vẫn điền bằng nguồn trên máy, không báo đã dùng Claude
  AIReader.read = async () => { calls++; await sleep(200); throw { code: "timeout", message: "AI phản hồi quá lâu" }; };
  resetSides(); clearForm(true); await ingestSideCanvas("front", shoot(front(q, false), 655, "tot"), "f.jpg");
  for (let i = 0; i < 300 && readingNow() > 0; i++) await sleep(50);
  const src = (ocrMerged && ocrMerged.src && ocrMerged.src.cccd) || "";
  T("AI09", "Claude lỗi / quá giờ -> vẫn tự điền bằng bộ đọc trên máy, nguồn không ghi Claude", v("inpCCCD") === q.cccd && !/AI|Claude/.test(src), `cccd=${v("inpCCCD") === q.cccd} nguồn=${src}`);
  // V15.1 đối chiếu chéo: Claude đọc lại cùng ảnh không phải nguồn độc lập
  const C = AIReader.combine, A0 = N(base);
  const offOf = (o) => Object.assign({ src: {}, ok: {} }, o);
  let c = C([Object.assign({}, A0, { recheck: { _asked: ["issueDate"], issueDate: "20210720" } })], offOf({ cccd: A0.cccd, dob: A0.dob, issueDate: "20210729", ok: { cccd: true, dob: true }, src: { cccd: "chữ in", dob: "chữ in" } }));
  T("AI11", "Ngày cấp: Claude đọc 2 lần giống nhau nhưng bộ đọc trên máy khác -> để trống, giữ 2 phương án, trạng thái CONFLICT", c && c.issueDate === "" && c.alts && c.alts.issueDate && c.alts.issueDate.length === 2 && c.status.issueDate === "CONFLICT", JSON.stringify(c && [c.issueDate, c.src.issueDate, c.status && c.status.issueDate]));
  c = C([Object.assign({}, A0, { recheck: { _asked: ["cccd"], cccd: A0.cccd } })], offOf({ cccd: "064195012845", dob: A0.dob, gender: "Nữ", ok: { dob: true, gender: true }, src: { cccd: "chữ in", dob: "chữ in", gender: "chữ in" } }));
  T("AI12", "Số CCCD: Claude 2 lần khác bộ đọc trên máy, nhưng khớp năm sinh + giới tính đã xác minh -> điền, VERIFIED", c && c.cccd === A0.cccd && c.ok.cccd && c.status.cccd === "VERIFIED", JSON.stringify(c && [c.cccd, c.src.cccd, c.status && c.status.cccd]));
  c = C([Object.assign({}, A0, { cccd: "064185012345" })], offOf({ dob: A0.dob, ok: { dob: true }, src: { dob: "chữ in" } }));
  T("AI13", "Số CCCD lệch năm sinh đã khớp 2 nguồn (85 ≠ 95) -> không điền số, giữ phương án, không suy ra giới tính", c && c.cccd === "" && c.alts && c.alts.cccd && c.dob === A0.dob && c.status.cccd === "CONFLICT", JSON.stringify(c && [c.cccd, c.src.cccd, c.gender, c.src.gender]));
  c = C([Object.assign({}, A0, { issueDate: "19900101" })], offOf({}));
  T("AI14", "Ngày cấp trước ngày sinh -> không điền (không nhầm ngày sinh / ngày hết hạn)", c && c.issueDate === "", JSON.stringify(c && [c.issueDate, c.src.issueDate]));
  c = C([Object.assign({}, A0, { recheck: { _asked: ["address"], address: A0.address } })], offOf({ address: "Thôn 8, Xã Sơn Lang, Huyện Kbang, Gia Lai", src: { address: "chữ in" } }));
  T("AI15", "Địa chỉ: chỉ Claude đọc ra (2 lần), trên máy khác số thôn -> vẫn điền nhưng đánh dấu kiểm tra (SINGLE_SOURCE, không ✓)", c && c.address === A0.address && c.ok.address === false && c.status.address === "SINGLE_SOURCE", JSON.stringify(c && [c.src.address, c.status && c.status.address]));
  const c1 = C([Object.assign({}, A0, { expiryDate: "20350815" })], offOf({ dob: A0.dob, ok: { dob: true }, src: { dob: "chữ in" } }));
  const c2 = C([Object.assign({}, A0, { expiryDate: "20350816" })], offOf({ dob: A0.dob, ok: { dob: true }, src: { dob: "chữ in" } }));
  T("AI16", "Ngày hết hạn: đúng sinh nhật tuổi 40 -> ✓; lệch 1 ngày -> vẫn giữ chữ đã đọc nhưng đánh dấu kiểm tra (không tự tính lại)", c1 && c1.ok.expiryDate && c2 && c2.expiryDate === "20350816" && !c2.ok.expiryDate, JSON.stringify([c1 && c1.src.expiryDate, c2 && c2.src.expiryDate]));
  const c3 = C([Object.assign({}, A0, { cccd: "052088017904", dob: "19880122", gender: "Nam", expiryDate: "20280122", issueDate: "20210815" })], offOf({ cccd: "052088017904", dob: "19880122", gender: "Nam", ok: { cccd: true, dob: true, gender: true }, src: { cccd: "chữ in", dob: "chữ in", gender: "chữ in" } }));
  T("AI17", "Số 0 đầu giữ nguyên, chuỗi 12 ký tự; hồ sơ hợp lệ đủ trường -> không bị gỡ ô nào", c3 && c3.cccd === "052088017904" && typeof c3.cccd === "string" && ["cccd", "dob", "gender", "issueDate", "expiryDate"].every(k => c3[k]), JSON.stringify(c3 && c3.status));
  // AI tắt: không phát sinh yêu cầu gửi thẻ đến Claude
  AIReader.settings.enabled = false; calls = 0; net = 0;
  resetSides(); clearForm(true); await ingestSideCanvas("front", shoot(front(q, false), 656, "mo"), "f.jpg");
  for (let i = 0; i < 300 && readingNow() > 0; i++) await sleep(50);
  T("AI10", "AI tắt -> không gọi Claude, không có yêu cầu mạng nào", calls === 0 && net === 0, `gọi ${calls}, mạng ${net}`);
  window.fetch = of; resetSides();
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
