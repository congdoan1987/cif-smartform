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
  let calls = 0, net = 0; const of = window.fetch, hoi = [];
  let traLoi = "Xã Đông Mẫu, Huyện Thử, Quảng Nam";
  window.fetch = async (u, o) => { net++; if (!String(u).includes("anthropic.com")) return of(u, o);
    hoi.push(JSON.parse(o.body).messages[0].content.filter(c => c.type === "text").map(c => c.text).join("")); await sleep(300);
    if (!traLoi) return new Response("{}", { status: 500 });
    return new Response(JSON.stringify({ content: [{ type: "text", text: JSON.stringify({ que_quan_hoac_noi_dkks: traLoi, loai_the: "CĂN CƯỚC CÔNG DÂN" }) }] }), { status: 200 }); };
  const { person, front, back, shoot } = __accb, p = person(321);
  AIReader.read = async () => { calls++; return base; };
  const doi = async () => { for (let i = 0; i < 600 && readingNow() > 0; i++) await sleep(50); };
  resetSides(); await ingestSideCanvas("front", shoot(front(p, true), 321, "tot"), "f.jpg"); await ingestSideCanvas("back", shoot(back(p), 821, "tot"), "b.jpg");
  await doi();
  const chiQue = hoi.length === 1 && /que_quan_hoac_noi_dkks/.test(hoi[0]) && !/so_cccd|"ho_ten"|ngay_sinh|noi_thuong_tru/.test(hoi[0]) && !hoi[0].includes(p.cccd);
  T("AI04", "Thẻ có mã QR -> các mục trong QR lấy theo QR; Claude chỉ được hỏi 1 lần, đúng mục quê quán", calls === 0 && net === 1 && chiQue && document.getElementById("inpCCCD").value === p.cccd, `đọc cả thẻ ${calls} lần, mạng ${net}`);
  T("AI20", "Quê quán do Claude đọc được tự điền, ✓, không dùng chữ của bộ đọc trên máy", document.getElementById("inpOrigin").value === traLoi && ocrMerged.ok.origin && /^Claude/.test(ocrMerged.src.origin), ocrMerged.src.origin);
  T("AI21", "Lọc chữ rác: bỏ chữ đọc hỏng, giữ địa danh thật (kể cả tên dân tộc, viết tắt)", !placeReadable("aĐông Mẫu, Ẩ N L Ả -Tnử pnó cuảng Nàm QGuảng Naom") && ["Xã Đông, KBang, Gia Lai", "KRông Pa, Gia Lai", "Đăk Tơ Lung, Kon Rẫy, Kon Tum", "Thôn 3, TT. KBang, Gia Lai", "P. 5, TP. Tuy Hòa, Phú Yên", "H'Ra, Mang Yang, Gia Lai", "Ia O, Ia Grai, Gia Lai", "Kông Lơng Khơng, Kbang, Gia Lai", "Ea H'Leo, Đắk Lắk", "Hoài Châu Bắc, Thị xã Hoài Nhơn, Bình Định", "Ý Yên, Nam Định"].every(placeReadable), "");
  { const n0 = net, giu = traLoi; traLoi = "";
    resetSides(); clearForm(true); await ingestSideCanvas("front", shoot(front(p, true), 321, "tot"), "f.jpg"); await doi();
    const o = document.getElementById("inpOrigin").value;
    T("AI22", "Claude lỗi mạng -> không treo, vẫn điền theo QR; quê quán lấy bộ đọc trên máy nếu đọc được", document.getElementById("inpCCCD").value === p.cccd && (!o || placeReadable(o)) && net === n0 + 1, o ? "có quê quán" : "trống");
    traLoi = giu; localStorage.setItem("cccdAiConsent", "0"); const n1 = net;
    resetSides(); clearForm(true); await ingestSideCanvas("front", shoot(front(p, true), 321, "tot"), "f.jpg"); await doi();
    T("AI23", "Chưa đồng ý gửi ảnh cho AI -> thẻ có QR không gửi gì ra ngoài", net === n1, `mạng +${net - n1}`);
    localStorage.setItem("cccdAiConsent", "1");
    resetSides(); clearForm(true); await ingestSideCanvas("front", shoot(front(p, true), 321, "tot"), "f.jpg"); await ingestSideCanvas("back", shoot(back(p), 821, "tot"), "b.jpg"); await doi(); }
  // ---- mã QR đứng trước Claude và chữ in ----
  {
    const vv = (id) => document.getElementById(id).value, flip = (n, idx) => n.split("").map((c, i) => idx.includes(i) ? String((+c + 1) % 10) : c).join("");
    const chips = () => document.querySelectorAll('.af-alt[data-for="cccd"] .alt-chip, #ocrResult .alt-chip[data-k="cccd"]').length;
    const again = () => { mergeSides(); renderOcrResult(); };
    sides.front.qrVerify = { cccd: "lech", cccdText: flip(p.cccd, [1]), name: "khop", nameText: "" }; again();
    T("AI16", "Mã QR lệch chữ in 1 chữ số (AI không đọc) -> chốt duy nhất số mã QR, không nhãn vàng, không hiện 2 số", vv("inpCCCD") === p.cccd && ocrMerged.ok.cccd && !(ocrMerged.alts || {}).cccd && chips() === 0, `ok=${ocrMerged.ok.cccd} phương án=${chips()}`);
    const ra = sideAIRes.front, oi = sideIdentity; sideAIRes.front = { cccd: flip(p.cccd, [1]) };
    again();
    T("AI17", "Claude đọc giống chữ in, khác mã QR -> vẫn lấy mã QR", vv("inpCCCD") === p.cccd && ocrMerged.ok.cccd && chips() === 0, ocrMerged.src.cccd.replace(/\d{12}/g, "#"));
    const F0 = sides.front.res, B0 = sides.back.res;
    sides.back.res = Object.assign({}, B0, { mrz: null, qr: null, fields: { name: F0.qr.name } }); sideAIRes.back = { cccd: flip(p.cccd, [1]) }; again();
    T("AI18", "Mã QR mặt trước, Claude đọc mặt sau lệch 1 chữ số -> vẫn lấy mã QR, không hỏi", sideState.state === "id_conflict" && vv("inpCCCD") === p.cccd && ocrMerged.ok.cccd && chips() === 0, sideState.state);
    sides.back.res = B0; sideAIRes.back = null; sideAIRes.front = ra;
    sides.front.qrVerify = { cccd: "lech", cccdText: flip(p.cccd, [4, 6, 7, 8, 9]), name: "lech", nameText: "" }; again();
    T("AI19", "Số in VÀ họ tên in khác hẳn mã QR -> vẫn điền mã QR nhưng nhắc xem lại thẻ, không hiện 2 số", vv("inpCCCD") === p.cccd && !ocrMerged.ok.cccd && chips() === 0, `ok=${ocrMerged.ok.cccd}`);
    sides.front.qrVerify = null; again();
  }
  // ---- bổ sung: kiểm tra từng ô, đọc lại không gợi ý, tự phân xử ----
  let n2 = N({ cardType: "CĂN CƯỚC", fullName: "H'BÉL ÊBAN", idNumber: "064195012345", birthDate: "15/08/1995", sex: "Nữ", birthRegistration: "Xã Đông, Kbang, Gia Lai", residence: "Thôn 3, Xã Sơn Lang, Gia Lai", issueDate: "20240801", expiryDate: "Không thời hạn" });
  const n3 = N(Object.assign({}, base, { loai_the: "CĂN CƯỚC" }));
  T("AI07", "Khóa JSON mới và khóa bản gốc đều nhận; thẻ Căn cước lấy Nơi ĐKKS; khóa cũ que_quan_hoac_noi_dkks vẫn ra quê quán", n2 && n2.cccd === "064195012345" && n2.nameVN === "H'BÉL ÊBAN" && n2.origin === "Xã Đông, Kbang, Gia Lai" && n2.cardType === "CĂN CƯỚC" && n3 && n3.origin, JSON.stringify([n2 && n2.origin, n3 && n3.origin]));
  n2 = N({ loai_the: "CĂN", ho_ten: "TRẦN VĂN BA", so_cccd: "O64195012345", ngay_sinh: "31/02/1995", gioi_tinh: "Không rõ", ngay_cap: "20/07/2021" });
  T("AI08", "Ô sai định dạng bị bỏ RIÊNG (O trong số, 31/02, giới tính lạ, tiêu đề cắt), ô hợp lệ vẫn giữ", n2 && n2.cccd === "" && n2.dob === "" && n2.gender === "" && n2.cardType === "" && n2.nameVN === "TRẦN VĂN BA" && n2.issueDate === "20210720", JSON.stringify(n2 && [n2.cccd, n2.dob, n2.gender, n2.cardType, n2.issueDate]));
  let seen = ""; const of2 = window.fetch;
  window.fetch = async (u, o) => { if (String(u).includes("anthropic.com")) { const bd = JSON.parse(o.body); seen = bd.messages[0].content.filter(c => c.type === "text").map(c => c.text).join(""); return new Response(JSON.stringify({ content: [{ type: "text", text: '{"ho_ten":"TRẦN VĂN BA"}' }] }), { status: 200 }); } return of2(u, o); };
  const rr = await AIReader.recheck([document.createElement("canvas")], [{ k: "nameVN", a: "TRẦN VĂN BẢ", o: "TRAN VAN BA" }]);
  window.fetch = of2;
  T("AI09", "Claude đọc lại ô lệch: chỉ hỏi đúng ô đó, KHÔNG gửi kèm các cách đọc trước", seen && !/BẢ|TRAN VAN BA/.test(seen) && /"ho_ten":""/.test(seen) && !/noi_thuong_tru/.test(seen) && rr && rr.nameVN === "TRẦN VĂN BA", JSON.stringify(rr));
  const S = { cccd: "052088017904", strong: true, src: "3 dòng mã (số kiểm tra ✓)" }, W = { cccd: "082088017904", strong: false, src: "chữ in" };
  const r1 = resolveIdConflict(W, S, { ids: ["052088017904"], dob: "19880122", sex: "Nam" }), r2 = resolveIdConflict(W, S, { ids: ["082088017904"], dob: "19880122" }), r3 = resolveIdConflict(W, S, { ids: [] }), r4 = resolveIdConflict(W, S, { ids: ["052088017904"], dob: "19890122" });
  T("AI10", "Chữ in 082… vs MRZ ✓ 052…, Claude đọc 052 -> tự chốt 052 không hỏi; Claude ủng hộ chữ in / không có bằng chứng / lệch năm sinh -> không tự chốt", r1.pick === S && !r2.pick && !r3.pick && !r4.pick, JSON.stringify([r1.why, !!r2.pick, !!r3.pick, !!r4.pick]));
  const OF = (o) => Object.assign({ src: {}, ok: {} }, o);
  let c2 = AIReader.combine([Object.assign(N(base), { cccd: "064195012345" })], OF({ cccd: "064185012345", dob: "19950815", gender: "Nữ", src: { cccd: "chữ in", dob: "chữ in", gender: "chữ in" }, ok: { dob: true, gender: true } }));
  T("AI11", "Số CCCD Claude ≠ chữ in -> chọn duy nhất số Claude, ✓, không để phương án", c2 && c2.cccd === "064195012345" && c2.ok.cccd && !(c2.alts && c2.alts.cccd), c2 && c2.src.cccd);
  c2 = AIReader.combine([Object.assign(N(base), { expiryDate: "20350815" })], OF({ dob: "19950815", expiryDate: "20350615", src: { dob: "chữ in", expiryDate: "chữ in" }, ok: { dob: true } }));
  T("AI12", "Hạn thẻ lệch -> chọn kết quả Claude, ✓", c2 && c2.expiryDate === "20350815" && c2.ok.expiryDate, c2 && c2.src.expiryDate);
  c2 = AIReader.combine([Object.assign(N(base), { issueDate: "20210720" })], OF({ dob: "19950815", issueDate: "20210729", src: { dob: "chữ in", issueDate: "chữ in" }, ok: { dob: true } }));
  T("AI13", "Ngày cấp: Claude 26/05 vs chữ in 28/05 -> tự điền DUY NHẤT kết quả Claude, ✓, không nhãn vàng, không 2 phương án", c2 && c2.issueDate === "20210720" && c2.ok.issueDate && !(c2.alts && c2.alts.issueDate), JSON.stringify(c2 && [c2.issueDate, c2.src.issueDate]));
  const c5 = AIReader.combine([Object.assign(N(base), { dob: "19950815" })], OF({ dob: "19950816", src: { dob: "MRZ (số kiểm tra ✓)" }, ok: { dob: true } }));
  const c6 = AIReader.combine([Object.assign(N(base), { recheck: { nameVN: "NGUYỄN THỊ MỸ DUYÊN" } , nameVN: "TRẦN THỊ LAN ANH" })], OF({ nameVN: "NGUYEN THI HA", src: { nameVN: "chữ in" } }));
  T("AI15", "MRZ trên máy lệch Claude -> chọn Claude; Claude đọc lại ra khác cả 2 -> lấy lần đọc lại của Claude, ✓, không phương án", c5 && c5.dob === "19950815" && c5.ok.dob && c6 && c6.nameVN === "NGUYỄN THỊ MỸ DUYÊN" && c6.ok.nameVN && !(c6.alts && c6.alts.nameVN), JSON.stringify([c5 && c5.src.dob, c6 && c6.src.nameVN]));
  c2 = AIReader.combine([N(base)], OF({ address: "Thon 3, Xa Son Lang, Huyen Kbang, Gia Lai", src: { address: "chữ in" } }));
  T("AI14", "Địa chỉ: máy chỉ lệch chữ có dấu, cùng các con số -> điền theo Claude, ✓", c2 && c2.address === N(base).address && c2.ok.address, c2 && c2.src.address);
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
