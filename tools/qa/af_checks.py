#!/usr/bin/env python3
"""Kiểm thử tự điền "Thông tin thẻ" qua đúng luồng chụp / chọn ảnh (ảnh thẻ GIẢ có đáp án, không dùng nút thẻ mẫu).
Chạy: python3 tools/qa/af_checks.py index.html   (cần /home/claude/work/tpl.b64 để thử xuất Excel mẫu CIF)"""
import asyncio, http.server, functools, threading, json, sys, os
from playwright.async_api import async_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FILE = sys.argv[1] if len(sys.argv) > 1 else "index.html"
DIR = os.path.dirname(os.path.abspath(FILE))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIR)); threading.Thread(target=srv.serve_forever, daemon=True).start()
JS = r"""
(async () => {
  const out = [], T = (id, name, pass, info) => out.push({ id, name, pass: !!pass, info: info === undefined ? "" : String(info).slice(0, 240) });
  const { person, front, back, shoot } = __accb, sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const v = (id) => document.getElementById(id).value, idle = async () => { for (let i = 0; i < 600 && readingNow() > 0; i++) await sleep(50); await sleep(80); };
  const activeTab = () => (document.querySelector(".tab.active") || {}).id;
  // AF01 chỉ 1 mặt (không QR): tự chuyển tab, điền thẳng vào ô
  let p = person(5101); resetSides(); showTab("scan");
  await ingestSideCanvas("front", shoot(front(p, false), 5101, "tot"), "f.jpg"); await idle();
  T("AF01", "Chỉ chụp mặt trước (không QR) -> tự sang tab Thông tin, điền số CCCD, họ tên, ngày sinh", activeTab() === "tabForm" && v("inpCCCD") === p.cccd && v("inpDOB") === p.dob, `${activeTab()} cccd=${v("inpCCCD") === p.cccd} tên=${v("inpNameVN")}`);
  // AF02 chụp mặt sau trước
  p = person(5102); resetSides(); showTab("scan");
  await ingestSideCanvas("back", shoot(back(p), 5602, "tot"), "b.jpg"); await idle();
  const afterBack = { cccd: v("inpCCCD"), iss: v("inpIssueDate"), tab: activeTab() };
  await ingestSideCanvas("front", shoot(front(p, false), 5102, "tot"), "f.jpg"); await idle();
  T("AF02", "Chụp MẶT SAU trước rồi mặt trước -> điền từ mặt sau ngay, ghép đúng khi có mặt trước", afterBack.cccd === p.cccd && afterBack.iss === p.issueDate && v("inpNameVN") && sideState.state === "same", JSON.stringify(afterBack) + " state=" + sideState.state);
  // AF03 sửa ô khi đang đọc: xoá địa chỉ + gõ quê quán -> kết quả về sau không ghi đè, kể cả ô đã xoá trống
  p = person(5103); resetSides(); showTab("scan");
  const pr = ingestSideCanvas("front", shoot(front(p, true), 5103, "tot"), "f.jpg");
  for (let i = 0; i < 300 && !v("inpCCCD"); i++) await sleep(10);
  const ad = document.getElementById("inpAddress"); ad.value = ""; ad.dispatchEvent(new Event("input", { bubbles: true }));
  const og = document.getElementById("inpOrigin"); og.focus(); og.value = "Xã Thử, Tỉnh Giả"; og.dispatchEvent(new Event("input", { bubbles: true }));
  await pr; await ingestSideCanvas("back", shoot(back(p), 5603, "tot"), "b.jpg"); await idle();
  T("AF03", "Sửa ô khi đang đọc (xoá Địa chỉ, gõ Quê quán, con trỏ ở ô Quê quán) -> giữ nguyên, không đè", v("inpAddress") === "" && v("inpOrigin") === "Xã Thử, Tỉnh Giả" && document.activeElement === og, `địa chỉ='${v("inpAddress")}' quê='${v("inpOrigin")}' focus=${document.activeElement && document.activeElement.id}`);
  og.blur();
  // AF04 chụp lại mặt sau bằng ảnh của người khác -> dừng, giữ dữ liệu cũ; chụp lại đúng -> bổ sung
  p = person(5104); const q = person(5199); resetSides(); showTab("scan");
  await ingestSideCanvas("front", shoot(front(p, false), 5104, "tot"), "f.jpg"); await ingestSideCanvas("back", shoot(back(p), 5604, "tot"), "b.jpg"); await idle();
  const before = v("inpCCCD");
  await ingestSideCanvas("back", shoot(back(q), 5699, "tot"), "b2.jpg"); await idle();
  const mm = sideState.state, kept = v("inpCCCD"), note = ((document.getElementById("afNote") || {}).textContent || "");
  let saveBlocked = false; { const n0 = recordsList.length; await saveCurrentRecord(); saveBlocked = recordsList.length === n0; }
  await ingestSideCanvas("back", shoot(back(p), 5604, "tot"), "b3.jpg"); await idle();
  T("AF04", "Chụp lại mặt sau bằng thẻ người khác -> dừng ghép, giữ dữ liệu thẻ đúng, chặn lưu; chụp lại đúng -> ghép lại", mm === "mismatch" && kept === before && /không cùng/.test(note) && saveBlocked && sideState.state === "same" && v("inpCCCD") === p.cccd, `state=${mm} giữ=${kept === before} chặn lưu=${saveBlocked} sau khi chụp lại=${sideState.state}`);
  // AF05 đổi thẻ trước khi AI trả kết quả (AI giả, trả chậm 1,5 giây dữ liệu thẻ cũ)
  try { localStorage.setItem("cccdAiOn", "1"); localStorage.setItem("cccdAiConsent", "1"); sessionStorage.setItem("cccdAiKeyS", "khoa-gia"); } catch (e) {}
  const pa = person(5105), pb = person(5106);
  let aiN = 0;
  AIReader.read = async () => { if (++aiN > 1) throw { code: "upstream_error", message: "thử: chỉ lượt đầu (thẻ cũ) có kết quả" }; await sleep(1500); return { so_cccd: pa.cccd, ho_ten: pa.nameVN.toUpperCase(), gioi_tinh: null, ngay_sinh: null, ngay_cap: null, ngay_het_han: null, loai_the: null, que_quan_hoac_noi_dkks: null, noi_thuong_tru_hoac_cu_tru: "ĐỊA CHỈ CỦA THẺ CŨ", mrz: null, so_cmnd_cu: null }; };
  resetSides(); showTab("scan");
  await ingestSideCanvas("front", shoot(front(pa, false), 5105, "mo"), "a.jpg");
  resetSides();
  await ingestSideCanvas("front", shoot(front(pb, false), 5106, "tot"), "b.jpg"); await ingestSideCanvas("back", shoot(back(pb), 5606, "tot"), "b2.jpg");
  await sleep(1800); await idle();
  T("AF05", "Đổi thẻ trước khi AI trả kết quả -> kết quả muộn của thẻ cũ không vào thẻ mới", v("inpCCCD") === pb.cccd && v("inpAddress") !== "ĐỊA CHỈ CỦA THẺ CŨ" && v("inpNameVN") !== pa.nameVN, `cccd mới=${v("inpCCCD") === pb.cccd} địa chỉ='${v("inpAddress").slice(0, 30)}'`);
  AIReader.settings.enabled = false;
  // AF06 tự điền KHÔNG tự lưu; lưu theo lô; Excel đúng các ô đã xác nhận
  await clearAllRecordsSilently();
  lotSet("Trường Thử Nghiệm");
  const saved = [];
  for (const s of [5201, 5202, 5203]) {
    const pp = person(s); resetSides(); showTab("scan");
    await ingestSideCanvas("front", shoot(front(pp, true), s, "tot"), "f.jpg"); await ingestSideCanvas("back", shoot(back(pp), s + 500, "tot"), "b.jpg"); await idle();
    const n0 = recordsList.length;
    if (recordsList.length !== n0) break;
    for (const k of Object.keys(ocrMerged.alts || {})) { const a = ocrMerged.alts[k][0]; if (a) { userPick[k] = a.v; document.getElementById(AF_MAP[k]).value = a.v; AF.user.add(k); } }   // người dùng chọn phương án
    document.getElementById("inpPhone") && (document.getElementById("inpPhone").value = "09" + String(s).padStart(8, "0"));
    saved.push({ p: pp, form: { cccd: v("inpCCCD"), name: v("inpNameVN"), dob: v("inpDOB"), iss: v("inpIssueDate"), exp: v("inpExpiryDate") }, autoSaved: recordsList.length !== n0 });
    await saveCurrentRecord(); await sleep(100);
  }
  const recs = recordsList.filter(r => r.batch === "Trường Thử Nghiệm");
  const match = saved.every(x => recs.some(r => r.cccd === x.form.cccd && r.nameVN === x.form.name && r.dob === x.form.dob && r.issueDate === x.form.iss));
  T("AF06", "Tự điền không tự lưu; bấm Lưu -> hồ sơ vào đúng lô, giống hệt các ô đã xác nhận, giữ số 0 đầu", saved.every(x => !x.autoSaved) && recs.length === 3 && match && recs.every(r => /^0\d{11}$/.test(r.cccd)), `lưu ${recs.length}/3, khớp ô=${match}`);
  // AF07 trùng số căn cước -> hỏi trước khi thêm
  const pp = saved[0].p; resetSides(); showTab("scan");
  await ingestSideCanvas("front", shoot(front(pp, true), 5201, "tot"), "f.jpg"); await idle();
  const blockedFirst = afOpenConflicts().length;   // QR không có ngày hết hạn -> phải chọn gợi ý trước
  for (const k of Object.keys(ocrMerged.alts || {})) { const a = ocrMerged.alts[k][0]; if (a) { userPick[k] = a.v; document.getElementById(AF_MAP[k]).value = a.v; AF.user.add(k); } }
  const toasts = []; const _t = window.toast; window.toast = (m, k) => { toasts.push(m); return _t(m, k); };
  const n1 = recordsList.length; const sv = saveCurrentRecord(); let dupAsked = false, steps = [];
  for (let i = 0; i < 40; i++) {
    await sleep(100);
    const cm = document.getElementById("confirmModal"); if (cm && cm.classList.contains("show")) { steps.push("xác nhận kiểm tra"); document.getElementById("confirmOk").click(); continue; }
    const dupBox = document.querySelector(".dup-box"); if (dupBox) { dupAsked = true; [...dupBox.querySelectorAll(".net-btns .btn")].find(x => x.textContent === "Huỷ").click(); break; }
  }
  await Promise.race([sv, sleep(1500)]);
  T("AF07", "Thẻ đã có trong danh sách -> hỏi trùng, không tự thêm", dupAsked && recordsList.length === n1, `toast=${toasts.join(" | ")} ô cần chọn trước khi lưu=${blockedFirst}; hỏi trùng=${dupAsked} (${steps.join(", ")}) số hồ sơ ${n1}->${recordsList.length}`);
  // AF09 bật "Tự lưu khi đọc được QR": hồ sơ đủ điều kiện chỉ lưu 1 lần (quét lại -> hỏi trùng, không tự thêm)
  const pq = person(5301), dmy = (y) => y.slice(6) + y.slice(4, 6) + y.slice(0, 4);
  const qrt = `${pq.cccd}||${pq.nameVN}|${dmy(pq.dob)}|${pq.gender}|${pq.address}|${dmy(pq.issueDate)}`;
  document.getElementById("optAutoSave").checked = true;
  const nA = recordsList.length; const r1 = await handleQRResult(qrt, "");
  const p2 = handleQRResult(qrt, ""); let asked2 = false;
  for (let i = 0; i < 30; i++) { await sleep(100); const d = document.querySelector(".dup-box"); if (d) { asked2 = true; [...d.querySelectorAll(".net-btns .btn")].find(x => x.textContent === "Huỷ").click(); break; } }
  await Promise.race([p2, sleep(1500)]);
  T("AF09", "Tự lưu QR bật: lưu đúng 1 lần; quét lại cùng thẻ -> hỏi trùng, không tạo dòng thứ 2", r1 === "saved" && recordsList.length === nA + 1 && asked2, `lần 1=${r1}, hỏi trùng lần 2=${asked2}, thêm ${recordsList.length - nA} dòng`);
  // AF10 ảnh mặt sau KHÔNG có căn cứ nối với mặt trước (3 dòng mã bị che): giữ riêng, không lấy ô nào của ảnh đó
  const pf = person(5401), pbk = person(5499); resetSides(); clearForm(true); showTab("scan");
  await ingestSideCanvas("front", shoot(front(pf, false), 5401, "tot"), "f.jpg"); await idle();
  const bk = shoot(back(pbk), 5999, "tot"), bx = bk.getContext("2d"); bx.fillStyle = "#fff"; bx.fillRect(0, bk.height * 0.55, bk.width, bk.height * 0.45);
  await ingestSideCanvas("back", bk, "b.jpg"); await idle();
  T("AF10", "Mặt sau không đọc được 3 dòng mã (không có căn cứ đối chiếu) -> vẫn tự điền ngày cấp như bản gốc, đánh dấu Cần kiểm tra, không hộp thoại", sideState.unlinked === "back" && v("inpIssueDate") === pbk.issueDate && ocrMerged && ocrMerged.ok.issueDate === false && v("inpCCCD") === pf.cccd && !document.querySelector(".net-modal"), `trạng thái=${sideState.state} ngày cấp='${v("inpIssueDate")}' nguồn=${ocrMerged && ocrMerged.src.issueDate}`);
  // AF11 lượt đọc nhanh không ra 3 dòng mã ở mặt sau (như ảnh thật) -> máy tự đọc lại kỹ ở nền, tự ghép, tự điền ngày cấp
  const pz = person(5501), an0 = CardReader.analyze; let first = true;
  CardReader.analyze = async (c, prog, o) => { if (first && o && o.side === "back") { first = false; return { fields: {}, numbers: [], dates: [], rows: [], lines: [], mrz: null }; } return an0(c, prog, o); };
  resetSides(); clearForm(true); showTab("scan");
  await ingestSideCanvas("front", shoot(front(pz, false), 5501, "tot"), "f.jpg"); await ingestSideCanvas("back", shoot(back(pz), 6001, "tot"), "b.jpg"); await idle(); await idle();
  CardReader.analyze = an0;
  T("AF11", "Lượt đầu không đọc được 3 dòng mã mặt sau -> tự đọc lại kỹ ở nền, tự ghép, ngày cấp tự điền (0 lần bấm)", sideState.state === "same" && v("inpIssueDate") === pz.issueDate, `trạng thái=${sideState.state} ngày cấp='${v("inpIssueDate")}' cần ${pz.issueDate}`);
  return { out, recs: recs.map(r => ({ cccd: r.cccd, nameVN: r.nameVN, batch: r.batch })) };
})()
"""
HELP = """window.clearAllRecordsSilently = async () => { for (const r of recordsList.slice()) await deleteRecordFromDB(r.id); recordsList.length = 0; renderList(); };"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        ctx = await b.new_context(accept_downloads=True); pg = await ctx.new_page()
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{os.path.basename(FILE)}"); await pg.wait_for_timeout(2500)
        for f in ["tools/bench/a4-bench.js", "tools/bench/accuracy-bench.js"]: await pg.add_script_tag(content=open(os.path.join(ROOT, f), encoding="utf-8").read())
        await pg.add_script_tag(content=HELP)
        R = await pg.evaluate(JS)
        res = R["out"]
        # Excel mẫu CIF từ đúng các hồ sơ vừa lưu
        tp = "/home/claude/work/tpl.b64"
        if os.path.exists(tp):
            await pg.evaluate("async (b) => { const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)); await TplStore.put(u.buffer, 'mau.xlsx'); }", open(tp).read().strip())
            async with pg.expect_download(timeout=30000) as d:
                await pg.evaluate("() => { shareOrDownloadExcel(false); }")
                for _ in range(20):
                    btn = await pg.query_selector("#confirmOk")
                    if btn and await btn.is_visible(): await btn.click(); break
                    await asyncio.sleep(0.3)
            import openpyxl, shutil; shutil.copy(await (await d.value).path(), "/tmp/af_x.xlsx"); wb = openpyxl.load_workbook("/tmp/af_x.xlsx")
            vals = [(str(c.value), c.data_type) for ws in wb.worksheets for row in ws.iter_rows() for c in row if c.value is not None]
            got = [r for r in R["recs"] if any(v == r["cccd"] and dt == "s" for v, dt in vals) and any(v.upper() == r["nameVN"].upper() for v, _ in vals)]
            res.append({"id": "AF08", "name": "Xuất Excel mẫu V8 của lô: đúng số CCCD (ô chữ, giữ số 0) và họ tên đã lưu", "pass": len(got) == len(R["recs"]) == 3, "info": f"{len(got)}/{len(R['recs'])}"})
        await b.close()
    for r in res: print(r["id"], "PASS" if r["pass"] else "FAIL", r["name"], "—", r["info"])
    print("lỗi trang:", errs[:3])
    print("==", sum(r["pass"] for r in res), "/", len(res), "đạt")
    json.dump(res, open(os.path.join(ROOT, "tools/qa/ket-qua-tu-dien.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
asyncio.run(main())
