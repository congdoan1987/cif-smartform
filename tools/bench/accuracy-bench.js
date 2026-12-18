// BỘ ĐO ĐỘ CHÍNH XÁC ĐỌC CCCD (dữ liệu GIẢ có đáp án) — chạy trong trang app, sau a4-bench.js
// Tạo thẻ 2 mặt giả (chữ tiếng Việt có dấu, 3 dòng MRZ đúng chuẩn và số kiểm tra), chụp ở nhiều điều kiện,
// đọc bằng chính bộ đọc offline của app (CardReader), so với đáp án từng trường.
// Kết quả: đúng / sai nhưng app báo XANH (nguy hiểm) / sai nhưng app báo VÀNG (đã cảnh báo) / bỏ trống.
(function () {
  const B = window.__a4b; if (!B) throw new Error("cần nạp a4-bench.js trước");
  const { photo, rng, CW, CH } = B;
  const HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý", "Đinh", "Đoàn", "Trịnh", "Lương"];
  const DEM_NAM = ["Văn", "Đức", "Minh", "Hữu", "Quốc", "Công", "Thành", "Xuân", "Đình", "Ngọc"];
  const DEM_NU = ["Thị", "Ngọc", "Thu", "Thanh", "Mỹ", "Kim", "Hồng", "Thùy", "Bích", "Diệu"];
  const TEN_NAM = ["An", "Bình", "Cường", "Dũng", "Đạt", "Hải", "Hiếu", "Hùng", "Khánh", "Long", "Nam", "Phúc", "Quang", "Sơn", "Thắng", "Tuấn", "Việt", "Vinh", "Lộc", "Trọng"];
  const TEN_NU = ["Anh", "Hà", "Hằng", "Hương", "Lan", "Linh", "Mai", "Nga", "Nhung", "Phương", "Quỳnh", "Thảo", "Trang", "Yến", "Huyền", "Ngân", "Diệp", "Oanh", "Thủy", "Ánh"];
  const NOI = [["064", "Gia Lai", ["Thôn 3, Xã Sơn Lang, Huyện Kbang, Gia Lai", "Tổ 5, Thị trấn Kbang, Huyện Kbang, Gia Lai", "Làng Kon Lốc 2, Xã Đông, Huyện Kbang, Gia Lai", "Thôn Hợp Thành, Xã Tơ Tung, Huyện Kbang, Gia Lai"]],
    ["052", "Bình Định", ["Thôn Tuy An, Hoài Châu Bắc, Thị xã Hoài Nhơn, Bình Định", "Khu phố 4, Phường Bồng Sơn, Hoài Nhơn, Bình Định"]],
    ["066", "Đắk Lắk", ["Buôn Ea Kmar, Xã Ea Kao, TP Buôn Ma Thuột, Đắk Lắk"]], ["062", "Kon Tum", ["Thôn 7, Xã Đăk Hring, Huyện Đăk Hà, Kon Tum"]]];
  const pick = (r, a) => a[Math.floor(r() * a.length)];
  const p2 = (n) => String(n).padStart(2, "0");
  const cd = (s) => { const w = [7, 3, 1]; let t = 0; for (let i = 0; i < s.length; i++) { const c = s[i]; const v = c === "<" ? 0 : /\d/.test(c) ? +c : c.charCodeAt(0) - 55; t += v * w[i % 3]; } return String(t % 10); };
  const noAcc = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toUpperCase();

  function person(seed) {
    const r = rng(seed), nu = r() < 0.5, y = 1950 + Math.floor(r() * 56), m = 1 + Math.floor(r() * 12), d = 1 + Math.floor(r() * 28);
    const [pc, prov, addrs] = pick(r, NOI), cent = y >= 2000 ? 2 : 0, g = cent + (nu ? 1 : 0);
    const cccd = pc + g + String(y).slice(2) + String(Math.floor(r() * 1e6)).padStart(6, "0");
    const name = `${pick(r, HO)} ${pick(r, nu ? DEM_NU : DEM_NAM)} ${pick(r, nu ? TEN_NU : TEN_NAM)}`;
    const iy = 2021 + Math.floor(r() * 3), issue = `${iy}${p2(1 + Math.floor(r() * 12))}${p2(1 + Math.floor(r() * 28))}`;
    const age = iy - y; let exp;
    if (age >= 58) exp = "KHÔNG THỜI HẠN"; else { const ms = [25, 40, 60].find(a => y + a > iy + 1); exp = `${y + ms}${p2(m)}${p2(d)}`; }
    const origin = pick(r, addrs).split(", ").slice(1).join(", ");
    return { cccd, nameVN: name, dob: `${y}${p2(m)}${p2(d)}`, gender: nu ? "Nữ" : "Nam", issueDate: issue, expiryDate: exp, origin, address: pick(r, addrs), prov };
  }
  function mrz(p) {
    const dob6 = p.dob.slice(2), exp6 = /^\d{8}$/.test(p.expiryDate) ? p.expiryDate.slice(2) : "991231";
    const l1 = "IDVNM" + p.cccd.slice(3) + cd(p.cccd.slice(3)) + p.cccd + "<<" + cd(p.cccd);
    const l2a = dob6 + cd(dob6) + (p.gender === "Nữ" ? "F" : "M") + exp6 + cd(exp6) + "VNM" + "<".repeat(11);
    const comp = cd(l1.slice(5, 30) + dob6 + cd(dob6) + exp6 + cd(exp6) + "<".repeat(11));
    const parts = noAcc(p.nameVN).split(" "); let l3 = parts[0] + "<<" + parts.slice(1).join("<"); l3 = (l3 + "<".repeat(30)).slice(0, 30);
    return [l1, l2a + comp, l3];
  }
  const fmt = (ymd) => /^\d{8}$/.test(ymd) ? `${ymd.slice(6)}/${ymd.slice(4, 6)}/${ymd.slice(0, 4)}` : ymd;
  function front(p, withQR) {
    const c = document.createElement("canvas"); c.width = CW; c.height = CH; const x = c.getContext("2d");
    const g = x.createLinearGradient(0, 0, CW, CH); g.addColorStop(0, "#eef3f0"); g.addColorStop(0.5, "#e6f0f5"); g.addColorStop(1, "#f3eee0"); x.fillStyle = g; x.fillRect(0, 0, CW, CH);
    x.globalAlpha = 0.18; for (let i = 0; i < 30; i++) { x.strokeStyle = i % 2 ? "#7fb0c9" : "#d6b46a"; x.beginPath(); x.arc(CW * 0.6, CH * 1.3, 260 + i * 16, 0, 7); x.stroke(); } x.globalAlpha = 1;
    x.fillStyle = "#c8102e"; x.beginPath(); x.arc(78, 70, 46, 0, 7); x.fill(); x.fillStyle = "#f6d24a"; x.beginPath(); x.arc(78, 70, 16, 0, 7); x.fill();
    x.fillStyle = "#1b1b1b"; x.textAlign = "center"; x.font = "bold 19px 'DejaVu Sans'"; x.fillText("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", 430, 44);
    x.font = "bold 16px 'DejaVu Sans'"; x.fillText("Độc lập - Tự do - Hạnh phúc", 430, 66);
    x.fillStyle = "#b1121f"; x.font = "bold 30px 'DejaVu Sans'"; x.fillText("CĂN CƯỚC CÔNG DÂN", 430, 110); x.textAlign = "left";
    x.fillStyle = "#c9b8a8"; x.fillRect(32, 170, 190, 250);   // ảnh chân dung
    x.fillStyle = "#222"; x.font = "17px 'DejaVu Sans'"; x.fillText("Số / No.:", 250, 162);
    x.font = "bold 34px 'DejaVu Sans'"; x.fillText(p.cccd, 360, 165);
    const L = (lab, val, y, big) => { x.font = "16px 'DejaVu Sans'"; x.fillStyle = "#333"; x.fillText(lab, 250, y); if (val !== undefined) { x.font = (big ? "bold 25px" : "bold 21px") + " 'DejaVu Sans'"; x.fillStyle = "#111"; x.fillText(val, 250, y + (big ? 30 : 26)); } };
    L("Họ và tên / Full name:", p.nameVN.toUpperCase(), 196, true);
    x.font = "16px 'DejaVu Sans'"; x.fillStyle = "#333"; x.fillText("Ngày sinh / Date of birth:", 250, 262); x.font = "bold 21px 'DejaVu Sans'"; x.fillStyle = "#111"; x.fillText(fmt(p.dob), 500, 262);
    x.font = "16px 'DejaVu Sans'"; x.fillStyle = "#333"; x.fillText("Giới tính / Sex:", 250, 292); x.font = "bold 21px 'DejaVu Sans'"; x.fillStyle = "#111"; x.fillText(p.gender, 390, 292);
    x.font = "16px 'DejaVu Sans'"; x.fillStyle = "#333"; x.fillText("Quốc tịch / Nationality:", 470, 292); x.font = "bold 21px 'DejaVu Sans'"; x.fillStyle = "#111"; x.fillText("Việt Nam", 690, 292);
    L("Quê quán / Place of origin:", p.origin, 322);
    x.font = "16px 'DejaVu Sans'"; x.fillStyle = "#333"; x.fillText("Nơi thường trú / Place of residence:", 250, 384);
    // xuống dòng như thẻ thật: dòng 1 (sau nhãn) chỉ chứa phần vừa khít, phần còn lại sang dòng 2
    const a = p.address.split(", "); x.font = "bold 21px 'DejaVu Sans'"; x.fillStyle = "#111";
    let cut = a.length; while (cut > 1 && x.measureText(a.slice(0, cut).join(", ") + ",").width > CW - 560 - 24) cut--;
    x.fillText(a.slice(0, cut).join(", ") + ",", 560, 384); x.fillText(a.slice(cut).join(", "), 250, 412);
    x.font = "14px 'DejaVu Sans'"; x.fillStyle = "#333"; x.fillText("Có giá trị đến:", 32, 450); x.font = "bold 18px 'DejaVu Sans'"; x.fillText(p.expiryDate === "KHÔNG THỜI HẠN" ? "Không thời hạn" : fmt(p.expiryDate), 32, 474);
    if (withQR) { const q = 128; x.fillStyle = "#fff"; x.fillRect(CW - q - 34, 22, q + 12, q + 12);
      QREnc.draw(x, `${p.cccd}||${p.nameVN}|${p.dob.slice(6)}${p.dob.slice(4, 6)}${p.dob.slice(0, 4)}|${p.gender}|${p.address}|${p.issueDate.slice(6)}${p.issueDate.slice(4, 6)}${p.issueDate.slice(0, 4)}`, CW - q - 28, 28, q); }
    return c;
  }
  function back(p) {
    const c = document.createElement("canvas"); c.width = CW; c.height = CH; const x = c.getContext("2d");
    const g = x.createLinearGradient(0, 0, CW, CH); g.addColorStop(0, "#e3ecf3"); g.addColorStop(1, "#d3e0ea"); x.fillStyle = g; x.fillRect(0, 0, CW, CH);
    x.fillStyle = "#b08d57"; x.fillRect(40, 40, 110, 85);   // chip
    x.fillStyle = "#222"; x.font = "15px 'DejaVu Sans'"; x.fillText("Đặc điểm nhân dạng / Personal identification:", 180, 60);
    x.font = "bold 19px 'DejaVu Sans'"; x.fillText("Nốt ruồi C:1cm trên sau mép trái", 180, 88);
    x.font = "15px 'DejaVu Sans'"; x.fillText("Ngày, tháng, năm / Date, month, year:", 180, 140); x.font = "bold 20px 'DejaVu Sans'"; x.fillText(fmt(p.issueDate), 470, 140);
    x.font = "bold 15px 'DejaVu Sans'"; x.fillText("CỤC TRƯỞNG CỤC CẢNH SÁT", 180, 190); x.fillText("QUẢN LÝ HÀNH CHÍNH VỀ TRẬT TỰ XÃ HỘI", 180, 210);
    x.fillStyle = "#555"; for (const fx of [600, 720]) { x.fillRect(fx, 60, 100, 130); }
    x.fillStyle = "#fff"; x.fillRect(0, 380, CW, 160);
    x.fillStyle = "#111"; x.font = "bold 37px 'DejaVu Sans Mono'"; mrz(p).forEach((l, i) => x.fillText(l, 22, 420 + i * 46, CW - 44));
    return c;
  }
  // điều kiện chụp
  const CONDS = {
    "tot": (r) => ({ rot: (r() - 0.5) * 6, persp: r() * 0.02, bright: 1, noise: 4, blur: 0, size: 0.72 }),
    "nghieng": (r) => ({ rot: (r() < 0.5 ? -1 : 1) * (10 + r() * 8), persp: 0.06 + r() * 0.05, bright: 1, noise: 6, blur: 0, size: 0.62 }),
    "mo": (r) => ({ rot: (r() - 0.5) * 6, persp: r() * 0.02, bright: 1, noise: 6, blur: 1.6, size: 0.66 }),
    "toi": (r) => ({ rot: (r() - 0.5) * 6, persp: r() * 0.02, bright: 0.45, noise: 18, blur: 0.5, size: 0.7 }),
    "loa": (r) => ({ rot: (r() - 0.5) * 6, persp: r() * 0.02, bright: 1.1, noise: 5, blur: 0, size: 0.7, glare: true })
  };
  function shoot(face, seed, cond) {
    const r = rng(seed * 7 + 3), o = CONDS[cond](r);
    const sc = Object.assign({ seed, bg: ["#6b5a4e", "#2b2b2b", "#9aa3ab", "wood"][seed % 4], dx: (r() - 0.5) * 0.06, dy: (r() - 0.5) * 0.06 }, o);
    const img = photo(sc, face).img;
    if (o.glare) { const x = img.getContext("2d"), gx = img.width * (0.35 + r() * 0.3), gy = img.height * (0.35 + r() * 0.3), gr = x.createRadialGradient(gx, gy, 10, gx, gy, img.width * 0.12);
      gr.addColorStop(0, "rgba(255,255,255,0.92)"); gr.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = gr; x.fillRect(0, 0, img.width, img.height); }
    return img;
  }
  const N = (s) => String(s || "").normalize("NFC").toUpperCase().replace(/\s+/g, " ").replace(/\s*,\s*/g, ", ").trim();
  const FIELDS = ["cccd", "nameVN", "dob", "gender", "issueDate", "expiryDate", "origin", "address"];
  function same(k, got, want) {
    if (k === "expiryDate" && /THỜI HẠN/i.test(want)) return /THỜI HẠN/i.test(got || "");
    if (k === "origin" || k === "address") { const a = N(got).replace(/^(XÃ|THÔN|TỔ) /, ""), b = N(want).replace(/^(XÃ|THÔN|TỔ) /, ""); return a === b || N(got) === N(want); }
    return N(got) === N(want);
  }
  window.accuracyBench = async function (opts) {
    opts = opts || {}; const n = opts.n || 10, conds = opts.conds || Object.keys(CONDS), withQR = !!opts.qr;
    const rows = [], stat = {}, times = [];
    for (const cond of conds) for (let i = 0; i < n; i++) {
      const seed = 9000 + i, p = person(seed);
      const F = shoot(front(p, withQR), seed, cond), Bk = shoot(back(p), seed + 500, cond);
      let t = performance.now(); const rf = await CardReader.analyze(F, null, { side: "front" }); const tf = performance.now() - t;
      t = performance.now(); const rb = withQR ? null : await CardReader.analyze(Bk, null, { side: "back" }); const tb = performance.now() - t;
      times.push(tf + tb);
      const m = CardReader.merge([rf, rb].filter(Boolean)) || { ok: {}, src: {} };
      const row = { cond, seed, ms: Math.round(tf + tb), f: {} };
      for (const k of FIELDS) {
        if (withQR && (k === "origin" || k === "expiryDate")) continue;   // QR không chứa 2 mục này
        const got = m[k] || "", want = p[k];
        const st = !got ? "trong" : same(k, got, want) ? "dung" : (m.ok && m.ok[k] ? "SAI_XANH" : "sai_vang");
        row.f[k] = st; if (st !== "dung") row.f[k + "_got"] = String(got).slice(0, 60), row.f[k + "_want"] = want;
        const S = stat[k] = stat[k] || { dung: 0, SAI_XANH: 0, sai_vang: 0, trong: 0 }; S[st]++;
      }
      rows.push(row);
    }
    const tot = rows.length, ks = Object.keys(stat);
    const perfect = rows.filter(r => ks.every(k => r.f[k] === undefined || r.f[k] === "dung")).length;
    const silent = rows.filter(r => ks.some(k => r.f[k] === "SAI_XANH")).length;
    const manual = rows.filter(r => ks.some(k => r.f[k] === "sai_vang" || r.f[k] === "trong")).length;
    const ts = times.slice().sort((a, b) => a - b);
    const byCond = {}; for (const r of rows) { const b = byCond[r.cond] = byCond[r.cond] || { n: 0, perfect: 0, silent: 0 }; b.n++; if (ks.every(k => r.f[k] === undefined || r.f[k] === "dung")) b.perfect++; if (ks.some(k => r.f[k] === "SAI_XANH")) b.silent++; }
    return { n: tot, qr: withQR, perfect, silentWrongRecords: silent, needManual: manual, avgMs: Math.round(ts.reduce((a, b) => a + b, 0) / tot), p95Ms: Math.round(ts[Math.floor(tot * 0.95) - 1] || ts[tot - 1]), byField: stat, byCond, rows };
  };
  window.__accb = { person, front, back, shoot, mrz, same, FIELDS, CONDS };
  window.accuracyBenchSample = (seed, cond, side) => { const p = person(seed); return { p, img: shoot(side === "back" ? back(p) : front(p, false), seed + (side === "back" ? 500 : 0), cond || "tot"), face: side === "back" ? back(p) : front(p, false) }; };
})();
