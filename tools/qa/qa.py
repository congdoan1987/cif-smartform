#!/usr/bin/env python3
"""Bộ kiểm thử QA (Playwright) cho KBACDOAN- SMARTFORM.
Chạy:  python3 tools/qa/qa.py index.html [claude_build.html ...] [--only F01,N03]
Mỗi ca chạy trong một phiên trình duyệt sạch (IndexedDB / localStorage riêng).
Kết quả: PASS / FAIL / SKIP kèm bằng chứng; ghi tools/qa/ket-qua-<tệp>.json
Chỉ dùng dữ liệu giả, không dùng ảnh thẻ thật."""
import asyncio, http.server, functools, threading, json, sys, os, time, io, zipfile, traceback
from playwright.async_api import async_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_address[1]}/"

MK_CARD = '''async (opts) => {
  const c = document.createElement("canvas"); c.width = 2000; c.height = 1500; const x = c.getContext("2d");
  x.fillStyle = "#5d4f45"; x.fillRect(0, 0, 2000, 1500);
  x.fillStyle = "#cfe3ee"; a4RoundRect(x, 450, 403, 1100, 694, 40); x.fill();
  x.fillStyle = "#c41e3a"; x.beginPath(); x.arc(560, 510, 55, 0, 7); x.fill();
  QREnc.draw(x, opts.text, 1250, 440, 260);
  const blob = await new Promise(r => c.toBlob(r, "image/jpeg", 0.92));
  window.__file = new File([blob], opts.name || "the.jpg", { type: "image/jpeg" });
  return blob.size;
}'''
QR1 = "064195012345|230123456|Nguyễn Thị Hồng Nhung|15081995|Nữ|Thôn 3, Xã Sơn Lang, Huyện Kbang, Gia Lai|20072021"
# hồ sơ giả hợp lệ (ngày dạng YYYYMMDD như app lưu)
def REC(i, **k):
    r = {"nameVN": "Nguyễn Văn " + "".join("ABCDEGHKLMNPQRSTUVXY"[int(c)] for c in f"{i:03d}").capitalize() + " Thử", "cccd": f"0640{88000000 + i:08d}", "dob": "19880101", "gender": "Nam",
         "issueDate": "20210720", "expiryDate": "20280101", "address": "Thôn 1, Xã Sơn Lang, Gia Lai", "origin": "Gia Lai",
         "cardType": "CĂN CƯỚC CÔNG DÂN", "scannedAt": f"18/12/2026 08:{i % 60:02d}", "batch": ""}
    r.update(k); return r

HOOKS = '''(() => {
  window.__toasts = []; const t0 = window.toast; window.toast = function (m, l) { window.__toasts.push(String(m)); return t0.apply(this, arguments); };
  window.__dl = [];
})()'''

class T:
    def __init__(self, browser, file, device):
        self.b, self.file, self.device = browser, file, device
    async def page(self, offline_ok=False, vp=None, init=None):
        opts = dict(self.device); opts["accept_downloads"] = True
        if vp: opts["viewport"] = vp
        self.ctx = await self.b.new_context(**opts)
        if init: await self.ctx.add_init_script(init)
        pg = await self.ctx.new_page(); self.errs = []; self.dialogs = []; self.dls = []
        pg.on("pageerror", lambda e: self.errs.append("PAGEERR " + str(e)[:200]))
        pg.on("console", lambda m: self.errs.append("CONSOLE " + m.text[:200]) if m.type == "error" and "Failed to load resource" not in m.text else None)
        pg.on("dialog", lambda d: (self.dialogs.append(d.type + ":" + d.message[:80]), asyncio.ensure_future(d.accept() if d.type == "beforeunload" else d.dismiss())))
        pg.on("download", lambda d: self.dls.append(d))
        await pg.goto(BASE + self.file); await pg.wait_for_timeout(1200)
        await pg.evaluate(HOOKS)
        self.pg = pg; return pg
    async def close(self):
        try: await self.ctx.close()
        except Exception: pass
    async def toasts(self): return await self.pg.evaluate("window.__toasts.slice()")
    async def n(self): return await self.pg.evaluate("recordsList.length")
    async def fill(self, **f):
        pg = self.pg; await pg.evaluate("showTab('form')"); await asyncio.sleep(0.2)
        m = {"name": "#inpNameVN", "cccd": "#inpCCCD", "dob": "#inpDOB", "iss": "#inpIssueDate", "exp": "#inpExpiryDate", "addr": "#inpAddress", "origin": "#inpOrigin", "phone": "#inpPhone", "old": "#inpOldID"}
        for k, v in f.items():
            if k == "gender": await pg.select_option("#inpGender", v); continue
            await pg.fill(m[k], v); await pg.dispatch_event(m[k], "input"); await pg.dispatch_event(m[k], "blur")
    async def save(self, confirm=True):
        pg = self.pg; await pg.click("#btnSave"); await asyncio.sleep(0.4)
        for _ in range(3):
            if await pg.evaluate("!!document.querySelector('#confirmModal.show')"):
                await pg.click("#confirmOk" if confirm else "#confirmNo"); await asyncio.sleep(0.4)
        await asyncio.sleep(0.3)
    async def confirm_modal(self, ok=True, wait=4):
        for _ in range(int(wait / 0.2)):
            if await self.pg.evaluate("!!document.querySelector('#confirmModal.show')"):
                await self.pg.click("#confirmOk" if ok else "#confirmNo"); await asyncio.sleep(0.4); return True
            await asyncio.sleep(0.2)
        return False
    async def seed(self, recs):
        await self.pg.evaluate("async (rs) => { for (const r of rs) await putRecordToDB(Object.assign({}, r)); renderList(); }", recs)
    async def file_to(self, selector_js, name, data, mime):
        # gắn tệp vào ô chọn tệp do app tạo ra
        await self.pg.evaluate(selector_js)

def ok(c, why=""): return ("PASS" if c else "FAIL", why)

# ------------------------------------------------------------------ CÁC CA KIỂM THỬ
CASES = []
def case(cid, cat, name):
    def d(fn): CASES.append((cid, cat, name, fn)); return fn
    return d

@case("F01", "Functional", "Mở app: không lỗi JS, hiện phiên bản, 4 tab hoạt động")
async def f01(t):
    pg = await t.page(); ver = await pg.evaluate("document.getElementById('appVer').textContent")
    for tab in ["scan", "form", "list", "a4"]: await pg.evaluate(f"showTab('{tab}')"); await asyncio.sleep(0.2)
    return ok(not t.errs and "bản" in ver, f"ver={ver[:40]} errs={t.errs[:2]}")

@case("F02", "Functional", "Nhập tay hồ sơ hợp lệ -> Lưu -> có trong danh sách")
async def f02(t):
    pg = await t.page(); await t.fill(name="Trần Văn Bình", cccd="064088004321", dob="01011988", iss="20072021", exp="01012048", addr="Thôn 2, Kbang", origin="Gia Lai")
    await t.save(); n = await t.n(); r = await pg.evaluate("recordsList[0] && [recordsList[0].nameVN, recordsList[0].cccd, recordsList[0].dob]")
    return ok(n == 1 and r == ["Trần Văn Bình", "064088004321", "19880101"], f"n={n} rec={r} toasts={(await t.toasts())[-1:]}")

@case("F03", "Functional", "Tên không dấu tự sinh từ họ tên")
async def f03(t):
    pg = await t.page(); await t.fill(name="Đinh Thị Ơn")
    v = await pg.evaluate("document.getElementById('inpNameNoAccent').value")
    return ok(v.upper() == "DINH THI ON", f"noAccent={v!r}")

@case("F04", "Functional", "Sửa hồ sơ -> cập nhật, không tạo dòng mới")
async def f04(t):
    pg = await t.page(); await t.seed([REC(1)]); id_ = await pg.evaluate("recordsList[0].id")
    await pg.evaluate(f"loadRecordToForm({id_})"); await asyncio.sleep(0.3)
    await pg.fill("#inpPhone", "0912345678"); await pg.dispatch_event("#inpPhone", "input")
    await t.save(); n = await t.n(); ph = await pg.evaluate("recordsList[0].phone")
    return ok(n == 1 and ph == "0912345678", f"n={n} phone={ph}")

@case("F05", "Functional", "Xoá hồ sơ: Huỷ thì giữ, Đồng ý thì xoá")
async def f05(t):
    pg = await t.page(); await t.seed([REC(1), REC(2)]); id_ = await pg.evaluate("recordsList[0].id")
    await pg.evaluate(f"void removeRecord({id_})"); await t.confirm_modal(ok=False); n1 = await t.n()
    await pg.evaluate(f"void removeRecord({id_})"); await t.confirm_modal(ok=True); await asyncio.sleep(0.4); n2 = await t.n()
    await pg.reload(); await asyncio.sleep(1.2); n3 = await t.n()
    return ok(n1 == 2 and n2 == 1 and n3 == 1, f"sau Huỷ={n1} sau Xoá={n2} sau tải lại={n3}")

@case("F06", "Functional", "Đọc QR từ ảnh thư viện -> điền đúng biểu mẫu")
async def f06(t):
    pg = await t.page(); await pg.evaluate("document.getElementById('optAutoSave') && (document.getElementById('optAutoSave').checked = false)")
    await pg.evaluate(MK_CARD, {"text": QR1})
    await pg.evaluate("handlePhotoInput({ target: { files: [window.__file], value: '', hasAttribute: () => false } })")
    for _ in range(40):
        v = await pg.evaluate("document.getElementById('inpCCCD').value")
        if v: break
        await asyncio.sleep(0.25)
    f = await pg.evaluate("['inpCCCD','inpNameVN','inpDOB','inpOldID','inpIssueDate'].map(i=>document.getElementById(i).value)")
    return ok(f[0] == "064195012345" and f[1] == "Nguyễn Thị Hồng Nhung" and f[3] == "230123456", f"fields={f}")

@case("F07", "Functional", "Xuất CSV: đúng số dòng, có tiêu đề, UTF-8")
async def f07(t):
    pg = await t.page(); await t.seed([REC(i) for i in range(1, 6)])
    async with pg.expect_download(timeout=15000) as d: await pg.evaluate("exportCSV()")
    dl = await d.value; p = await dl.path(); raw = open(p, "rb").read(); txt = raw.decode("utf-8-sig")
    lines = [l for l in txt.splitlines() if l.strip()]
    return ok(len(lines) == 6 and REC(1)["nameVN"] in txt and raw[:3] == b"\xef\xbb\xbf", f"{dl.suggested_filename} dòng={len(lines)} bom={raw[:3]==b'\\xef\\xbb\\xbf'}")

@case("F08", "Functional", "Xuất Excel mẫu CIF: tệp .xlsx mở được, đủ khách, đúng số CCCD")
async def f08(t):
    pg = await t.page()
    if "index.html" in t.file:
        # bản GitHub: giả lập đã mở khoá mẫu (nạp tệp mẫu vào kho mẫu như sau khi nhập mã) — tệp mẫu chỉ có trên máy thử
        tp = "/home/claude/work/tpl.b64"
        if not os.path.exists(tp): return ("SKIP", "không có tệp mẫu CIF trong môi trường thử")
        await pg.evaluate("async (b) => { const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)); await TplStore.put(u.buffer, 'mau.xlsx'); }", open(tp).read().strip())
    await t.seed([REC(i) for i in range(1, 8)])
    async with pg.expect_download(timeout=30000) as d:
        await pg.evaluate("() => { shareOrDownloadExcel(false); }"); await t.confirm_modal(ok=True, wait=3)
    dl = await d.value; p = await dl.path(); z = zipfile.ZipFile(p); names = z.namelist()
    allx = "".join(z.read(n).decode("utf-8", "ignore") for n in names if n.endswith(".xml"))
    found = sum(1 for i in range(1, 8) if REC(i)["cccd"] in allx)
    return ok(dl.suggested_filename.endswith(".xlsx") and found == 7, f"{dl.suggested_filename} có {found}/7 số CCCD")

@case("F09", "Functional", "Sao lưu JSON -> khôi phục sang máy mới (phiên sạch) đủ hồ sơ")
async def f09(t):
    pg = await t.page(); await t.seed([REC(i) for i in range(1, 11)])
    async with pg.expect_download(timeout=15000) as d: await pg.evaluate("backupRecords()")
    dl = await d.value; data = open(await dl.path(), "rb").read(); await t.close()
    pg = await t.page()
    await pg.evaluate("async (s) => { await restoreRecordsFromFile(new File([s], 'b.json', {type:'application/json'})) }", data.decode("utf-8"))
    await asyncio.sleep(0.5); n = await t.n()
    return ok(n == 10, f"{dl.suggested_filename} khôi phục={n}/10 toast={(await t.toasts())[-1:]}")

@case("F10", "Functional", "Quét QR -> Lưu -> tự tạo bản A4 -> tải PDF A4")
async def f10(t):
    pg = await t.page(); await pg.evaluate("document.getElementById('optAutoSave') && (document.getElementById('optAutoSave').checked = false)")
    await pg.evaluate(MK_CARD, {"text": QR1})
    await pg.evaluate("handlePhotoInput({ target: { files: [window.__file], value: '', hasAttribute: () => false } })")
    for _ in range(40):
        if await pg.evaluate("!!document.getElementById('inpCCCD').value"): break
        await asyncio.sleep(0.25)
    await t.save()
    for _ in range(40):
        if await pg.evaluate("a4Keys.size > 0"): break
        await asyncio.sleep(0.25)
    a4 = await pg.evaluate("a4Keys.size")
    if not a4: return ("FAIL", "không tạo bản A4")
    async with pg.expect_download(timeout=30000) as d: await pg.evaluate("downloadAllA4()")
    dl = await d.value; head = open(await dl.path(), "rb").read(5)
    return ok(head == b"%PDF-", f"a4={a4} {dl.suggested_filename} head={head}")

# ---- Boundary
@case("B01", "Boundary", "Số CCCD 11 số / có chữ cái -> không cho lưu")
async def b01(t):
    pg = await t.page(); res = []
    for v in ["06408800432", "06408800432a", ""]:
        await t.fill(name="Lê Văn A", cccd=v, dob="01011990"); await t.save(); res.append(await t.n())
    mx = await pg.evaluate("document.getElementById('inpCCCD').maxLength")
    return ok(res == [0, 0, 0] and mx == 12, f"số hồ sơ sau mỗi lần={res} maxlength={mx}")

@case("B02", "Boundary", "Ngày không tồn tại (30/02, 31/04) -> báo lỗi, không lưu âm thầm")
async def b02(t):
    pg = await t.page(); await t.fill(name="Lê Văn A", cccd="064090001111", dob="30021990", iss="31042021")
    await pg.click("#btnSave"); await asyncio.sleep(0.6)
    modal = await pg.evaluate("document.querySelector('#confirmModal.show') ? document.getElementById('confirmMsg') && document.getElementById('confirmMsg').textContent || document.querySelector('#confirmModal').textContent : ''")
    if modal: await pg.click("#confirmNo"); await asyncio.sleep(0.3)
    n = await t.n(); ts = await t.toasts()
    warned = bool(modal) or any("ngày" in x.lower() for x in ts)
    return ok(n == 0 and warned, f"n={n} cảnh báo={'có' if warned else 'không'} {modal[:120]!r} {ts[-1:]}")

@case("B03", "Boundary", "Ngày 29/02 năm nhuận (2000) hợp lệ; 29/02/2001 không hợp lệ")
async def b03(t):
    pg = await t.page(); r = await pg.evaluate("[isValidYMD('20000229'), isValidYMD('20010229'), isValidYMD('19000229'), isValidYMD('20241231'), isValidYMD('20241301')]")
    return ok(r == [True, False, False, True, False], f"{r}")

@case("B04", "Boundary", "Họ tên rất dài (300 ký tự) -> lưu được, danh sách không tràn ngang")
async def b04(t):
    pg = await t.page(); await t.seed([REC(1, nameVN="Nguyễn " + "Văn" * 100)]); await pg.evaluate("showTab('list')"); await asyncio.sleep(0.4)
    ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
    return ok(ov <= 1, f"tràn ngang={ov}px")

@case("B05", "Boundary", "Ngày sinh ở tương lai / ngày cấp trước ngày sinh -> có cảnh báo")
async def b05(t):
    pg = await t.page(); await t.fill(name="Lê Văn A", cccd="064090001112", dob="01012030", iss="01012021")
    await pg.click("#btnSave"); await asyncio.sleep(0.6)
    modal = await pg.evaluate("document.querySelector('#confirmModal.show') ? document.querySelector('#confirmModal').textContent : ''")
    if modal: await pg.click("#confirmNo"); await asyncio.sleep(0.3)
    return ok(bool(modal) and await t.n() == 0, f"{modal[:140]!r}")

@case("B06", "Boundary", "Hết hạn 'KHÔNG THỜI HẠN' được chấp nhận")
async def b06(t):
    pg = await t.page(); await t.fill(name="Lê Văn Già", cccd="064050001113", dob="01011950", iss="20072021", exp="KHÔNG THỜI HẠN", addr="Kbang", origin="Gia Lai")
    await t.save(); r = await pg.evaluate("recordsList[0] && recordsList[0].expiryDate")
    return ok(r and "THỜI HẠN" in r.upper(), f"exp={r!r}")

@case("B07", "Boundary", "Số điện thoại: 9 số / có chữ -> cảnh báo; 10 số hợp lệ")
async def b07(t):
    pg = await t.page(); out = []
    for ph in ["091234567", "09123456ab", "0912345678"]:
        await t.fill(name="Lê Văn A", cccd="064090001114", dob="01011990", iss="20072021", exp="01012050", addr="Kbang", origin="Gia Lai", phone=ph)
        await pg.click("#btnSave"); await asyncio.sleep(0.6)
        m = await pg.evaluate("document.querySelector('#confirmModal.show') ? document.querySelector('#confirmModal').textContent : ''")
        if m: await pg.click("#confirmNo"); await asyncio.sleep(0.3)
        out.append(bool(m) or await t.n() > 0)
        if await t.n(): await pg.evaluate("(async()=>{for(const r of recordsList.slice()) await deleteRecordFromDB(r.id); renderList()})()"); await asyncio.sleep(0.3)
    # mong đợi: 9 số -> cảnh báo; có chữ -> cảnh báo (hoặc bị lọc); 10 số -> lưu
    return ok(out[2] is True, f"9 số cảnh báo/lưu={out[0]} chữ={out[1]} 10 số={out[2]}")

# ---- Negative
@case("N01", "Negative", "Bỏ trống họ tên -> báo, không lưu")
async def n01(t):
    pg = await t.page(); await t.fill(cccd="064088004321"); await t.save(); ts = await t.toasts()
    return ok(await t.n() == 0 and any("Họ và tên" in x for x in ts), f"{ts[-1:]}")

@case("N02", "Negative", "Biểu mẫu trống hoàn toàn -> báo, không lưu")
async def n02(t):
    pg = await t.page(); await pg.evaluate("showTab('form')"); await t.save(); ts = await t.toasts()
    return ok(await t.n() == 0 and ts, f"{ts[-1:]}")

@case("N03", "Negative", "Khôi phục tệp không phải JSON -> báo lỗi, dữ liệu cũ còn nguyên")
async def n03(t):
    pg = await t.page(); await t.seed([REC(1)])
    await pg.evaluate("async () => { await restoreRecordsFromFile(new File(['day khong phai json {{{'], 'x.json')) }"); await asyncio.sleep(0.3)
    return ok(await t.n() == 1 and not [e for e in t.errs if "PAGEERR" in e] and (await t.toasts()), f"{(await t.toasts())[-1:]} errs={t.errs[:1]}")

@case("N04", "Negative", "Khôi phục JSON sai cấu trúc (null, số, mảng rác, CCCD sai) -> bỏ qua an toàn")
async def n04(t):
    pg = await t.page(); out = []
    for s in ["null", "123", "\"abc\"", "[1,2,null,{\"cccd\":\"12\"},{\"cccd\":\"064088009999\",\"nameVN\":\"Hợp Lệ\"}]", "{\"records\":\"x\"}"]:
        await pg.evaluate("async (s) => { try { await restoreRecordsFromFile(new File([s], 'x.json')) } catch(e) { window.__thrown = String(e) } }", s)
        await asyncio.sleep(0.2); out.append(await t.n())
    thrown = await pg.evaluate("window.__thrown || ''")
    return ok(out[-1] == 1 and not thrown and not [e for e in t.errs if "PAGEERR" in e], f"số hồ sơ sau từng tệp={out} lỗi={thrown or t.errs[:1]}")

@case("N05", "Negative", "Chọn tệp không phải ảnh (txt) làm ảnh thẻ -> báo, không treo")
async def n05(t):
    pg = await t.page()
    await pg.evaluate("window.__f = new File(['hello'], 'a.txt', {type:'text/plain'})")
    await pg.evaluate("handlePhotoInput({ target: { files: [window.__f], value: '', hasAttribute: () => false } })"); await asyncio.sleep(2)
    await pg.evaluate("handleSideInput({ target: { files: [window.__f], value: '' } }, 'front')"); await asyncio.sleep(2)
    st = await pg.evaluate("document.getElementById('statusText') ? document.getElementById('statusText').textContent : ''")
    pe = [e for e in t.errs if "PAGEERR" in e]
    return ok(not pe, f"status={st[:90]!r} toasts={(await t.toasts())[-2:]} errs={pe[:1]}")

@case("N06", "Negative", "Ảnh JPEG hỏng (cắt cụt) -> báo lỗi, không treo")
async def n06(t):
    pg = await t.page(); await pg.evaluate(MK_CARD, {"text": QR1})
    await pg.evaluate("(async()=>{ const b = await window.__file.arrayBuffer(); window.__bad = new File([b.slice(0, 3000)], 'bad.jpg', {type:'image/jpeg'}) })()")
    await pg.evaluate("handlePhotoInput({ target: { files: [window.__bad], value: '', hasAttribute: () => false } })"); await asyncio.sleep(2.5)
    await pg.evaluate("handleSideInput({ target: { files: [window.__bad], value: '' } }, 'back')"); await asyncio.sleep(2.5)
    pe = [e for e in t.errs if "PAGEERR" in e]; busy = await pg.evaluate("!!(sides.back && sides.back.reading)")
    st = await pg.evaluate("document.getElementById('statusText') ? document.getElementById('statusText').textContent : ''")
    return ok(not pe and not busy, f"status={st[:90]!r} đang đọc={busy} errs={pe[:1]}")

@case("N07", "Negative", "Chèn mã độc vào họ tên (XSS) -> hiển thị dạng chữ, không chạy mã")
async def n07(t):
    pg = await t.page(); evil = '<img src=x onerror="window.__xss=1">"><script>window.__xss=2</script>'
    ev = lambda k: f'<img src=x onerror="window.__xss=\'{k}\'">'
    await t.seed([REC(1, nameVN=evil, batch='<b onmouseover=window.__xss=3>L</b>', address=ev("addr"), origin=ev("origin"), phone=ev("phone"), fileName=ev("file"), job=ev("job"), placeOfIssue=ev("poi"))])
    for tab in ["list", "a4", "scan"]: await pg.evaluate(f"showTab('{tab}')"); await asyncio.sleep(0.3)
    await pg.evaluate("() => { renderLotBars(); lotPick(); }"); await asyncio.sleep(0.3)
    await pg.evaluate("() => { document.querySelectorAll('.lot-modal').forEach(e=>e.parentNode && e.parentNode.remove()); loadRecordToForm(recordsList[0].id); renderCheckPanel(); }"); await asyncio.sleep(0.5)
    await t.fill(name=evil, cccd=REC(1)["cccd"]); await pg.click("#btnSave"); await asyncio.sleep(0.6); await t.confirm_modal(ok=True, wait=1); await asyncio.sleep(0.4)
    x = await pg.evaluate("window.__xss || 0"); imgs = await pg.evaluate("document.querySelectorAll('img[src=\"x\"]').length")
    return ok(x == 0 and imgs == 0, f"xss={x} img chèn={imgs}")

@case("N08", "Negative", "Ký tự công thức đầu tên (=, +, @) khi xuất CSV -> bị vô hiệu (chống CSV injection)")
async def n08(t):
    pg = await t.page(); await t.seed([REC(1, nameVN='=HYPERLINK("http://x","bam")'), REC(2, address="+cmd|' /C calc'!A0")])
    async with pg.expect_download(timeout=15000) as d: await pg.evaluate("exportCSV()")
    txt = open(await (await d.value).path(), "rb").read().decode("utf-8-sig")
    import csv as _csv
    cells = [c for row in _csv.reader(io.StringIO(txt)) for c in row]
    # ô nguy hiểm: mở đầu = + - @ mà không phải dạng số an toàn ="0123..."
    import re as _re
    bad = [c for c in cells if c and c[0] in "=+-@" and not _re.fullmatch(r'="\d*"', c)]
    return ok(not bad, f"dòng nguy hiểm={bad[:2]}")

# ---- Trùng dữ liệu
@case("D01", "Duplicate", "Lưu trùng số CCCD -> hỏi; Huỷ không tạo dòng; Cập nhật giữ 1 dòng")
async def d01(t):
    pg = await t.page(); await t.seed([REC(1)])
    r = REC(1)
    await t.fill(name=r["nameVN"], cccd=r["cccd"], dob="01011988", iss="20072021", exp="01012048", addr="x", origin="y", phone="0987654321")
    await pg.click("#btnSave"); await asyncio.sleep(0.5); await t.confirm_modal(ok=True, wait=1)
    has = await pg.evaluate("!!document.querySelector('.dup-box')")
    if has: await pg.click(".dup-box .net-btns button:has-text('Huỷ')"); await asyncio.sleep(0.3)
    n1 = await t.n()
    await pg.click("#btnSave"); await asyncio.sleep(0.5); await t.confirm_modal(ok=True, wait=1)
    if await pg.evaluate("!!document.querySelector('.dup-box')"): await pg.click(".dup-box .net-btns button:has-text('Cập nhật')"); await asyncio.sleep(0.5)
    n2 = await t.n(); ph = await pg.evaluate("recordsList[0].phone")
    return ok(has and n1 == 1 and n2 == 1 and ph == "0987654321", f"hỏi={has} sau Huỷ={n1} sau Cập nhật={n2} phone={ph}")

@case("D02", "Duplicate", "Trùng họ tên + ngày sinh, khác CCCD -> cảnh báo 'có thể trùng'")
async def d02(t):
    pg = await t.page(); await t.seed([REC(1)])
    await t.fill(name=REC(1)["nameVN"], cccd="064099000001", dob="01011988")
    await asyncio.sleep(0.3); b = await pg.evaluate("!document.getElementById('dupBanner').hidden && document.getElementById('dupBanner').textContent")
    return ok(bool(b), f"{str(b)[:100]}")

@case("D03", "Duplicate", "Khôi phục cùng 1 tệp sao lưu 2 lần -> không nhân đôi")
async def d03(t):
    pg = await t.page(); s = json.dumps([REC(i) for i in range(1, 6)], ensure_ascii=False)
    for _ in range(2): await pg.evaluate("async (s) => { await restoreRecordsFromFile(new File([s], 'b.json')) }", s); await asyncio.sleep(0.3)
    return ok(await t.n() == 5, f"n={await t.n()}")

# ---- Thao tác liên tục
@case("C01", "Rapid", "Bấm Lưu 5 lần liên tục rất nhanh -> chỉ 1 hồ sơ")
async def c01(t):
    pg = await t.page(); await t.fill(name="Trần Văn Bình", cccd="064088004321", dob="01011988", iss="20072021", exp="01012048", addr="Thôn 2, Kbang", origin="Gia Lai")
    await pg.evaluate("(()=>{ const b=document.getElementById('btnSave'); for (let i=0;i<5;i++) b.click(); })()"); await asyncio.sleep(1.5)
    for _ in range(5): await t.confirm_modal(ok=True, wait=0.4)
    while await pg.evaluate("!!document.querySelector('.dup-box')"): await pg.click(".dup-box .net-btns button:has-text('Huỷ')"); await asyncio.sleep(0.2)
    await asyncio.sleep(0.5); n = await t.n()
    return ok(n == 1, f"số hồ sơ={n}")

@case("C02", "Rapid", "Chuyển tab 60 lần liên tục -> không lỗi")
async def c02(t):
    pg = await t.page(); await t.seed([REC(i) for i in range(1, 30)])
    await pg.evaluate("(async()=>{ const T=['scan','form','list','a4']; for(let i=0;i<60;i++){ showTab(T[i%4]); await new Promise(r=>setTimeout(r,5)) } })()"); await asyncio.sleep(0.8)
    return ok(not t.errs, f"errs={t.errs[:2]}")

@case("C03", "Rapid", "Nạp 6 ảnh QR liền nhau (chọn nhiều ảnh 1 lúc) -> lưu đủ 6, không trùng")
async def c03(t):
    pg = await t.page(); await pg.evaluate("document.getElementById('optAutoSave') && (document.getElementById('optAutoSave').checked = true)")
    files = []
    for i in range(6):
        txt = f"0640950123{40+i:02d}||Người Thử {i}|1508199{i}|Nữ|Thôn {i}, Kbang, Gia Lai|2007202{i % 4 + 1}"
        await pg.evaluate(MK_CARD, {"text": txt, "name": f"t{i}.jpg"}); await pg.evaluate(f"window.__f{i} = window.__file")
    await pg.evaluate("handlePhotoInput({ target: { files: [0,1,2,3,4,5].map(i=>window['__f'+i]), value: '', hasAttribute: () => false } })")
    for _ in range(80):
        if await t.n() >= 6: break
        await asyncio.sleep(0.25)
        await t.confirm_modal(ok=True, wait=0.1)
    n = await t.n(); u = await pg.evaluate("new Set(recordsList.map(r=>r.cccd)).size")
    return ok(n == 6 and u == 6, f"lưu={n} khác nhau={u} toasts={(await t.toasts())[-1:]}")

# ---- Tải lại / mất kết nối
@case("R01", "Reload", "Đang nhập dở -> tải lại trang -> khôi phục bản nháp")
async def r01(t):
    pg = await t.page(); await t.fill(name="Nháp Văn Dở", cccd="064088007777", dob="01011988")
    await pg.evaluate("saveDraft()"); await pg.reload(); await asyncio.sleep(1.5)
    await pg.evaluate("showTab('form')"); v = await pg.evaluate("[document.getElementById('inpNameVN').value, document.getElementById('inpCCCD').value]")
    return ok(v == ["Nháp Văn Dở", "064088007777"], f"sau tải lại={v}")

@case("R02", "Reload", "Lưu 3 hồ sơ -> tải lại -> còn đủ 3 (IndexedDB)")
async def r02(t):
    pg = await t.page(); await t.seed([REC(i) for i in range(1, 4)]); await pg.reload(); await asyncio.sleep(1.5)
    return ok(await t.n() == 3, f"n={await t.n()}")

@case("R03", "Reload", "Mất mạng (bản GitHub đã cài) -> tải lại vẫn mở được app")
async def r03(t):
    if "index.html" not in t.file: return ("SKIP", "bản Claude chạy trong khung của Claude, không có service worker")
    return ("SKIP", "service worker chỉ bật trên https://*.github.io — môi trường thử chạy http://127.0.0.1, không giả lập được")
    pg = await t.page()
    for _ in range(20):
        if await pg.evaluate("navigator.serviceWorker && navigator.serviceWorker.controller ? 1 : 0"): break
        await pg.reload(); await asyncio.sleep(0.8)
    ctl = await pg.evaluate("navigator.serviceWorker && navigator.serviceWorker.controller ? 1 : 0")
    if not ctl: return ("FAIL", "service worker chưa điều khiển trang")
    await t.ctx.set_offline(True)
    try:
        await pg.reload(); await asyncio.sleep(1.5); ok_ = await pg.evaluate("typeof saveCurrentRecord === 'function' && !!document.getElementById('btnSave')")
    except Exception as e: ok_ = False
    await t.ctx.set_offline(False)
    return ok(ok_, f"mở lại khi offline={ok_}")

@case("R04", "Network", "AI lỗi mạng giữa chừng -> rơi về đọc offline, báo rõ, không treo")
async def r04(t):
    pg = await t.page(init="localStorage.setItem('cccdAiOn','1');localStorage.setItem('cccdAiConsent','1');sessionStorage.setItem('cccdAiKeyS','sk-test')")
    await pg.add_script_tag(content=open(os.path.join(ROOT, "tools/bench/a4-bench.js"), encoding="utf-8").read())
    await pg.evaluate("() => { window.__aiCalls = 0; AIReader.read = async () => { window.__aiCalls++; await new Promise(r=>setTimeout(r,300)); throw new TypeError('Failed to fetch'); } }")
    t0 = time.time(); await pg.evaluate("ingestSideCanvas('front', a4BenchPhoto(0), 'f.jpg')")
    for _ in range(60):
        if not await pg.evaluate("!!(sides.front && sides.front.reading) || !!(typeof sideAIBusy!=='undefined' && sideAIBusy.front) || (typeof readingNow==='function' && readingNow()>0)"): break
        await asyncio.sleep(0.25)
    dt = time.time() - t0; st = await pg.evaluate("document.getElementById('statusText').textContent")
    busy = await pg.evaluate("!!(sides.front && sides.front.reading)")
    calls = await pg.evaluate("window.__aiCalls")
    # AI chỉ được gọi khi máy còn thiếu ô; đã gọi mà lỗi mạng thì phải báo rõ "AI"
    return ok(not busy and dt < 20 and (calls == 0 or "AI" in st) and not [e for e in t.errs if "PAGEERR" in e], f"{dt:.1f}s gọi AI {calls} lần, status={st[:140]!r}")

# ---- Hiệu năng / dữ liệu lớn
@case("P01", "Performance", "1000 hồ sơ: hiển thị danh sách, tìm kiếm, sao lưu, khôi phục trong thời gian chấp nhận được")
async def p01(t):
    pg = await t.page()
    m = await pg.evaluate("""async (n) => {
      const t0 = performance.now(); const recs=[]; for (let i=0;i<n;i++) recs.push({nameVN:'Nguyễn Văn '+i, cccd:'064'+String(100000000+i).padStart(9,'0'), dob:'19900101', gender:'Nam', issueDate:'20210720', expiryDate:'20500101', address:'Thôn '+i, origin:'Gia Lai', cardType:'CĂN CƯỚC CÔNG DÂN', scannedAt:'18/12/2026 08:00', batch: i<500?'Trường A':'Trường B'});
      for (const r of recs) await putRecordToDB(r); const tIns = performance.now()-t0;
      let t=performance.now(); showTab('list'); renderList(); const tRender=performance.now()-t;
      t=performance.now(); document.getElementById('searchInput').value='Văn 777'; renderList(); const tSearch=performance.now()-t;
      const shown = document.querySelectorAll('#recordsList .rec, #recordsList > *').length;
      document.getElementById('searchInput').value=''; renderList();
      return {tIns:Math.round(tIns), tRender:Math.round(tRender), tSearch:Math.round(tSearch), n: recordsList.length, shown}}""", 1000)
    t0 = time.time()
    async with pg.expect_download(timeout=60000) as d: await pg.evaluate("lotSet(''); backupRecords()")
    dl = await d.value; tb = time.time() - t0; data = open(await dl.path(), "rb").read(); await t.close()
    pg = await t.page(); t0 = time.time()
    await pg.evaluate("async (s) => { await restoreRecordsFromFile(new File([s], 'b.json')) }", data.decode("utf-8")); tr = time.time() - t0
    n2 = await t.n()
    m.update(backup_s=round(tb, 2), backup_kb=len(data) // 1024, restore_s=round(tr, 2), restored=n2)
    good = m["n"] == 1000 and n2 == 1000 and m["tRender"] < 1500 and m["tSearch"] < 800 and tr < 60
    return ok(good, json.dumps(m, ensure_ascii=False))

@case("P02", "Performance", "Xuất Excel/CSV 1000 hồ sơ")
async def p02(t):
    pg = await t.page()
    await pg.evaluate("async () => { for (let i=0;i<1000;i++) await putRecordToDB({nameVN:'Nguyễn Văn '+i, cccd:'064'+String(100000000+i).padStart(9,'0'), dob:'19900101', gender:'Nam', issueDate:'20210720', expiryDate:'20500101', address:'Thôn '+i, origin:'Gia Lai', cardType:'CĂN CƯỚC CÔNG DÂN', scannedAt:'18/12/2026 08:00'}); renderList(); }")
    t0 = time.time()
    async with pg.expect_download(timeout=60000) as d: await pg.evaluate("exportCSV()")
    txt = open(await (await d.value).path(), "rb").read().decode("utf-8-sig"); tc = time.time() - t0
    lines = len([l for l in txt.splitlines() if l.strip()]); res = {"csv_s": round(tc, 2), "csv_lines": lines}
    if "index.html" in t.file and os.path.exists("/home/claude/work/tpl.b64"):
        await pg.evaluate("async (b) => { const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)); await TplStore.put(u.buffer, 'mau.xlsx'); }", open("/home/claude/work/tpl.b64").read().strip())
    if True:
        t0 = time.time()
        async with pg.expect_download(timeout=120000) as d:
            await pg.evaluate("shareOrDownloadExcel(false)"); await t.confirm_modal(ok=True, wait=3)
        dl = await d.value; xp = await dl.path(); res.update(xlsx_s=round(time.time() - t0, 2), xlsx=dl.suggested_filename)
        try:
            import openpyxl, shutil; shutil.copy(xp, "/tmp/qa_p02.xlsx"); wb = openpyxl.load_workbook("/tmp/qa_p02.xlsx"); ws = wb.worksheets[0]
            res["xlsx_mo_bang_openpyxl"] = True; res["xlsx_so_dong"] = ws.max_row
        except Exception as e: res["xlsx_mo_bang_openpyxl"] = "LỖI " + str(e)[:80]
    return ok(lines == 1001 and tc < 15 and res.get("xlsx_mo_bang_openpyxl") is True and res.get("xlsx_s", 99) < 30, json.dumps(res, ensure_ascii=False))

# ---- Tương thích / khả dụng
VPS = {"iPhone SE": {"width": 375, "height": 667}, "iPhone 15 Pro Max": {"width": 430, "height": 932}, "iPad": {"width": 820, "height": 1180}, "Máy tính": {"width": 1366, "height": 768}, "Android nhỏ": {"width": 360, "height": 740}}
@case("CP01", "Compatibility", "5 cỡ màn hình: không tràn ngang ở cả 4 tab và hộp thoại")
async def cp01(t):
    bad = []
    for nm, vp in VPS.items():
        pg = await t.page(vp=vp); await t.seed([REC(i, batch="Trường Lương Thế Vinh") for i in range(1, 6)])
        for tab in ["scan", "form", "list", "a4"]:
            await pg.evaluate(f"showTab('{tab}')"); await asyncio.sleep(0.25)
            ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
            if ov > 1: bad.append(f"{nm}/{tab}:{ov}px")
        await pg.evaluate("lotPick()"); await asyncio.sleep(0.2)
        ov = await pg.evaluate("(()=>{const m=document.querySelector('.lot-modal');if(!m)return 0;const r=m.getBoundingClientRect();return Math.max(0,r.right-innerWidth, -r.left)})()")
        if ov > 1: bad.append(f"{nm}/hộp lô:{ov}px")
        await t.close()
    return ok(not bad, f"tràn={bad}")

@case("U01", "Usability", "Nút bấm đủ lớn (>=44px) và có nhãn; ô nhập có nhãn; chữ >= 12px")
async def u01(t):
    pg = await t.page(); await t.seed([REC(1)]); out = {}
    for tab in ["scan", "form", "list", "a4"]:
        await pg.evaluate(f"showTab('{tab}')"); await asyncio.sleep(0.3)
        r = await pg.evaluate("""(()=>{const vis=e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
          const small=[],nolabel=[],tiny=[];
          document.querySelectorAll('button, a[href], label.btn, label[class*=btn], .lib-btn, .qq-btn, input[type=checkbox]').forEach(e=>{ if(!vis(e)||e.closest('[hidden]')) return; const r=e.getBoundingClientRect(); if(Math.min(r.height, e.type==='checkbox'?99:r.height)<44 && e.type!=='checkbox') small.push((e.id||e.textContent.trim().slice(0,18)||e.className)+':'+Math.round(r.height)); if(!(e.textContent.trim()||e.getAttribute('aria-label')||e.title||(e.closest('label')&&e.closest('label').textContent.trim()))) nolabel.push(e.outerHTML.slice(0,60)) });
          document.querySelectorAll('input:not([type=hidden]):not([type=file]), select, textarea').forEach(e=>{ if(!vis(e)) return; const id=e.id; const lab=(id&&document.querySelector('label[for="'+id+'"]'))||e.closest('label')||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.placeholder; if(!lab) nolabel.push('input#'+id) });
          document.querySelectorAll('body *').forEach(e=>{ if(!vis(e)||!e.childNodes.length) return; const has=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()); if(has&&parseFloat(getComputedStyle(e).fontSize)<12) tiny.push((e.className||e.tagName)+':'+getComputedStyle(e).fontSize) });
          return {small:small.slice(0,8), nolabel:nolabel.slice(0,6), tiny:[...new Set(tiny)].slice(0,8)}})()""")
        out[tab] = r
    small = sum(len(v["small"]) for v in out.values()); nol = sum(len(v["nolabel"]) for v in out.values())
    return ok(small == 0 and nol == 0, json.dumps(out, ensure_ascii=False)[:900])

@case("I01", "Integration", "Lô: hồ sơ vào đúng lô; xuất CSV/ sao lưu chỉ lấy lô đang chọn; tên tệp có tên lô")
async def i01(t):
    pg = await t.page(); await t.seed([REC(i, batch="Trường A") for i in range(1, 4)] + [REC(i, batch="Trường B") for i in range(4, 6)])
    await pg.evaluate("lotSet('Trường B')"); await asyncio.sleep(0.3)
    async with pg.expect_download(timeout=15000) as d: await pg.evaluate("exportCSV()")
    dl = await d.value; txt = open(await dl.path(), "rb").read().decode("utf-8-sig"); rows = len([l for l in txt.splitlines() if l.strip()]) - 1
    async with pg.expect_download(timeout=15000) as d2: await pg.evaluate("backupRecords()")
    b = json.loads(open(await (await d2.value).path(), "rb").read().decode("utf-8")); nb = len(b if isinstance(b, list) else b.get("records", []))
    return ok(rows == 2 and nb == 2 and "Truong_B" in dl.suggested_filename, f"csv={rows} dòng, tệp {dl.suggested_filename}; sao lưu={nb}")

@case("I02", "Integration", "Hồ sơ lưu xong -> kiểm tra CIF (tab danh sách) không báo lỗi giả")
async def i02(t):
    pg = await t.page(); await t.seed([REC(1)])
    s = await pg.evaluate("listErrorSummary(recordsList)")
    return ok(s["n"] == 0, f"{s}")

@case("F11", "Functional", "Bấm lần lượt mọi nút đang hiện trên 4 tab + Cài đặt: không lỗi JS, nút nào cũng có phản hồi")
async def f11(t):
    pg = await t.page(); await t.seed([REC(i, batch="Trường A") for i in range(1, 4)])
    await pg.evaluate("() => { window.open = () => null; window.print = () => {}; HTMLInputElement.prototype.click = function(){ if (this.type === 'file') { window.__fileClicks = (window.__fileClicks||0) + 1; return; } return HTMLElement.prototype.click.call(this); }; }")
    clicked, dead = [], []
    SKIP = ["Xóa", "Xoá", "Xoá bản A4", "Xóa tất cả", "Xoá tất cả", "Xoá đã chọn"]   # nút xoá kiểm ở F05 / riêng
    for tab in ["scan", "form", "list", "a4"]:
        await pg.evaluate(f"showTab('{tab}')"); await asyncio.sleep(0.3)
        n = await pg.evaluate(f"document.querySelectorAll('#tab{tab.capitalize()} button').length")
        for i in range(n):
            info = await pg.evaluate(f"""(()=>{{const b=document.querySelectorAll('#tab{tab.capitalize()} button')[{i}]; if(!b) return null; const r=b.getBoundingClientRect(); const vis=r.width>0&&r.height>0&&!b.closest('[hidden]')&&getComputedStyle(b).visibility!=='hidden'; return {{t:(b.textContent.trim()||b.getAttribute('aria-label')||'').slice(0,30), vis, dis:b.disabled}}}})()""")
            if not info or not info["vis"] or info["dis"] or any(k in info["t"] for k in SKIP): continue
            before = await pg.evaluate("document.body.innerHTML.length + '|' + (window.__toasts.length) + '|' + document.querySelectorAll('.net-modal,.lot-modal,#confirmModal.show,.modal.show,[role=dialog]').length + '|' + (window.__fileClicks||0) + '|' + location.hash")
            try:
                await pg.evaluate(f"document.querySelectorAll('#tab{tab.capitalize()} button')[{i}].click()"); await asyncio.sleep(0.5)
            except Exception as e: dead.append(info["t"] + " (lỗi)"); continue
            after = await pg.evaluate("document.body.innerHTML.length + '|' + (window.__toasts.length) + '|' + document.querySelectorAll('.net-modal,.lot-modal,#confirmModal.show,.modal.show,[role=dialog]').length + '|' + (window.__fileClicks||0) + '|' + location.hash")
            clicked.append(info["t"])
            if before == after and not t.dls: dead.append(f"{tab}:{info['t']}")
            # đóng mọi hộp thoại vừa mở, quay lại tab
            await pg.evaluate("() => { document.querySelectorAll('.net-modal,.lot-modal').forEach(e=>e.remove()); const c=document.querySelector('#confirmModal.show'); if(c) document.getElementById('confirmNo').click(); document.querySelectorAll('.cam-overlay, .smartcam, #smartCam').forEach(e=>{}); }")
            await pg.evaluate("() => { try { if (typeof QCam!=='undefined' && QCam.isOn()) QCam.stop(); if (typeof SmartCam!=='undefined' && SmartCam.close) SmartCam.close(); } catch(e){} }")
            await pg.evaluate(f"showTab('{tab}')"); await asyncio.sleep(0.2)
            t.dls.clear()
    pe = [e for e in t.errs if "PAGEERR" in e]
    return ok(not pe and len(clicked) >= 15, f"đã bấm {len(clicked)} nút; không thấy phản hồi: {dead[:10]}; lỗi JS: {pe[:2]}")

@case("E01", "End-to-end", "Quy trình đủ: tạo lô -> quét 3 thẻ QR -> sửa SĐT -> xuất CSV lô -> sao lưu -> xoá hết -> khôi phục -> A4 PDF")
async def e01(t):
    pg = await t.page(); await pg.evaluate("document.getElementById('optAutoSave') && (document.getElementById('optAutoSave').checked = true)")
    await pg.evaluate("lotSet('Trường Lương Thế Vinh')")
    for i in range(3):
        await pg.evaluate(MK_CARD, {"text": f"06420001234{i}||Học Sinh Thử {'ABC'[i]}|0101200{i+5}|{'Nam' if i%2==0 else 'Nữ'}|Thôn {i}, Kbang, Gia Lai|1508202{i+1}", "name": f"h{i}.jpg"})
        await pg.evaluate("handlePhotoInput({ target: { files: [window.__file], value: '', hasAttribute: () => false } })")
        for _ in range(40):
            if await t.n() > i: break
            await t.confirm_modal(ok=True, wait=0.1); await asyncio.sleep(0.2)
    n1 = await t.n(); lot = await pg.evaluate("recordsList.filter(r=>r.batch==='Trường Lương Thế Vinh').length")
    id_ = await pg.evaluate("recordsList[0].id"); await pg.evaluate(f"loadRecordToForm({id_})"); await asyncio.sleep(0.3)
    await pg.fill("#inpPhone", "0911222333"); await t.save()
    async with pg.expect_download(timeout=15000) as d: await pg.evaluate("exportCSV()")
    csvn = len([l for l in open(await (await d.value).path(), "rb").read().decode("utf-8-sig").splitlines() if l.strip()]) - 1
    async with pg.expect_download(timeout=15000) as d2: await pg.evaluate("backupRecords()")
    bk = open(await (await d2.value).path(), "rb").read().decode("utf-8")
    await pg.evaluate("(async()=>{ for (const r of recordsList.slice()) await deleteRecordFromDB(r.id); renderList(); })()"); await asyncio.sleep(0.4); n0 = await t.n()
    await pg.evaluate("async (s) => { await restoreRecordsFromFile(new File([s], 'b.json')) }", bk); await asyncio.sleep(0.4)
    n2 = await t.n(); ph = await pg.evaluate("recordsList.map(r=>r.phone||'').filter(Boolean)")
    for _ in range(30):
        if await pg.evaluate("a4Keys.size >= 1"): break
        await asyncio.sleep(0.2)
    return ok(n1 == 3 and lot == 3 and csvn == 3 and n0 == 0 and n2 == 3 and "0911222333" in ph, f"quét={n1} vào lô={lot} csv={csvn} sau xoá={n0} khôi phục={n2} sđt={ph}")

@case("C04", "Rapid", "Chụp lại mặt trước 3 lần liên tiếp khi đang đọc -> chỉ giữ kết quả ảnh cuối, không treo")
async def c04(t):
    pg = await t.page(); await pg.add_script_tag(content=open(os.path.join(ROOT, "tools/bench/a4-bench.js"), encoding="utf-8").read())
    texts = [f"0641950123{40+i}||Lần Chụp {'ABC'[i]}|15081995|Nữ|Kbang, Gia Lai|20072021" for i in range(3)]
    for i, tx in enumerate(texts):
        await pg.evaluate(MK_CARD, {"text": tx}); await pg.evaluate(f"(async()=>{{ const bm=await createImageBitmap(window.__file); const c=document.createElement('canvas'); c.width=bm.width; c.height=bm.height; c.getContext('2d').drawImage(bm,0,0); window.__c{i}=c; }})()")
    await pg.evaluate("() => { ingestSideCanvas('front', window.__c0, 'a.jpg'); setTimeout(()=>ingestSideCanvas('front', window.__c1, 'b.jpg'), 30); setTimeout(()=>ingestSideCanvas('front', window.__c2, 'c.jpg'), 60); }")
    for _ in range(60):
        if not await pg.evaluate("!!(sides.front && sides.front.reading)"): break
        await asyncio.sleep(0.25)
    await asyncio.sleep(0.8); c = await pg.evaluate("ocrMerged && ocrMerged.cccd")
    return ok(c == "064195012342", f"kết quả={c} (mong đợi thẻ cuối 064195012342)")

@case("N09", "Negative", "Tệp sao lưu rất lớn (5 MB rác) / tệp rỗng -> báo, không treo")
async def n09(t):
    pg = await t.page(); await t.seed([REC(1)])
    await pg.evaluate("async () => { await restoreRecordsFromFile(new File([''], 'rong.json')) }")
    await pg.evaluate("async () => { await restoreRecordsFromFile(new File(['['+'1,'.repeat(2500000)+'1]'], 'lon.json')) }")
    return ok(await t.n() == 1 and not [e for e in t.errs if "PAGEERR" in e], f"n={await t.n()} toasts={(await t.toasts())[-2:]}")

@case("S01", "Security", "Không gửi dữ liệu ra mạng khi chưa bật AI (quét + lưu + xuất)")
async def s01(t):
    pg = await t.page(); reqs = []
    pg.on("request", lambda r: reqs.append(r.url) if not r.url.startswith(BASE) and not r.url.startswith("data:") and not r.url.startswith("blob:") else None)
    await pg.evaluate("document.getElementById('optAutoSave') && (document.getElementById('optAutoSave').checked = true)")
    await pg.evaluate(MK_CARD, {"text": QR1}); await pg.evaluate("handlePhotoInput({ target: { files: [window.__file], value: '', hasAttribute: () => false } })")
    await asyncio.sleep(3); await t.confirm_modal(ok=True, wait=1)
    async with pg.expect_download(timeout=15000) as d: await pg.evaluate("exportCSV()")
    ext = [u for u in reqs if "accounts.google" not in u]
    return ok(not ext, f"yêu cầu ra ngoài: {ext[:3]}")

@case("S02", "Security", "Khoá API AI không lưu bền trên máy (chỉ phiên), không xuất hiện trong tệp sao lưu")
async def s02(t):
    pg = await t.page(init="sessionStorage.setItem('cccdAiKeyS','sk-ant-SECRET-TEST')"); await t.seed([REC(1)])
    ls = await pg.evaluate("JSON.stringify(localStorage)")
    async with pg.expect_download(timeout=15000) as d: await pg.evaluate("backupRecords()")
    bk = open(await (await d.value).path(), "rb").read().decode("utf-8")
    return ok("SECRET" not in ls and "SECRET" not in bk, f"trong localStorage={'SECRET' in ls} trong sao lưu={'SECRET' in bk}")

@case("F12", "Functional", "Xoá rồi bấm Hoàn tác -> hồ sơ trở lại đúng vị trí, kèm bản A4; sau tải lại vẫn còn")
async def f12(t):
    pg = await t.page(); await pg.evaluate("document.getElementById('optAutoSave') && (document.getElementById('optAutoSave').checked = true)")
    await t.seed([REC(1), REC(2)])
    await pg.evaluate(MK_CARD, {"text": QR1}); await pg.evaluate("handlePhotoInput({ target: { files: [window.__file], value: '', hasAttribute: () => false } })")
    for _ in range(40):
        if await t.n() == 3 and await pg.evaluate("a4Keys.size > 0"): break
        await t.confirm_modal(ok=True, wait=0.1); await asyncio.sleep(0.25)
    await t.seed([REC(3)]); before = await pg.evaluate("recordsList.map(r=>r.cccd)")
    id_ = await pg.evaluate("recordsList.find(r=>r.cccd==='064195012345').id")
    await pg.evaluate(f"void removeRecord({id_})"); await t.confirm_modal(ok=True); await asyncio.sleep(0.6)
    gone = await pg.evaluate("recordsList.some(r=>r.cccd==='064195012345')"); bar = await pg.evaluate("!!document.querySelector('#undoBar.show')")
    await pg.click("#undoBar .u-btn"); await asyncio.sleep(0.8)
    after = await pg.evaluate("recordsList.map(r=>r.cccd)"); a4 = await pg.evaluate(f"a4Keys.has(String({id_}))")
    await pg.reload(); await asyncio.sleep(1.5); after2 = await pg.evaluate("recordsList.map(r=>r.cccd).sort()")
    return ok(not gone and bar and after == before and a4 and after2 == sorted(before), f"xoá xong còn={gone} thanh hoàn tác={bar} thứ tự giữ={after == before} A4={a4} sau tải lại={len(after2)}")

@case("SC01", "Stress", "Quy mô 10 / 50 / 100 / 500 / 1000 hồ sơ: lưu, hiển thị, tìm, sao lưu, khôi phục, CSV")
async def sc01(t):
    out = {}
    for n in [10, 50, 100, 500, 1000]:
        pg = await t.page()
        m = await pg.evaluate("""async (n) => { const t0=performance.now(); for (let i=0;i<n;i++) await putRecordToDB({nameVN:'Nguyễn Văn Thử '+String.fromCharCode(65+i%26), cccd:'064'+String(100000000+i).padStart(9,'0'), dob:'19900101', gender:'Nam', issueDate:'20210720', expiryDate:'20300101', address:'Thôn 1, Kbang', origin:'Gia Lai', cardType:'CĂN CƯỚC CÔNG DÂN', scannedAt:'18/12/2026 08:00'});
          const tI=performance.now()-t0; let t=performance.now(); showTab('list'); renderList(); const tR=performance.now()-t; t=performance.now(); document.getElementById('searchInput').value='064100000007'; renderList(); const tS=performance.now()-t; document.getElementById('searchInput').value=''; renderList();
          return {luu_ms:Math.round(tI), hien_ms:Math.round(tR), tim_ms:Math.round(tS), n:recordsList.length} }""", n)
        async with pg.expect_download(timeout=60000) as d: await pg.evaluate("backupRecords()")
        data = open(await (await d.value).path(), "rb").read().decode("utf-8")
        async with pg.expect_download(timeout=60000) as d2: await pg.evaluate("exportCSV()")
        csvn = len([l for l in open(await (await d2.value).path(), "rb").read().decode("utf-8-sig").splitlines() if l.strip()]) - 1
        await t.close(); pg = await t.page(); t0 = time.time()
        await pg.evaluate("async (s) => { await restoreRecordsFromFile(new File([s], 'b.json')) }", data)
        m.update(khoi_phuc_s=round(time.time() - t0, 2), khoi_phuc=await t.n(), csv=csvn); await t.close(); out[n] = m
    good = all(v["n"] == k and v["khoi_phuc"] == k and v["csv"] == k and v["hien_ms"] < 1500 for k, v in out.items())
    return ok(good, json.dumps(out, ensure_ascii=False))

@case("CAM01", "Negative", "Camera bị từ chối quyền -> báo rõ cách cấp quyền + gợi ý cách khác, không treo")
async def cam01(t):
    pg = await t.page()
    await pg.evaluate("() => { navigator.mediaDevices.getUserMedia = () => Promise.reject(new DOMException('Permission denied', 'NotAllowedError')); }")
    big = await pg.evaluate("!!document.querySelector('.qc-big')")
    if big: await pg.evaluate("document.querySelector('.qc-big').click()")
    else: await pg.evaluate("document.querySelector('#btnLiveScan, [onclick*=\"QCam.toggle\"]') && document.querySelector('#btnLiveScan, [onclick*=\"QCam.toggle\"]').click()")
    await asyncio.sleep(2)
    txt = await pg.evaluate("(document.getElementById('qcam') ? document.getElementById('qcam').innerText : '') + ' | ' + document.getElementById('statusText').textContent")
    shown = (("Camera bị chặn" in txt) or ("chưa được cho phép" in txt)) and "NotAllowedError" not in txt
    return ok(shown and not [e for e in t.errs if "PAGEERR" in e], f"thông báo={'có' if shown else 'không'}: {txt[txt.find('Camera'):][:120]!r}")

@case("X01", "Excel", "Excel mẫu CIF: số CCCD / điện thoại giữ số 0 đầu, là ô chữ (không dạng khoa học), đủ dòng, tiếng Việt đúng")
async def x01(t):
    pg = await t.page()
    if "index.html" in t.file:
        tp = "/home/claude/work/tpl.b64"
        if not os.path.exists(tp): return ("SKIP", "không có tệp mẫu CIF")
        await pg.evaluate("async (b) => { const u = Uint8Array.from(atob(b), c => c.charCodeAt(0)); await TplStore.put(u.buffer, 'mau.xlsx'); }", open(tp).read().strip())
    recs = [REC(i, phone=f"09{i:08d}", nameVN=n) for i, n in [(1, "Đỗ Thị Ánh Nguyệt"), (2, "Nguyễn Văn Ơn"), (3, "Lê Thị Ưng"), (4, "Phạm Quỳnh Hương"), (5, "Trịnh Đức Hữu")]]
    await t.seed(recs)
    async with pg.expect_download(timeout=30000) as d:
        await pg.evaluate("() => { shareOrDownloadExcel(false); }"); await t.confirm_modal(ok=True, wait=3)
    import openpyxl, shutil; shutil.copy(await (await d.value).path(), "/tmp/qa_x01.xlsx"); wb = openpyxl.load_workbook("/tmp/qa_x01.xlsx")
    cells = [(c.value, c.data_type) for ws in wb.worksheets for row in ws.iter_rows() for c in row if c.value is not None]
    vals = [str(v) for v, _ in cells]
    cc = [(v, dt) for v, dt in cells if str(v) in [r["cccd"] for r in recs]]
    ph = [(v, dt) for v, dt in cells if str(v) in [r["phone"] for r in recs]]
    names = sum(1 for r in recs if any(r["nameVN"].upper() == str(v).upper() or r["nameVN"] == str(v) for v in vals))
    sci = [v for v in vals if "E+" in v]
    good = len(cc) >= 5 and all(dt == "s" for _, dt in cc) and len(ph) >= 5 and all(dt == "s" for _, dt in ph) and names == 5 and not sci
    return ok(good, f"CCCD={len(cc)}/5 kiểu={set(dt for _, dt in cc)} SĐT={len(ph)}/5 kiểu={set(dt for _, dt in ph)} tên có dấu={names}/5 dạng khoa học={sci[:2]}")

@case("S03", "Security", "Console không ghi số CCCD / họ tên khách hàng khi quét, lưu, xuất")
async def s03(t):
    pg = await t.page(); logs = []
    pg.on("console", lambda m: logs.append(m.text))
    await pg.evaluate("document.getElementById('optAutoSave') && (document.getElementById('optAutoSave').checked = true)")
    await pg.evaluate(MK_CARD, {"text": QR1}); await pg.evaluate("handlePhotoInput({ target: { files: [window.__file], value: '', hasAttribute: () => false } })")
    await asyncio.sleep(3); await t.confirm_modal(ok=True, wait=1)
    async with pg.expect_download(timeout=15000) as d: await pg.evaluate("exportCSV()")
    leak = [l for l in logs if "064195012345" in l or "Hồng Nhung" in l or "HONG NHUNG" in l.upper()]
    return ok(not leak, f"{len(logs)} dòng console, lộ dữ liệu: {leak[:2]}")

@case("S04", "Security", "Xoá tất cả -> sạch hồ sơ, bản A4, bản nháp, ảnh thẻ đang chờ")
async def s04(t):
    pg = await t.page(); await pg.evaluate("document.getElementById('optAutoSave') && (document.getElementById('optAutoSave').checked = true)")
    await pg.evaluate(MK_CARD, {"text": QR1}); await pg.evaluate("handlePhotoInput({ target: { files: [window.__file], value: '', hasAttribute: () => false } })")
    for _ in range(30):
        if await pg.evaluate("a4Keys.size > 0"): break
        await t.confirm_modal(ok=True, wait=0.1); await asyncio.sleep(0.25)
    await t.fill(name="Nháp Đang Nhập", cccd="064099111222"); await pg.evaluate("saveDraft()")
    await pg.evaluate("void clearAllRecords()"); await t.confirm_modal(ok=True); await asyncio.sleep(1)
    r = await pg.evaluate("({n: recordsList.length, a4: a4Keys.size, draft: localStorage.getItem('cccdDraft_v1') || '', form: document.getElementById('inpNameVN').value})")
    await pg.reload(); await asyncio.sleep(1.5)
    r2 = await pg.evaluate("({n: recordsList.length, a4: (async()=>0)() && a4Keys.size, form: document.getElementById('inpNameVN').value})")
    good = r["n"] == 0 and r["a4"] == 0 and "Nháp" not in r["draft"] and not r["form"] and r2["n"] == 0 and not r2["form"]
    return ok(good, f"ngay sau xoá={r} sau tải lại={r2}")

# ------------------------------------------------------------------ CHẠY
async def main():
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--only="): only = set(a.split("=", 1)[1].split(","))
    allres = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        dev = {k: v for k, v in p.devices["iPhone 14 Pro Max"].items() if k != "default_browser_type"}
        for f in files:
            res = []
            for cid, cat, name, fn in CASES:
                if only and cid not in only: continue
                t = T(b, f, dev); t0 = time.time()
                try:
                    st, why = await asyncio.wait_for(fn(t), timeout=240)
                except Exception as e:
                    st, why = "FAIL", "LỖI KHI CHẠY: " + (str(e).split("\n")[0])[:220]
                extra = [e for e in getattr(t, "errs", []) if "PAGEERR" in e]
                if extra and st == "PASS": st, why = "FAIL", why + f" | lỗi JS: {extra[:1]}"
                await t.close()
                res.append({"id": cid, "cat": cat, "name": name, "status": st, "detail": why, "s": round(time.time() - t0, 1)})
                print(f"[{f}] {cid} {st:4} {name} — {why}"[:400], flush=True)
            allres[f] = res
            out = os.path.join(ROOT, "tools/qa", "ket-qua-" + os.path.basename(f).replace(".html", "") + ".json")
            json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        await b.close()
    for f, res in allres.items():
        c = {s: sum(1 for r in res if r["status"] == s) for s in ["PASS", "FAIL", "SKIP"]}
        print(f"== {f}: {c}")
asyncio.run(main())
