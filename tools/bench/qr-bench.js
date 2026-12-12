/* Bộ đo đọc QR CCCD: tạo khung hình camera giả (1920x1080) có QR bị nghiêng, mờ,
   nhỏ, lóa, nhiễu, nén JPEG… rồi chạy đúng hàm đọc khung của app (QCam._readFrame).
   Dữ liệu thẻ là dữ liệu giả. */
(function () {
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Huỳnh", "Võ", "Đặng", "Bùi"], DEM = ["Văn", "Thị", "Hữu", "Ngọc", "Minh", "Thị Thu"], TEN = ["An", "Hồng Nhung", "Dũng", "Hạnh", "Phước", "Tuấn Anh", "Yến"];
  const XA = ["Xã Đak Rong, Huyện Kbang, Gia Lai", "Thôn 3, Xã Sơn Lang, Huyện Kbang, Gia Lai", "Tổ 5, Thị trấn Kbang, Huyện Kbang, Tỉnh Gia Lai", "Làng Lơ Pang, Xã Kông Lơng Khơng, Huyện Kbang, Gia Lai"];
  function card(r) {
    const nam = r() < 0.5, y = 1950 + Math.floor(r() * 55), cent = y >= 2000 ? (nam ? 2 : 3) : (nam ? 0 : 1);
    const id = "064" + cent + String(y % 100).padStart(2, "0") + String(Math.floor(r() * 1e6)).padStart(6, "0");
    const d = String(1 + Math.floor(r() * 28)).padStart(2, "0"), m = String(1 + Math.floor(r() * 12)).padStart(2, "0");
    const name = `${HO[Math.floor(r() * HO.length)]} ${nam ? "Văn" : DEM[1 + Math.floor(r() * 5)]} ${TEN[Math.floor(r() * TEN.length)]}`;
    const old = r() < 0.6 ? String(230000000 + Math.floor(r() * 9e6)) : "";
    return { text: `${id}|${old}|${name}|${d}${m}${y}|${nam ? "Nam" : "Nữ"}|${XA[Math.floor(r() * XA.length)]}|${String(1 + Math.floor(r() * 28)).padStart(2, "0")}0${1 + Math.floor(r() * 9)}2021`, id };
  }
  async function frame(sc, text) {
    const r = rng(sc.seed), W = sc.W || 1920, H = sc.H || 1080;
    const q = document.createElement("canvas"), n = QREnc.encode(text).size + 8, S = Math.round(n * sc.mod);
    q.width = q.height = S; QREnc.draw(q.getContext("2d"), text, 0, 0, S);
    const c = document.createElement("canvas"); c.width = W; c.height = H; const x = c.getContext("2d");
    // nền bàn + thẻ
    x.fillStyle = "#6b5a4e"; x.fillRect(0, 0, W, H);
    x.save(); x.translate(W / 2 + sc.dx * W, H / 2 + sc.dy * H); x.rotate(sc.rot * Math.PI / 180); x.transform(1, sc.shear, sc.shear * 0.6, 1 - Math.abs(sc.shear), 0, 0);
    // người dùng đưa mã QR vào khung ngắm ở giữa màn hình: gốc toạ độ = tâm mã QR
    const cw = Math.max(S * 3.2, 600), ch = cw * 0.63, qx = -S / 2, qy = -S / 2;
    x.fillStyle = "#e9ecef"; x.fillRect(qx + S + cw * 0.06 - cw, qy - ch * 0.08, cw, ch);   // QR nằm ở góc trên phải mặt trước thẻ
    x.drawImage(q, qx, qy);
    x.restore();
    let img = x.getImageData(0, 0, W, H), d = img.data;
    for (let i = 0; i < d.length; i += 4) {
      const px = (i / 4) % W, py = Math.floor(i / 4 / W);
      const glare = sc.glare ? sc.glare * Math.max(0, 1 - Math.hypot(px - W * 0.55, py - H * 0.4) / (W * 0.22)) : 0;
      for (let k = 0; k < 3; k++) {
        let v = d[i + k] * sc.contrast + (1 - sc.contrast) * 128;
        v = v * sc.bright + glare * 255 + (r() - 0.5) * sc.noise * 2;
        d[i + k] = v < 0 ? 0 : v > 255 ? 255 : v;
      }
    }
    x.putImageData(img, 0, 0);
    if (sc.blur) { const t = document.createElement("canvas"); t.width = W; t.height = H; const tx = t.getContext("2d"); tx.filter = `blur(${sc.blur}px)`; tx.drawImage(c, 0, 0); x.clearRect(0, 0, W, H); x.drawImage(t, 0, 0); }
    const url = c.toDataURL("image/jpeg", sc.jpeg);
    const im = new Image(); im.src = url; await im.decode();
    const f = document.createElement("canvas"); f.width = W; f.height = H; f.getContext("2d").drawImage(im, 0, 0);
    f.videoWidth = W; f.videoHeight = H; f._dz = 1;
    return f;
  }
  function scenarios(N) {
    const r = rng(12345), out = [];
    for (let i = 0; i < N; i++) {
      const hard = i % 3;
      out.push({
        seed: 1000 + i,
        mod: [1.6, 2, 2.5, 3, 4, 6, 9][Math.floor(r() * 7)],            // điểm ảnh / ô QR: nhỏ = cầm xa
        rot: (r() - 0.5) * (hard ? 70 : 20), shear: (r() - 0.5) * (hard ? 0.3 : 0.1),
        dx: (r() - 0.5) * 0.12, dy: (r() - 0.5) * 0.12,
        contrast: hard === 2 ? 0.35 + r() * 0.3 : 0.7 + r() * 0.3, bright: 0.55 + r() * 0.6,
        noise: r() * (hard ? 40 : 15), blur: r() < 0.5 ? r() * (hard ? 2.2 : 1) : 0,
        glare: r() < 0.25 ? 0.3 + r() * 0.5 : 0, jpeg: 0.55 + r() * 0.35
      });
    }
    return out;
  }
  window.__benchFrames = async (N, W, H, mods) => { const out = []; for (const sc of scenarios(N)) { if (W) { sc.W = W; sc.H = H; } if (mods) sc.mod = mods[sc.seed % mods.length]; const cd = card(rng(sc.seed)); out.push({ f: await frame(sc, cd.text), text: cd.text, mod: sc.mod }); } return out; };
  window.qrBench = async function (N, maxFrames, W, H, mods) {
    N = N || 120; maxFrames = maxFrames || 8;
    const res = { n: 0, ok: 0, wrong: 0, framesSum: 0, msSum: 0, msAll: 0, fail: [], byMod: {} };
    for (const sc of scenarios(N)) {
      if (W) { sc.W = W; sc.H = H; }
      if (mods) sc.mod = mods[sc.seed % mods.length];
      const cd = card(rng(sc.seed)), f = await frame(sc, cd.text);
      let got = "", t0 = performance.now(), k = 0, spent = 0;
      for (; k < maxFrames && !got; k++) got = QCam._readFrame(f) || "";
      spent = performance.now() - t0;
      res.n++; res.msAll += spent;
      const bm = res.byMod[sc.mod] = res.byMod[sc.mod] || [0, 0]; bm[1]++;
      if (got === cd.text) { res.ok++; bm[0]++; res.framesSum += k; res.msSum += spent; }
      else { if (got) res.wrong++; res.fail.push(sc.seed); }
    }
    return { scenarios: res.n, read: res.ok, wrongRead: res.wrong, rate: +(res.ok / res.n * 100).toFixed(1),
      avgFramesWhenOk: +(res.framesSum / Math.max(1, res.ok)).toFixed(2), avgMsWhenOk: Math.round(res.msSum / Math.max(1, res.ok)),
      avgMsPerFrame: Math.round(res.msAll / Math.max(1, res.n * 1)), byModule: res.byMod, failedSeeds: res.fail };
  };
})();
