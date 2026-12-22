/* Bộ đo cắt thẻ cho bản A4: ảnh chụp thẻ giả, biết chính xác 4 góc thật.
   Đo độ lệch (mm) từng cạnh của khung cắt so với mép thẻ thật:
   dương = lẹm nền vào bản A4, âm = cắt mất mép thẻ. Dữ liệu thẻ là dữ liệu giả. */
(function () {
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const CW = 856, CH = 540;   // 10 px = 1 mm
  function cardFace(r, back) {
    const c = document.createElement("canvas"); c.width = CW; c.height = CH; const x = c.getContext("2d");
    const g = x.createLinearGradient(0, 0, CW, CH);
    if (back) { g.addColorStop(0, "#dfe9f1"); g.addColorStop(1, "#c9d9e6"); } else { g.addColorStop(0, "#f3efe0"); g.addColorStop(0.5, "#e9f1f4"); g.addColorStop(1, "#dfeadf"); }
    x.fillStyle = g; x.fillRect(0, 0, CW, CH);
    x.globalAlpha = 0.25; for (let i = 0; i < 40; i++) { x.strokeStyle = i % 2 ? "#7fb0c9" : "#d6b46a"; x.beginPath(); x.arc(CW * 0.5, CH * 1.4, 300 + i * 14, 0, 7); x.stroke(); } x.globalAlpha = 1;
    if (!back) {
      x.fillStyle = "#c41e3a"; x.beginPath(); x.arc(80, 75, 42, 0, 7); x.fill();
      x.fillStyle = "#1d2f5a"; x.font = "bold 30px Arial"; x.fillText("CĂN CƯỚC", 330, 70);
      x.fillStyle = "#b9c4cc"; x.fillRect(40, 170, 190, 250);
      x.fillStyle = "#222"; x.font = "22px Arial";
      ["Số định danh: 064195012345", "Họ tên: NGUYỄN THỊ HỒNG NHUNG", "Ngày sinh: 15/08/1995   Giới tính: Nữ", "Quốc tịch: Việt Nam"].forEach((t, i) => x.fillText(t, 260, 200 + i * 44));
    } else {
      x.fillStyle = "#333"; x.fillRect(60, 60, 150, 110);
      x.font = "20px Arial"; ["Nơi cư trú: Thôn 3, Xã Sơn Lang, Kbang, Gia Lai", "Ngày cấp: 20/07/2024"].forEach((t, i) => x.fillText(t, 240, 100 + i * 40));
      x.font = "bold 40px monospace"; ["IDVNM0950123456064195012345<<1", "9508151F3508151VNM<<<<<<<<<<<6", "NGUYEN<<THI<HONG<NHUNG<<<<<<<<"].forEach((t, i) => x.fillText(t, 30, 420 + i * 44, 796));   // MRZ thật chạy gần hết bề ngang thẻ
    }
    // vạch mốc mảnh (0,3 mm) cách mép trên / trái / phải đúng 3 mm (+ mép dưới ở mặt trước): để đo trên PDF
    // độ nghiêng còn lại và độ lệch nội dung so với khung thẻ in ra
    x.fillStyle = "#000"; x.fillRect(150, 28.5, 470, 3); x.fillRect(28.5, 210, 3, 160); x.fillRect(CW - 31.5, 210, 3, 160);
    if (!back) x.fillRect(150, CH - 31.5, 470, 3);
    return c;
  }
  function solveH(src, dst) {   // H: src -> dst
    const A = [], b = [];
    for (let i = 0; i < 4; i++) { const [x, y] = src[i], [u, v] = dst[i]; A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u); A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v); }
    for (let i = 0; i < 8; i++) {
      let p = i; for (let j = i + 1; j < 8; j++) if (Math.abs(A[j][i]) > Math.abs(A[p][i])) p = j;
      [A[i], A[p]] = [A[p], A[i]]; [b[i], b[p]] = [b[p], b[i]];
      for (let j = i + 1; j < 8; j++) { const f = A[j][i] / A[i][i]; for (let k = i; k < 8; k++) A[j][k] -= f * A[i][k]; b[j] -= f * b[i]; }
    }
    const h = new Array(8); for (let i = 7; i >= 0; i--) { let s = b[i]; for (let k = i + 1; k < 8; k++) s -= A[i][k] * h[k]; h[i] = s / A[i][i]; }
    return h;
  }
  const ap = (h, x, y) => { const z = h[6] * x + h[7] * y + 1; return [(h[0] * x + h[1] * y + h[2]) / z, (h[3] * x + h[4] * y + h[5]) / z]; };
  const BGS = ["#6b5a4e", "#2b2b2b", "#f2f1ec", "#9aa3ab", "#3d5a80", "#d8cfc0", "wood"];
  function photo(sc, face) {
    const r = rng(sc.seed), W = sc.W || 2000, H = sc.H || 1500;
    const c = document.createElement("canvas"); c.width = W; c.height = H; const x = c.getContext("2d", { willReadFrequently: true });
    if (sc.bg === "fabric") {   // vải chăn hoa văn: nền kem, đường may vàng hình lục giác, hình thú nét nâu (giống ảnh thật)
      x.fillStyle = "#e9e3cc"; x.fillRect(0, 0, W, H);
      x.strokeStyle = "#d9c46a"; x.lineWidth = 3;
      for (let gy = -1; gy < H / 220 + 1; gy++) for (let gx = -1; gx < W / 250 + 1; gx++) { const ox = gx * 250 + (gy % 2) * 125, oy = gy * 220; x.beginPath();
        for (let k = 0; k < 7; k++) { const t = k * Math.PI / 3, X = ox + 140 * Math.cos(t), Y = oy + 140 * Math.sin(t); k ? x.lineTo(X, Y) : x.moveTo(X, Y); } x.stroke(); }
      x.strokeStyle = "#5a3a2a"; x.lineWidth = 7;
      for (let i = 0; i < 40; i++) { x.beginPath(); x.ellipse(r() * W, r() * H, 40 + r() * 90, 30 + r() * 70, r() * 3, 0, 5 + r()); x.stroke(); }
      x.fillStyle = "#4e3326"; for (let i = 0; i < 30; i++) { x.beginPath(); x.arc(r() * W, r() * H, 8 + r() * 18, 0, 7); x.fill(); }
      // nếp vải: mảng sáng / tối mềm
      for (let i = 0; i < 8; i++) { const g2 = x.createRadialGradient(r() * W, r() * H, 10, r() * W, r() * H, 600); g2.addColorStop(0, "rgba(255,255,255,.18)"); g2.addColorStop(1, "rgba(0,0,0,.10)"); x.fillStyle = g2; x.fillRect(0, 0, W, H); }
    } else if (sc.bg === "wood") { for (let y = 0; y < H; y += 6) { x.fillStyle = `hsl(28,35%,${30 + 8 * Math.sin(y / 37) + r() * 6}%)`; x.fillRect(0, y, W, 6); } }
    else { x.fillStyle = sc.bg; x.fillRect(0, 0, W, H); }
    const cw = W * sc.size, ch = cw / 1.5852, cx = W / 2 + sc.dx * W, cy = H / 2 + sc.dy * H, a = sc.rot * Math.PI / 180;
    const base = [[-cw / 2, -ch / 2], [cw / 2, -ch / 2], [cw / 2, ch / 2], [-cw / 2, ch / 2]].map(([px, py], i) => {
      const k = 1 + sc.persp * (i < 2 ? -1 : 1);   // phối cảnh: cạnh trên ngắn hơn
      return [cx + (px * k) * Math.cos(a) - py * Math.sin(a), cy + (px * k) * Math.sin(a) + py * Math.cos(a)];
    });
    if (sc.shadow) {   // bóng đổ mềm lệch xuống - phải
      x.save(); x.filter = `blur(${Math.round(cw * 0.02)}px)`; x.fillStyle = "rgba(0,0,0,0.55)"; x.beginPath();
      base.forEach(([px, py], i) => { const X = px + cw * 0.03, Y = py + cw * 0.035; i ? x.lineTo(X, Y) : x.moveTo(X, Y); }); x.closePath(); x.fill(); x.restore();
    }
    const bg = x.getImageData(0, 0, W, H), D = bg.data;
    const Hi = solveH(base, [[0, 0], [CW, 0], [CW, CH], [0, CH]]);
    const F = face.getContext("2d").getImageData(0, 0, CW, CH).data, R = 31.8;
    const xs = base.map(p => p[0]), ys = base.map(p => p[1]);
    for (let y = Math.max(0, Math.floor(Math.min(...ys)) - 2); y < Math.min(H, Math.ceil(Math.max(...ys)) + 2); y++)
      for (let X = Math.max(0, Math.floor(Math.min(...xs)) - 2); X < Math.min(W, Math.ceil(Math.max(...xs)) + 2); X++) {
        let cov = 0; const [u0, v0] = ap(Hi, X + 0.5, y + 0.5);
        for (const [ox, oy] of [[-0.25, -0.25], [0.25, -0.25], [-0.25, 0.25], [0.25, 0.25]]) {   // khử răng cưa mép
          const [u, v] = ap(Hi, X + 0.5 + ox, y + 0.5 + oy);
          if (u < 0 || v < 0 || u >= CW || v >= CH) continue;
          const qx = Math.min(u, CW - u), qy = Math.min(v, CH - v);
          if (qx < R && qy < R && Math.hypot(R - qx, R - qy) > R) continue;   // góc bo tròn 3,18 mm
          cov++;
        }
        if (!cov) continue;
        const ui = Math.min(CW - 1, Math.max(0, u0 | 0)), vi = Math.min(CH - 1, Math.max(0, v0 | 0)), fi = (vi * CW + ui) * 4, o = (y * W + X) * 4, k = cov / 4;
        for (let j = 0; j < 3; j++) D[o + j] = D[o + j] * (1 - k) + F[fi + j] * k;
      }
    for (let i = 0; i < D.length; i += 4) for (let j = 0; j < 3; j++) { const v = D[i + j] * sc.bright + (r() - 0.5) * sc.noise; D[i + j] = v < 0 ? 0 : v > 255 ? 255 : v; }
    x.putImageData(bg, 0, 0);
    if (sc.blur) { const t = document.createElement("canvas"); t.width = W; t.height = H; const tx = t.getContext("2d"); tx.filter = `blur(${sc.blur}px)`; tx.drawImage(c, 0, 0); x.drawImage(t, 0, 0); }
    return { img: c, Hi };
  }
  function scenarios(N) {
    const r = rng(777), out = [];
    for (let i = 0; i < N; i++) out.push({ seed: 5000 + i, bg: BGS[i % BGS.length], size: 0.45 + r() * 0.4, dx: (r() - 0.5) * 0.15, dy: (r() - 0.5) * 0.15,
      rot: (r() - 0.5) * 30, persp: r() * 0.06, bright: 0.75 + r() * 0.4, noise: r() * 18, blur: r() < 0.5 ? r() * 1.5 : 0, back: i % 2 === 1 });
    return out;
  }
  // ảnh chụp đứng, thẻ nằm dọc (xoay ~90°/270°) hoặc ngược 180° — như chụp thẻ đặt dọc trên bàn
  function scenariosRot(N) {
    const r = rng(4242), out = [];
    for (let i = 0; i < N; i++) {
      const kind = i % 3, portrait = kind < 2;
      out.push({ seed: 7000 + i, bg: BGS[i % BGS.length], W: portrait ? 1500 : 2000, H: portrait ? 2000 : 1500,
        size: portrait ? 0.95 + r() * 0.3 : 0.5 + r() * 0.35, dx: (r() - 0.5) * 0.08, dy: (r() - 0.5) * 0.08,
        rot: (kind === 0 ? 90 : kind === 1 ? 270 : 180) + (r() - 0.5) * 16, persp: r() * 0.05, bright: 0.8 + r() * 0.35, noise: r() * 14, blur: r() < 0.4 ? r() * 1.2 : 0, back: i % 2 === 1 });
    }
    return out;
  }
  // ảnh thẻ đã cắt có nằm xuôi chiều không: so với mặt thẻ gốc ở 0° và 180°
  function uprightOK(card, face) {
    const w = 107, h = 68, g = (im, rot) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d");
      if (rot) { x.translate(w, h); x.rotate(Math.PI); } x.drawImage(im, 0, 0, w, h); const d = x.getImageData(0, 0, w, h).data, o = [];
      for (let i = 0; i < d.length; i += 4) o.push(d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11); return o; };
    const F = g(face, false), A = g(card, false), B = g(card, true), diff = (P) => P.reduce((s, v, i) => s + Math.abs(v - F[i]), 0);
    return diff(A) < diff(B);
  }
  // Khung cắt cuối cùng (sau thu vào kx/ky và cắt nền a4TrimBg), quy về mm trên thẻ thật.
  // Trả về [trên, phải, dưới, trái]: dương = lẹm nền, âm = mất mép thẻ.
  function sideErr(card, Hi, kx, ky) {
    const o = CardFind.order(card._quad.map(p => ({ x: p.x, y: p.y })));
    const c = o.reduce((a, p) => ({ x: a.x + p.x / 4, y: a.y + p.y / 4 }), { x: 0, y: 0 });
    const s = o.map(p => ({ x: c.x + (p.x - c.x) * kx, y: c.y + (p.y - c.y) * ky })).map(p => ap(Hi, p.x, p.y).map(v => v / 10));
    const top = -(s[0][1] + s[1][1]) / 2, bot = (s[2][1] + s[3][1]) / 2 - 54, lef = -(s[0][0] + s[3][0]) / 2, rig = (s[1][0] + s[2][0]) / 2 - 85.6;
    const w = (s[1][0] + s[2][0] - s[0][0] - s[3][0]) / 2, h = (s[2][1] + s[3][1] - s[0][1] - s[1][1]) / 2;
    const t = card._trim || [0, 0, 0, 0], OW = card.width, OH = card.height;
    return [top - t[0] / OH * h, rig - t[1] / OW * w, bot - t[2] / OH * h, lef - t[3] / OW * w];
  }
  // Bản A4 trên nền vải hoa văn (ảnh chụp đứng, thẻ nằm ngang hoặc xoay): đo cả dây chuyền tạo bản A4.
  // opts.ai: giả lập Claude chỉ 4 góc (đúng góc thật theo hướng đọc chữ, cộng sai số ngẫu nhiên ±aiErr phần nghìn)
  window.a4FabricBench = async function (N, opts) {
    opts = opts || {}; const r = rng(9090), rows = [];
    for (let i = 0; i < (N || 20); i++) {
      const portrait = i % 2 === 0, back = i % 4 >= 2, rot = [0, 90, 180, 270][i % 4 === 1 ? 1 : i % 4 === 3 ? 3 : 0] + (r() - 0.5) * 20;
      const sc = { seed: 9100 + i, bg: "fabric", W: portrait ? 1500 : 2000, H: portrait ? 2000 : 1500, size: 0.42 + r() * 0.3, dx: (r() - 0.5) * 0.1, dy: (r() - 0.5) * 0.1,
        rot, persp: r() * 0.04, bright: 0.85 + r() * 0.25, noise: r() * 10, blur: r() < 0.4 ? r() * 1.2 : 0, back };
      const face = cardFace(rng(sc.seed), back), P = photo(sc, face), side = back ? "back" : "front";
      const row = { seed: sc.seed, portrait, rot: Math.round(rot), side };
      try {
        const inv = (h) => { const m = [[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1]], [[a, b, c], [d, e, f], [g, hh, k]] = m;
          const A = e * k - f * hh, B = -(d * k - f * g), C = d * hh - e * g, det = a * A + b * B + c * C;
          const n = [A, -(b * k - c * hh), b * f - c * e, B, a * k - c * g, -(a * f - c * d), C, -(a * hh - b * g), a * e - b * d].map(v => v / det);
          return n.map(v => v / n[8]); };
        const Hc = inv(P.Hi), corners = [[0, 0], [CW, 0], [CW, CH], [0, CH]].map(([u, v]) => { const [X, Y] = ap(Hc, u, v); return { x: X, y: Y }; });
        if (opts.ai) {
          AIReader.cornersAvailable = async () => true; AIReader.settings.enabled = true; AIReader.provider = () => "claude"; localStorage.setItem("cccdAiConsent", "1");
          const rr = rng(sc.seed + 1), e = (opts.aiErr || 15) / 1000;
          AIReader.corners = async (cv) => { const sx = cv.width / P.img.width, sy = cv.height / P.img.height;
            const out = corners.map(p => ({ x: (p.x + (rr() - 0.5) * 2 * e * P.img.width) * sx, y: (p.y + (rr() - 0.5) * 2 * e * P.img.height) * sy })); out.side = side; return out; };
        }
        const card0 = a4MakeCard(a4Prep(P.img), side);
        let card = card0;
        if (opts.ai && (!card0 || !card0._rect)) card = await a4AiCard(P.img, side);
        row.local = !!(card0 && card0._rect); row.found = !!(card && card._rect); row.ai = !!(card && card._ai);
        if (row.found) {
          row.upright = uprightOK(card, face);
          // sai lệch góc (mm trên thẻ thật), không phụ thuộc thứ tự góc: mỗi góc thật so với góc khung gần nhất
          const m = card._quad.map(p => ap(P.Hi, p.x, p.y).map(v => v / 10));
          const d = [[0, 0], [85.6, 0], [85.6, 54], [0, 54]].map(([u, v]) => Math.min(...m.map(([X, Y]) => Math.hypot(X - u, Y - v))));
          row.err = d.map(v => +v.toFixed(2)); row.worst = +Math.max(...d).toFixed(2);
        }
      } catch (err) { row.error = String(err).slice(0, 160); }
      rows.push(row);
    }
    const ok = rows.filter(r => r.found), w = ok.map(r => r.worst).sort((a, b) => a - b);
    return { n: rows.length, local: rows.filter(r => r.local).length, found: ok.length, viaAI: ok.filter(r => r.ai).length, upright: ok.filter(r => r.upright).length,
      within1mm: ok.filter(r => r.worst <= 1).length, within2mm: ok.filter(r => r.worst <= 2).length, medianWorst: w[w.length >> 1], rows };
  };
  // cùng cảnh chuẩn: dây chuyền A4 trên máy (a4MakeCard) có còn nhận được thẻ không (kiểm tra không loại nhầm khung đúng)
  window.a4LocalFound = async function (N) {
    let found = 0, n = 0;
    for (const sc of scenarios(N || 42)) { const face = cardFace(rng(sc.seed), sc.back), P = photo(sc, face); n++;
      try { const c = a4MakeCard(a4Prep(P.img), sc.back ? "back" : "front"); if (c && c._rect) found++; } catch (e) {} }
    return { n, found };
  };
  window.a4Bench = async function (N, opts) {
    opts = opts || {}; const rows = [];
    for (const sc of (opts.rot === "flat" ? scenarios(N || 42) : opts.rot ? scenariosRot(N || 30) : scenarios(N || 42))) {
      const face = cardFace(rng(sc.seed), sc.back), P = photo(sc, face);
      if (opts.rot) {   // đo cả dây chuyền tạo ảnh A4: tìm thẻ + nắn + xoay xuôi
        let row = { seed: sc.seed, bg: sc.bg, rot: Math.round(sc.rot), back: sc.back, found: false };
        try { const card = a4Upright(a4CardImage(P.img), sc.back ? "back" : "front"); row.found = !!(card && card._rect); if (row.found) row.upright = uprightOK(card, face); } catch (err) { row.error = String(err).slice(0, 120); }
        rows.push(row); continue;
      }
      let row = { seed: sc.seed, bg: sc.bg, found: false };
      try {
        const d = CardFind.detectCard(P.img);
        if (d) {
          const card = a4CardFromQuad(P.img, d.pts);
          const e = sideErr(card, P.Hi, card._kx || opts.kx || 0.994, card._ky || opts.ky || 0.99);
          row = { seed: sc.seed, bg: sc.bg, found: true, err: e.map(v => +v.toFixed(2)), worst: +Math.max(...e.map(Math.abs)).toFixed(2) };
        }
      } catch (err) { row.error = String(err).slice(0, 120); }
      rows.push(row);
    }
    if (opts.rot) { const ok = rows.filter(r => r.found); return { n: rows.length, found: ok.length, upright: ok.filter(r => r.upright).length, rows }; }
    const ok = rows.filter(r => r.found), w = ok.map(r => r.worst).sort((a, b) => a - b);
    return { n: rows.length, found: ok.length, within05mm: ok.filter(r => r.worst <= 0.5).length, within1mm: ok.filter(r => r.worst <= 1).length,
      bgVisible: ok.filter(r => Math.max(...r.err) > 0.3).length, edgeCut: ok.filter(r => Math.min(...r.err) < -0.8).length,
      medianWorst: w[w.length >> 1], p90Worst: w[Math.floor(w.length * 0.9)], rows };
  };
  // ảnh chụp mặt trước có mã QR thật ở góc trên-phải (như CCCD gắn chip) — để đo tốc độ / độ nhạy dò QR khi chụp thẻ
  window.a4BenchQRPhoto = (i, text) => {
    const all = scenarios(60).concat(scenariosRot(30)), sc = Object.assign({}, all[i % all.length], { back: false });
    const face = cardFace(rng(sc.seed), false), x = face.getContext("2d"), q = Math.round(CH * 0.30);
    x.fillStyle = "#fff"; x.fillRect(CW - q - 34, 22, q + 12, q + 12);
    QREnc.draw(x, text, CW - q - 28, 28, q);
    return photo(sc, face).img;
  };
  window.__a4b = { photo, rng, BGS, CW, CH, cardFace, solveH, ap };   // dùng lại cho bộ đo độ chính xác
  window.a4BenchPhoto = (i) => { const sc = scenarios(i + 1)[i]; return photo(sc, cardFace(rng(sc.seed), sc.back)).img; };
})();
