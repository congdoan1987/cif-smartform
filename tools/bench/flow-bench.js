// ĐO TOÀN LUỒNG ĐỌC THẺ NHƯ NGƯỜI DÙNG (dữ liệu GIẢ có đáp án) — chạy trong trang app, sau a4-bench.js + accuracy-bench.js
// Đưa ảnh vào đúng hàm app dùng khi chụp (ingestSideCanvas), đo:
//  - tShow: từ lúc nhận ảnh mặt trước đến khi bảng kết quả hiện số CCCD
//  - tDone: đến khi đọc xong cả 2 mặt và mọi việc chạy nền (quê quán, đối chiếu) kết thúc
// rồi so từng ô với đáp án: đúng / SAI tự điền / để trống hoặc đánh dấu "cần kiểm tra".
(function () {
  const A = window.__accb; if (!A) throw new Error("cần nạp accuracy-bench.js trước");
  const { person, front, back, shoot, same, FIELDS } = A;
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const busy = () => (typeof originPending !== "undefined" && originPending) || (typeof readingNow === "function" && readingNow() > 0) ||
    ["front", "back"].some(k => sides[k] && sides[k].reading);
  async function idle(maxMs) { const t = performance.now(); await sleep(30); while (busy() && performance.now() - t < maxMs) await sleep(40); }
  const mismatchShown = () => !!document.querySelector("#ocrResult [data-mismatch]");
  // ảnh có mã QR bị hỏng (che ~1/3 mã) — bộ dò QR không giải được, phải đọc chữ
  function frontBrokenQR(p) {
    const c = front(p, true), x = c.getContext("2d"), q = 128, X = c.width - q - 28, Y = 28;
    x.fillStyle = "#fff"; x.fillRect(X + 10, Y + 30, q * 0.55, q * 0.5); x.fillStyle = "#c8c8c8"; x.fillRect(X + q * 0.5, Y + q * 0.6, q * 0.4, q * 0.3);
    return c;
  }
  function photos(kind, seed) {
    const p = person(seed), cond = ["nghieng", "mo", "loa", "toi"].includes(kind) ? kind : "tot";
    if (kind === "qr_ro") return { p, F: shoot(front(p, true), seed, "tot"), B: shoot(back(p), seed + 500, "tot") };
    if (kind === "qr_hong") return { p, F: shoot(frontBrokenQR(p), seed, "tot"), B: shoot(back(p), seed + 500, "tot") };
    if (kind === "anh_trung") { const F = shoot(front(p, false), seed, "tot"); return { p, F, B: F }; }
    if (kind === "ghep_nham" || kind === "ghep_nham_qr") {
      const q = person(seed + 7777);   // người thứ 2: mặt sau của người khác
      return { p, F: shoot(front(p, kind === "ghep_nham_qr"), seed, "tot"), B: shoot(back(q), seed + 500, "tot"), other: q };
    }
    return { p, F: shoot(front(p, false), seed, cond), B: shoot(back(p), seed + 500, cond) };
  }
  function grade(p, kind) {
    const m = (typeof ocrMerged !== "undefined" && ocrMerged) || null, f = {};
    for (const k of FIELDS) {
      const want = p[k], got = m ? (m[k] || "") : "";
      f[k] = !got ? "trong" : same(k, got, want) ? (m.ok && m.ok[k] ? "dung" : "dung_vang") : (m.ok && m.ok[k] ? "SAI_XANH" : "sai_vang");
      if (f[k] !== "dung" && f[k] !== "dung_vang") { f[k + "_got"] = String(got).slice(0, 70); f[k + "_want"] = want; }
    }
    return f;
  }
  // CLAUDE GIẢ (mô phỏng): trả đúng dữ liệu của thẻ đang chụp sau ~0,9 giây, theo cả khóa V15 mới lẫn khóa cũ.
  // Chỉ để đo luồng tự điền / số lần gọi / số lần bấm — KHÔNG đo độ chính xác thật của Claude.
  let aiCur = null; const AIC = { calls: 0 };
  const dmy = (y) => y && /^\d{8}$/.test(y) ? `${y.slice(6)}/${y.slice(4, 6)}/${y.slice(0, 4)}` : (y || "");
  function aiAnswer(t, side) {
    if (!t) return {};
    const fr = side !== "back", bk = side !== "front";
    return { cardType: "CĂN CƯỚC CÔNG DÂN", fullName: fr ? t.nameVN.toUpperCase() : "", idNumber: fr ? t.cccd : "", oldId: "", sex: fr ? t.gender : "", birthDate: fr ? t.dob : "",
      issueDate: bk ? t.issueDate : "", expiryDate: fr ? t.expiryDate : "", residence: fr ? t.address : "", hometown: fr ? t.origin : "", birthRegistration: "", issuer: "",
      so_cccd: fr ? t.cccd : null, ho_ten: fr ? t.nameVN.toUpperCase() : null, gioi_tinh: fr ? t.gender : null, ngay_sinh: fr ? dmy(t.dob) : null, ngay_cap: bk ? dmy(t.issueDate) : null,
      ngay_het_han: fr ? dmy(t.expiryDate) : null, loai_the: "CĂN CƯỚC CÔNG DÂN", que_quan_hoac_noi_dkks: fr ? t.origin : null, noi_thuong_tru_hoac_cu_tru: fr ? t.address : null, mrz: null, so_cmnd_cu: null };
  }
  function aiMockOn() {
    try { localStorage.setItem("cccdAiOn", "1"); localStorage.setItem("cccdAiConsent", "1"); sessionStorage.setItem("cccdAiKeyS", "khoa-gia-de-do"); } catch (e) {}
    AIReader.read = async () => { AIC.calls++; const c = aiCur; await sleep(900); return aiAnswer(c.t, c.side); };
    const of = window.fetch;
    window.fetch = async (u, o) => {
      if (!String(u).includes("anthropic.com")) return of(u, o);
      AIC.calls++; const c = aiCur; await sleep(900);
      const a = aiAnswer(c.t, "both"), b = JSON.parse(o.body), txt = b.messages[0].content.filter(x => x.type === "text").map(x => x.text).join("");
      const keys = (txt.match(/"(\w+)":""/g) || []).map(x => x.slice(1, x.indexOf('"', 1))), j = {}; for (const k of keys) j[k] = a[k] || "";
      return new Response(JSON.stringify({ content: [{ type: "text", text: JSON.stringify(Object.keys(j).length ? j : a) }] }), { status: 200 });
    };
  }
  // ô trên tab Thông tin (giá trị người dùng nhìn thấy để lưu)
  const FORM = { cccd: "inpCCCD", nameVN: "inpNameVN", dob: "inpDOB", gender: "inpGender", issueDate: "inpIssueDate", expiryDate: "inpExpiryDate", origin: "inpOrigin", address: "inpAddress" };
  function gradeForm(p) {
    const f = {};
    for (const k of FIELDS) { const el = document.getElementById(FORM[k]); const got = el ? el.value : "";
      const st = !got ? "trong" : same(k, got, p[k]) ? "dung" : "sai"; f[k] = st; if (st === "sai") { f[k + "_got"] = got.slice(0, 60); f[k + "_want"] = p[k]; } }
    return f;
  }
  // 1 thẻ: chụp mặt trước rồi mặt sau, như người dùng
  async function runCard(kind, seed) {
    resetSides(); if (typeof clearForm === "function") clearForm(true); await sleep(20);   // mỗi thẻ bắt đầu từ biểu mẫu trống

    const { p, F, B, other } = photos(kind, seed);
    const box = document.getElementById("ocrResult");
    let tShow = 0, tField = 0, tGood = 0; const t0 = performance.now(); const c0 = AIC.calls;
    const poll = setInterval(() => {
      if (!tField && document.getElementById("inpCCCD").value || !tField && document.getElementById("inpNameVN").value) tField = performance.now() - t0;
      if (!tGood && Object.entries(FORM).some(([k, id]) => { const v = document.getElementById(id).value; return k !== "gender" && v && same(k, v, p[k]); })) tGood = performance.now() - t0;   // ô ĐÚNG đầu tiên
    }, 10);
    const ob = new MutationObserver(() => { if (!tShow && /(?<!\d)\d{12}(?!\d)/.test(box.textContent || "")) tShow = performance.now() - t0; });
    ob.observe(box, { childList: true, subtree: true, characterData: true });
    let err = "";
    try {
      aiCur = { t: p, side: "front" };
      await ingestSideCanvas("front", F, "f.jpg");
      if (!tShow && /(?<!\d)\d{12}(?!\d)/.test(box.textContent || "")) tShow = performance.now() - t0;
      aiCur = { t: other || p, side: "back" };
      await ingestSideCanvas("back", B, "b.jpg");
      await idle(60000);
    } catch (e) { err = String(e && e.message || e); }
    const tDone = performance.now() - t0; ob.disconnect(); clearInterval(poll);
    // bản cũ không tự điền: người dùng phải bấm "Kiểm tra & bổ sung rồi lưu" -> mô phỏng 1 lần bấm đó
    let tap = 0;
    if (!tField && typeof useOcrResult === "function" && ocrMerged && !(typeof autoFillFromScan === "function")) { await useOcrResult(false); tap = 1; }
    const row = { kind, seed, tShow: Math.round(tShow), tField: Math.round(tField), tGood: Math.round(tGood), tDone: Math.round(tDone), err, f: grade(p, kind), form: gradeForm(other ? p : p), tap, aiCalls: AIC.calls - c0,
      confirm: !!document.querySelector("#ocrResult [data-confirm]") };
    if (typeof showTab === "function") showTab("scan");
    if (other) {
      // ghép nhầm 2 người: được tính là CHẶN khi app báo "không cùng một thẻ" hoặc không đưa ra hồ sơ ghép
      row.blocked = mismatchShown() || !ocrMerged;
      row.mixed = !!(ocrMerged && ocrMerged.cccd && !mismatchShown());
      row.saveBlocked = !document.querySelector("#ocrResult .ocr-actions .btn-primary:not([disabled])");
    }
    return row;
  }
  // đổi thẻ khi đang đọc: bắt đầu đọc thẻ A, giữa chừng bấm "Thẻ mới" rồi chụp thẻ B
  async function runSwitch(seed) {
    resetSides(); await sleep(20);
    const a = photos("khong_qr", seed), b = photos("khong_qr", seed + 1);
    let err = "";
    window.onerror = (m) => { err = String(m); };
    const pA = ingestSideCanvas("front", a.F, "a.jpg").catch(e => { err = String(e && e.message || e); });
    await sleep(350); resetSides();
    try { await ingestSideCanvas("front", b.F, "b.jpg"); await ingestSideCanvas("back", b.B, "b2.jpg"); } catch (e) { err = String(e && e.message || e); }
    await pA; await idle(60000); await sleep(200);
    const m = ocrMerged || {};
    const leakedA = !!(m.cccd && m.cccd === a.p.cccd) || !!(m.nameVN && same("nameVN", m.nameVN, a.p.nameVN));
    return { kind: "doi_the", seed, err, leakedA, gotB: !!(m.cccd && m.cccd === b.p.cccd), f: grade(b.p, "doi_the") };
  }
  // sửa tay khi app còn đọc nền: người dùng gõ Quê quán trước khi app đọc xong -> app không được ghi đè
  async function runEdit(seed) {
    resetSides(); await sleep(20);
    const { F } = photos("qr_ro", seed);
    await ingestSideCanvas("front", F, "f.jpg");
    if (typeof useOcrResult === "function" && ocrMerged) await useOcrResult(false);
    const inp = document.getElementById("inpOrigin"); const typed = "Xã Thử Nghiệm, Tỉnh Giả";
    if (inp) { inp.value = typed; inp.dispatchEvent(new Event("input", { bubbles: true })); }
    await idle(60000); await sleep(200);
    const kept = inp ? inp.value === typed : false;
    if (typeof showTab === "function") showTab("scan");
    return { kind: "sua_tay", seed, kept };
  }
  const stats = (a) => { const s = a.filter(x => x > 0).sort((x, y) => x - y); if (!s.length) return { n: 0 }; const q = (f) => s[Math.min(s.length - 1, Math.ceil(f * s.length) - 1)];
    return { n: s.length, median: q(0.5), p95: q(0.95), min: s[0], max: s[s.length - 1] }; };
  function summarize(rows) {
    const by = {};
    for (const r of rows) {
      const b = by[r.kind] = by[r.kind] || { n: 0, perfect: 0, saiTuDien: 0, saiXanh: 0, canKiemTra: 0, truong: {}, tShow: [], tDone: [], loi: 0 };
      b.n++; if (r.err) b.loi++; if (r.confirm) b.canXacNhan = (b.canXacNhan || 0) + 1;
      if (r.tShow !== undefined) { b.tShow.push(r.tShow); b.tDone.push(r.tDone); }
      if (!r.f) continue;
      let ok = true;
      for (const k of FIELDS) {
        const st = r.f[k]; if (!st) continue;
        const t = b.truong[k] = b.truong[k] || { dung: 0, dung_vang: 0, SAI_XANH: 0, sai_vang: 0, trong: 0 }; t[st]++;
        if (st !== "dung" && st !== "dung_vang") ok = false;   // khớp hoàn toàn = mọi ô đúng giá trị
        if (st === "SAI_XANH" || st === "sai_vang") b.saiTuDien++;   // ô điền sẵn giá trị SAI
        if (st === "SAI_XANH") b.saiXanh++;                           // ...mà app còn báo xanh (nguy hiểm nhất)
        if (st !== "dung" && st !== "SAI_XANH") b.canKiemTra++;     // ô app bắt người dùng xem lại (vàng / trống)
      }
      if (ok) b.perfect++;
      if (r.blocked !== undefined) { b.chan = (b.chan || 0) + (r.blocked ? 1 : 0); b.ghepLan = (b.ghepLan || 0) + (r.mixed ? 1 : 0); b.chanLuu = (b.chanLuu || 0) + (r.saveBlocked ? 1 : 0); }
      if (r.leakedA !== undefined) { b.roRiThe = (b.roRiThe || 0) + (r.leakedA ? 1 : 0); b.dungTheMoi = (b.dungTheMoi || 0) + (r.gotB ? 1 : 0); }
    }
    for (const r of rows) { const b = by[r.kind]; if (!b || !r.form) continue; b.tField = b.tField || []; if (r.tField) b.tField.push(r.tField); b.tap = (b.tap || 0) + (r.tap || 0);
      b.tGood = b.tGood || []; if (r.tGood) b.tGood.push(r.tGood); b.aiCalls = (b.aiCalls || 0) + (r.aiCalls || 0);
      const fm = b.form = b.form || { dung: 0, sai: 0, trong: 0, sua: 0 }; for (const k of FIELDS) { const st = r.form[k]; if (!st) continue; fm[st]++; if (st !== "dung") fm.sua++; } }
    for (const b of Object.values(by)) { b.tShow = stats(b.tShow); b.tDone = stats(b.tDone); b.tField = stats(b.tField || []); b.tGood = stats(b.tGood || []); }
    return by;
  }
  window.flowBench = async function (opts) {
    opts = opts || {}; if (opts.ai === "mock") aiMockOn(); const n = opts.n || 5, kinds = opts.kinds || ["qr_ro", "qr_hong", "khong_qr", "nghieng", "mo", "loa", "toi", "anh_trung", "ghep_nham", "ghep_nham_qr"];
    const rows = [];
    for (const kind of kinds) for (let i = 0; i < n; i++) rows.push(await runCard(kind, 12000 + i * 13));
    for (let i = 0; i < (opts.nSwitch || 3); i++) rows.push(await runSwitch(15000 + i * 17));
    for (let i = 0; i < (opts.nEdit || 3); i++) rows.push(await runEdit(16000 + i * 19));
    const sw = rows.filter(r => r.kind === "doi_the"), ed = rows.filter(r => r.kind === "sua_tay");
    return { rows, by: summarize(rows.filter(r => r.f && r.kind !== "doi_the")), doiThe: { n: sw.length, loi: sw.filter(r => r.err).length, roRiTheCu: sw.filter(r => r.leakedA).length, dungTheMoi: sw.filter(r => r.gotB).length },
      suaTay: { n: ed.length, giuNguyen: ed.filter(r => r.kept).length } };
  };
  // 1 thẻ lần đầu sau khi mở app (đo riêng lần đầu)
  window.flowBenchFirst = async function (kind, seed) { const r = await runCard(kind, seed); return r; };
  // lô nhiều hồ sơ liên tiếp trong 1 phiên (độ ổn định + thời gian về sau)
  window.flowBenchBatch = async function (n, kind) { const rows = []; for (let i = 0; i < n; i++) rows.push(await runCard(kind || "khong_qr", 20000 + i * 11)); return { rows, by: summarize(rows) }; };
})();
