// ĐO BẢN A4 TRÊN TỆP PDF (thẻ giả có vạch mốc, biết chính xác vị trí thật) — chạy trong trang app, sau a4-bench.js
// Mỗi bài: tạo ảnh chụp mặt trước + mặt sau giả, chạy đúng dây chuyền của app (tìm thẻ -> nắn -> dàn trang -> PDF),
// trả PDF (base64) để bộ chạy Python vẽ lại ở 600 dpi và đo bằng thước mm.
(function () {
  const A = window.__a4b; if (!A) throw new Error("cần nạp a4-bench.js trước");
  const { photo, rng, cardFace, CW, CH } = A;
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const REC = { id: "bench", cccd: "064195012345", nameVN: "Nguyễn Thị Hồng Nhung", dob: "19950815", gender: "Nữ", issueDate: "20210720", expiryDate: "20350815",
    address: "Thôn 3, Xã Sơn Lang, Huyện Kbang, Gia Lai", origin: "Xã Đông, Kbang, Gia Lai", cardType: "CĂN CƯỚC CÔNG DÂN", placeOfIssue: "Cục CS QLHC về TTXH" };
  const QRTXT = "064195012345||Nguyễn Thị Hồng Nhung|15081995|Nữ|Thôn 3, Xã Sơn Lang, Huyện Kbang, Gia Lai|20072021";
  function faceQR(seed) {   // mặt trước có mã QR thật (để thử đọc lại QR trên bản A4)
    const f = cardFace(rng(seed), false), x = f.getContext("2d"), q = Math.round(CH * 0.3);
    x.fillStyle = "#fff"; x.fillRect(CW - q - 34, 22, q + 12, q + 12); QREnc.draw(x, QRTXT, CW - q - 28, 28, q);
    x.fillStyle = "#000"; x.fillRect(150, 28.5, 470, 3); x.fillRect(CW - 31.5, 210, 3, 160);   // vẽ lại vạch mốc bị mã QR che
    return f;
  }
  // các bài thử: [tên, hàm tạo thông số theo số ngẫu nhiên r]
  const KINDS = {
    thang:     (r) => ({ bg: "#6b5a4e", size: 0.62, rot: (r() - 0.5) * 4, persp: 0, dx: 0, dy: 0 }),
    xien:      (r) => ({ bg: "#9aa3ab", size: 0.58, rot: (r() - 0.5) * 16, persp: 0.06 + r() * 0.04, dx: (r() - 0.5) * 0.1, dy: 0 }),
    xoay90:    (r) => ({ bg: "#3d5a80", W: 1500, H: 2000, size: 0.95, rot: 90 + (r() - 0.5) * 8, persp: 0.02, dx: 0, dy: 0 }),
    xoay180:   (r) => ({ bg: "wood", size: 0.6, rot: 180 + (r() - 0.5) * 8, persp: 0.02, dx: 0, dy: 0 }),
    nen_sang:  (r) => ({ bg: "#f2f1ec", size: 0.6, rot: (r() - 0.5) * 10, persp: 0.02, dx: 0, dy: 0 }),
    nen_toi:   (r) => ({ bg: "#2b2b2b", size: 0.6, rot: (r() - 0.5) * 10, persp: 0.02, dx: 0, dy: 0, bright: 0.8 }),
    bong:      (r) => ({ bg: "#d8cfc0", size: 0.58, rot: (r() - 0.5) * 8, persp: 0.02, dx: -0.03, dy: -0.03, shadow: true }),
    loa:       (r) => ({ bg: "#6b5a4e", size: 0.6, rot: (r() - 0.5) * 8, persp: 0.02, dx: 0, dy: 0, glare: true }),
    thieu_goc: (r) => ({ bg: "#2b2b2b", size: 0.62, rot: (r() - 0.5) * 6, persp: 0.02, dx: 0, dy: 0, finger: true }),
    sat_mep:   (r) => ({ bg: "#9aa3ab", size: 0.86, rot: (r() - 0.5) * 2, persp: 0, dx: 0.06, dy: 0.02 })
  };
  function shot(kind, seed, back, qr) {
    const r = rng(seed * 13 + (back ? 7 : 1));
    const sc = Object.assign({ seed, bright: 1, noise: 6, blur: 0, back }, KINDS[kind](r));
    const face = back ? cardFace(rng(seed), true) : qr ? faceQR(seed) : cardFace(rng(seed), false);
    const P = photo(sc, face), x = P.img.getContext("2d");
    if (sc.glare) { const gx = P.img.width * (0.4 + r() * 0.2), gy = P.img.height * (0.4 + r() * 0.2), g = x.createRadialGradient(gx, gy, 10, gx, gy, P.img.width * 0.1);
      g.addColorStop(0, "rgba(255,255,255,0.95)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, P.img.width, P.img.height); }
    if (sc.finger) {   // ngón tay che 1 góc thẻ
      const W = P.img.width, H = P.img.height, cwp = W * sc.size, chp = cwp / 1.5852;
      const ang = sc.rot * Math.PI / 180, cx = W / 2 + cwp / 2 * Math.cos(ang) - chp / 2 * Math.sin(ang), cy = H / 2 + cwp / 2 * Math.sin(ang) + chp / 2 * Math.cos(ang);
      x.fillStyle = "#c99a7a"; x.beginPath(); x.ellipse(cx + cwp * 0.03, cy + chp * 0.1, cwp * 0.07, chp * 0.22, -0.5, 0, 7); x.fill();
    }
    return { img: P.img, face };
  }
  async function decodeQR(c) { try { if (typeof qrRobust === "function") return qrRobust(c, c.width, c.height, 400) || ""; } catch (e) {} return ""; }
  // dựng A4 bằng đúng hàm của app: nếu có hàm mới (a4Pipeline) thì dùng, không thì theo dây chuyền cũ
  async function makeSheet(Fimg, Bimg) {
    if (typeof a4Pipeline === "function") return await a4Pipeline(Fimg, Bimg, REC, true);
    const f = a4CardImage(a4Prep(Fimg)), b = Bimg ? a4CardImage(a4Prep(Bimg)) : null;
    return { sheet: buildA4Sheet(f, b, REC, true), front: f, back: b };
  }
  function layoutMM() {
    if (typeof a4Layout === "function") return a4Layout();
    const X1 = Math.round((A4W - 2 * CARD_W - Math.round(6 * MM)) / 2), CY = Math.round(55 * MM);
    return { design: { front: { x: 16.4, y: 55, w: 85.6, h: 54 }, back: { x: 108, y: 55, w: 85.6, h: 54 } }, dpi: A4DPI,
      px: { front: { x: X1 / MM, y: CY / MM, w: CARD_W / MM, h: CARD_H / MM }, back: { x: (X1 + CARD_W + Math.round(6 * MM)) / MM, y: CY / MM, w: CARD_W / MM, h: CARD_H / MM } } };
  }
  const b64 = (u8) => { let s = ""; for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000)); return btoa(s); };
  window.__a4shot = shot;
  window.a4PdfBench = async function (opts) {
    opts = opts || {}; const n = opts.n || 3, kinds = opts.kinds || Object.keys(KINDS), out = [];
    for (const kind of kinds) for (let i = 0; i < n; i++) {
      const seed = 9100 + i * 31, qr = i === 0;   // mỗi bài: thẻ đầu có QR thật
      const F = shot(kind, seed, false, qr), B = shot(kind, seed + 1, true, false);
      await sleep(0);
      const t0 = performance.now(); let res, err = "";
      try { res = await makeSheet(F.img, B.img); } catch (e) { err = String(e && e.message || e); }
      const tSheet = performance.now() - t0;
      if (!res || !res.sheet) { out.push({ kind, seed, err: err || "không tạo được" }); continue; }
      const t1 = performance.now(); const blob = await canvasToBlob(res.sheet, 0.9); const pdf = await pdfFromJpegs([blob]); const tPdf = performance.now() - t1;
      let qrBack = null;
      if (qr) {
        const L = layoutMM(), fr = L.design.front, MMx = res.sheet.width / 210, c = document.createElement("canvas");
        c.width = Math.round(fr.w * MMx); c.height = Math.round(fr.h * MMx); c.getContext("2d").drawImage(res.sheet, fr.x * MMx, fr.y * MMx, c.width, c.height, 0, 0, c.width, c.height);
        const v = await decodeQR(c); qrBack = { ok: v === QRTXT, got: String(v).slice(0, 30) };
      }
      const flags = res.flags || null;
      out.push({ kind, seed, tSheet: Math.round(tSheet), tPdf: Math.round(tPdf), sheetPx: [res.sheet.width, res.sheet.height],
        cardPx: res.front ? [res.front.width, res.front.height] : null, found: [!!(res.front && res.front._rect), !!(res.back && res.back._rect)], flags, qrBack,
        pdf: opts.noPdf ? "" : b64(new Uint8Array(await pdf.arrayBuffer())) });
    }
    return { layout: layoutMM(), rows: out };
  };
  // xuất PDF cả lô: n hồ sơ, đo thời gian từ bấm xuất đến khi có PDF
  window.a4PdfBatch = async function (n) {
    const blobs = [];
    for (let i = 0; i < n; i++) { const F = shot("thang", 9500 + i, false, false), B = shot("thang", 9600 + i, true, false); const r = await makeSheet(F.img, B.img); blobs.push(await canvasToBlob(r.sheet, 0.86)); }
    const t0 = performance.now(); const pdf = await pdfFromJpegs(blobs); return { n, ms: Math.round(performance.now() - t0), bytes: pdf.size };
  };
  // ảnh chụp tờ giấy có CẢ 2 mặt thẻ (như bản phô tô màu) -> app có tách được 2 thẻ không
  window.__a4two = (seed) => { const W = 1600, H = 2200, c = document.createElement("canvas"); c.width = W; c.height = H; const x = c.getContext("2d");
    x.fillStyle = "#3a3a3a"; x.fillRect(0, 0, W, H); x.fillStyle = "#f7f6f2"; x.save(); x.translate(W / 2, H / 2); x.rotate(0.03); x.fillRect(-640, -900, 1280, 1800); x.restore();
    const f = cardFace(rng(seed), false), b = cardFace(rng(seed + 1), true); x.save(); x.translate(W / 2, H / 2); x.rotate(0.03); x.drawImage(f, -428, -560, 856, 540); x.drawImage(b, -428, 60, 856, 540); x.restore(); return c; };
  window.a4TwoOnOne = async function (seed) {
    const W = 1600, H = 2200, c = document.createElement("canvas"); c.width = W; c.height = H; const x = c.getContext("2d");
    x.fillStyle = "#3a3a3a"; x.fillRect(0, 0, W, H); x.fillStyle = "#f7f6f2"; x.save(); x.translate(W / 2, H / 2); x.rotate(0.03); x.fillRect(-640, -900, 1280, 1800); x.restore();
    const r = rng(seed), f = cardFace(rng(seed), false), b = cardFace(rng(seed + 1), true);
    x.save(); x.translate(W / 2, H / 2); x.rotate(0.03); x.drawImage(f, -428, -560, 856, 540); x.drawImage(b, -428, 60, 856, 540); x.restore();
    let res; const t0 = performance.now();
    try { res = await makeSheet(c, null); } catch (e) { return { err: String(e) }; }
    return { ms: Math.round(performance.now() - t0), split: !!(res && res.split), found: res ? [!!(res.front && res.front._rect), !!(res.back && res.back._rect)] : null,
      pdf: res && res.sheet ? b64(new Uint8Array(await (await pdfFromJpegs([await canvasToBlob(res.sheet, 0.9)])).arrayBuffer())) : "" };
  };
})();
