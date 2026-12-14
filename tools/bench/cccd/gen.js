// Tạo ảnh thẻ CCCD GIẢ (dữ liệu bịa) để đo độ chính xác bộ đọc offline.
// Không có mã QR hợp lệ trên ảnh: đo đúng trường hợp phải đọc chữ in + MRZ.
const { createCanvas, loadImage, registerFont } = require(process.env.CANVAS_PATH || 'canvas');
registerFont('' + (process.env.FONT_DIR || '/usr/share/fonts/truetype/liberation') + '/LiberationSans-Regular.ttf', { family: 'CardSans' });
registerFont('' + (process.env.FONT_DIR || '/usr/share/fonts/truetype/liberation') + '/LiberationSans-Bold.ttf', { family: 'CardSans', weight: 'bold' });
registerFont('' + (process.env.FONT_DIR || '/usr/share/fonts/truetype/liberation') + '/LiberationMono-Regular.ttf', { family: 'CardMono' });

function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const pick = (r, a) => a[Math.floor(r() * a.length)];
const HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Huỳnh", "Võ", "Đặng", "Bùi", "Đinh", "Hồ", "Ngô", "Dương", "Lý", "Phan", "Vũ", "Đỗ"];
const DEM_NAM = ["Văn", "Hữu", "Minh", "Đức", "Quốc", "Thanh", "Công", "Đình", "Xuân"];
const DEM_NU = ["Thị", "Thị Thu", "Ngọc", "Thị Mỹ", "Thị Hồng", "Thị Kim", "Bích"];
const TEN_NAM = ["An", "Dũng", "Phước", "Tuấn Anh", "Hùng", "Lực", "Quý", "Hưởng", "Thắng", "Khoa", "Trường", "Nghĩa", "Đạt", "Vĩnh"];
const TEN_NU = ["Hồng Nhung", "Hạnh", "Yến", "Thủy", "Hương", "Nguyệt", "Trâm", "Duyên", "Liễu", "Phượng", "Ngân", "Ánh"];
const DT = ["Siu H'Bel", "Rơ Châm Hyưn", "Đinh Văn Glơng", "Ksor H'Mai", "Rơ Lan Thơm", "Đinh Thị Hrăm", "Nay Blơng", "Kpă Doan"];
const XA = [
  ["Thôn 3", "Xã Sơn Lang", "Huyện Kbang", "Gia Lai"], ["Tổ 5", "Thị trấn Kbang", "Huyện Kbang", "Gia Lai"],
  ["Làng Lơ Pang", "Xã Kông Lơng Khơng", "Huyện Kbang", "Gia Lai"], ["Thôn Tú An", "Xã Hoài Châu Bắc", "Thị xã Hoài Nhơn", "Bình Định"],
  ["Thôn 2", "Xã Sơn Lang", "Huyện Kbang", "Gia Lai"], ["Làng Groi", "Xã Đông", "Huyện Kbang", "Gia Lai"],
  ["Thôn 4", "Xã Tơ Tung", "Huyện Kbang", "Gia Lai"], ["Tổ 3", "Phường Hội Thương", "Thành phố Pleiku", "Gia Lai"],
  ["Thôn 6", "Xã Nghĩa An", "Huyện Kbang", "Gia Lai"], ["Xóm Bến Sung", "Xã Hành Thiện", "Huyện Nghĩa Hành", "Quảng Ngãi"],
  ["Thôn Kim Sơn", "Xã Hoài Hảo", "Thị xã Hoài Nhơn", "Bình Định"], ["Tổ 2", "Phường An Phú", "Thị xã An Khê", "Gia Lai"]];
const PROV = { "Gia Lai": "064", "Bình Định": "052", "Quảng Ngãi": "051", "Nghệ An": "040", "Thanh Hóa": "038" };
const p2 = (n) => String(n).padStart(2, "0");
const vnDate = (ymd) => `${ymd.slice(6, 8)}/${ymd.slice(4, 6)}/${ymd.slice(0, 4)}`;

function expiryFor(dob, iss) {   // mốc 25 / 40 / 60 tuổi (thẻ cấp khi >= 14 tuổi)
  const y = +dob.slice(0, 4), iy = +iss.slice(0, 4);
  const age = iy - y - (iss.slice(4) < dob.slice(4) ? 1 : 0);
  for (const m of [25, 40, 60]) if (age < m - 2) return String(y + m) + dob.slice(4);
  return "KTH";
}
function person(r, kind) {
  const nam = r() < 0.5;
  const y = 1950 + Math.floor(r() * 56), d = 1 + Math.floor(r() * 28), m = 1 + Math.floor(r() * 12);
  const dob = `${y}${p2(m)}${p2(d)}`;
  let name;
  if (r() < 0.12) name = pick(r, DT);
  else name = `${pick(r, HO)} ${nam ? pick(r, DEM_NAM) : pick(r, DEM_NU)} ${nam ? pick(r, TEN_NAM) : pick(r, TEN_NU)}`;
  const home = pick(r, XA), origin = r() < 0.6 ? home : pick(r, XA);
  const cent = y >= 2000 ? (nam ? 2 : 3) : (nam ? 0 : 1);
  const cccd = (PROV[origin[3]] || "064") + cent + String(y % 100).padStart(2, "0") + String(Math.floor(r() * 1e6)).padStart(6, "0");
  // ngày cấp: CCCD gắn chip 2021-2024 (>=14 tuổi); Căn cước từ 7/2024
  let iy = kind === "cc" ? 2024 + Math.floor(r() * 2) : 2021 + Math.floor(r() * 3);
  if (iy - y < 15) iy = Math.min(kind === "cc" ? 2025 : 2023, y + 15);
  let im = 1 + Math.floor(r() * 12); if (kind === "cc" && iy === 2024 && im < 7) im += 6;
  const iss = `${iy}${p2(im)}${p2(1 + Math.floor(r() * 28))}`;
  const exp = expiryFor(dob, iss);
  return { nameVN: name, gender: nam ? "Nam" : "Nữ", dob, cccd, iss, exp, origin: origin.join(", "), address: home.join(", "), kind };
}

// ---------- ICAO 9303 MRZ (TD1) ----------
const W8 = [7, 3, 1];
function cd(s) { let t = 0; for (let i = 0; i < s.length; i++) { const c = s[i]; const v = c === "<" ? 0 : /\d/.test(c) ? +c : c.charCodeAt(0) - 55; t += v * W8[i % 3]; } return String(t % 10); }
function noAcc(s) { return s.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D").toUpperCase(); }
function mrz(p) {
  const num = p.cccd, dob = p.dob.slice(2), exp = p.exp === "KTH" ? "<<<<<<" : p.exp.slice(2);
  const l1 = "IDVNM" + num.slice(3) + cd(num.slice(3)) + num + "<<" + cd(num);
  const expCd = p.exp === "KTH" ? "<" : cd(exp);
  const l2a = dob + cd(dob) + (p.gender === "Nam" ? "M" : "F") + exp + expCd + "VNM" + "<<<<<<<<<<<";
  const comp = cd(l1.slice(5, 30) + l2a.slice(0, 7) + l2a.slice(8, 15) + l2a.slice(18, 29));
  const l2 = l2a + comp;
  const parts = noAcc(p.nameVN).replace(/'/g, "").split(/\s+/);
  const l3 = (parts[0] + "<<" + parts.slice(1).join("<") + "<".repeat(30)).slice(0, 30);
  return [l1, l2, l3];
}

// ---------- vẽ thẻ ----------
const CW = 1012, CH = 638;
function bg(x, r, tint) {
  const g = x.createLinearGradient(0, 0, CW, CH);
  g.addColorStop(0, tint[0]); g.addColorStop(0.5, tint[1]); g.addColorStop(1, tint[2]);
  x.fillStyle = g; x.fillRect(0, 0, CW, CH);
  x.strokeStyle = "rgba(120,160,190,0.18)"; x.lineWidth = 1.2;   // hoa văn chìm
  for (let k = 0; k < 40; k++) { x.beginPath(); for (let t = 0; t <= CW; t += 8) { const yy = 20 + k * 16 + 8 * Math.sin(t / 37 + k); t ? x.lineTo(t, yy) : x.moveTo(t, yy); } x.stroke(); }
  x.fillStyle = "rgba(200,150,100,0.10)"; x.beginPath(); x.arc(CW * 0.62, CH * 0.6, 190, 0, 7); x.fill();
}
function txt(x, s, px, py, size, bold, color) { x.font = `${bold ? "bold " : ""}${size}px CardSans`; x.fillStyle = color || "#1d1d1f"; x.textBaseline = "alphabetic"; x.fillText(s, px, py); }
function ctr(x, s, cx, py, size, bold, color) { x.font = `${bold ? "bold " : ""}${size}px CardSans`; const w = x.measureText(s).width; txt(x, s, cx - w / 2, py, size, bold, color); }
function photo(x, X, Y, w, h, r) {
  x.save(); x.beginPath(); x.rect(X, Y, w, h); x.clip();
  x.fillStyle = "#c9d3da"; x.fillRect(X, Y, w, h);
  x.fillStyle = "#3a3330"; x.beginPath(); x.ellipse(X + w / 2, Y + h * 0.36, w * 0.26, h * 0.27, 0, 0, 7); x.fill();
  x.fillStyle = "#e0b896"; x.beginPath(); x.ellipse(X + w / 2, Y + h * 0.42, w * 0.21, h * 0.22, 0, 0, 7); x.fill();
  x.fillStyle = "#2f4b6e"; x.beginPath(); x.ellipse(X + w / 2, Y + h * 1.02, w * 0.45, h * 0.36, 0, 0, 7); x.fill(); x.restore();
}
function fakeQR(x, X, Y, S, r) {   // ô vuông giống QR nhưng KHÔNG giải mã được
  x.fillStyle = "#fff"; x.fillRect(X, Y, S, S); const n = 29, m = S / n; x.fillStyle = "#111";
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (r() < 0.45) x.fillRect(X + i * m, Y + j * m, m, m);
}
function emblem(x, cx, cy, R) { x.fillStyle = "#c8102e"; x.beginPath(); x.arc(cx, cy, R, 0, 7); x.fill(); x.fillStyle = "#f6d32d"; x.beginPath(); x.arc(cx, cy, R * 0.45, 0, 7); x.fill(); }
function splitAddr(x, s, maxW, size) {
  x.font = `bold ${size}px CardSans`;
  if (x.measureText(s).width <= maxW) return ["", s];
  const parts = s.split(", ");
  for (let k = 1; k < parts.length; k++) { const a = parts.slice(0, k).join(", ") + ",", b = parts.slice(k).join(", "); if (x.measureText(b).width <= maxW) return [a, b]; }
  return [parts[0] + ",", parts.slice(1).join(", ")];
}

function frontChip(p, r) {
  const c = createCanvas(CW, CH), x = c.getContext("2d");
  bg(x, r, ["#eef4f2", "#f7f1e6", "#e9eef5"]);
  emblem(x, 110, 105, 72);
  ctr(x, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", 520, 52, 24, true);
  ctr(x, "Độc lập - Tự do - Hạnh phúc", 520, 82, 22, true);
  ctr(x, "SOCIALIST REPUBLIC OF VIET NAM", 520, 108, 16, false);
  ctr(x, "Independence - Freedom - Happiness", 520, 130, 16, false);
  ctr(x, "CĂN CƯỚC CÔNG DÂN", 520, 176, 34, true, "#b3121f");
  ctr(x, "Citizen Identity Card", 520, 202, 18, false);
  fakeQR(x, 850, 22, 135, r);
  photo(x, 40, 215, 200, 255, r);
  txt(x, "Số / No.:", 275, 252, 21, false); txt(x, p.cccd, 400, 254, 34, true);
  txt(x, "Họ và tên / Full name:", 275, 292, 19, false); txt(x, p.nameVN.toUpperCase(), 275, 328, 29, true);
  txt(x, "Ngày sinh / Date of birth:", 275, 366, 19, false); txt(x, vnDate(p.dob), 515, 367, 24, true);
  txt(x, "Giới tính / Sex:", 275, 403, 19, false); txt(x, p.gender, 425, 404, 24, true);
  txt(x, "Quốc tịch / Nationality:", 560, 403, 19, false); txt(x, "Việt Nam", 775, 404, 24, true);
  txt(x, "Quê quán / Place of origin:", 275, 440, 19, false); txt(x, p.origin, 275, 475, 24, true);
  const [a1, a2] = splitAddr(x, p.address, 700, 24);
  txt(x, "Nơi thường trú / Place of residence:", 275, 515, 19, false); if (a1) txt(x, a1, 615, 516, 24, true);
  txt(x, a2, 275, 552, 24, true);
  txt(x, "Có giá trị đến:", 40, 505, 16, false); txt(x, p.exp === "KTH" ? "Không thời hạn" : vnDate(p.exp), 40, 530, 19, true);
  txt(x, "Date of expiry", 40, 552, 14, false);
  return c;
}
function mrzBlock(x, p, y0) {
  x.fillStyle = "rgba(255,255,255,0.85)"; x.fillRect(0, y0 - 40, CW, CH - y0 + 40);
  x.font = "38px CardMono"; x.fillStyle = "#111";
  mrz(p).forEach((l, i) => { const w = x.measureText(l).width; x.save(); x.translate(CW / 2 - w * 0.96 / 2, y0 + i * 52); x.scale(0.96, 1); x.fillText(l, 0, 0); x.restore(); });
}
function fingerprint(x, X, Y, w, h, label) {
  x.strokeStyle = "#555"; x.lineWidth = 1; x.strokeRect(X, Y, w, h);
  x.strokeStyle = "rgba(40,40,40,0.75)"; x.lineWidth = 2.2;
  for (let k = 3; k < 14; k++) { x.beginPath(); x.ellipse(X + w / 2, Y + h * 0.5, k * w / 32, k * h / 30, 0.2, 0, 7); x.stroke(); }
  x.font = "13px CardSans"; x.fillStyle = "#222"; x.fillText(label, X + 6, Y + h + 16);
}
function backChip(p, r) {
  const c = createCanvas(CW, CH), x = c.getContext("2d");
  bg(x, r, ["#f3f0e8", "#eef3f6", "#f2ece4"]);
  txt(x, "Đặc điểm nhân dạng / Personal identification:", 40, 50, 19, false);
  txt(x, pick(r, ["Nốt ruồi C:1cm dưới sau mép phải", "Sẹo chấm C:2cm trên trước đuôi mày trái", "Nốt ruồi C:2cm trên sau cánh mũi trái"]), 40, 82, 21, false);
  x.fillStyle = "#d4b05a"; x.fillRect(60, 110, 120, 95);   // chip
  txt(x, `Ngày, tháng, năm / Date, month, year: ${vnDate(p.iss)}`, 40, 245, 16, false);
  txt(x, "CỤC TRƯỞNG CỤC CẢNH SÁT", 60, 280, 19, true);
  txt(x, "QUẢN LÝ HÀNH CHÍNH VỀ TRẬT TỰ XÃ HỘI", 30, 305, 19, true);
  x.strokeStyle = "#1a3d8f"; x.lineWidth = 2; x.beginPath(); for (let t = 0; t < 160; t += 4) { const yy = 340 + 12 * Math.sin(t / 9); t ? x.lineTo(120 + t, yy) : x.moveTo(120 + t, yy); } x.stroke();
  txt(x, "Tô Văn Huệ", 150, 395, 20, true);
  fingerprint(x, 560, 110, 190, 230, "Ngón trỏ trái"); fingerprint(x, 780, 110, 190, 230, "Ngón trỏ phải");
  mrzBlock(x, p, 495);
  return c;
}
function frontCC(p, r) {   // mẫu Căn cước 2024
  const c = createCanvas(CW, CH), x = c.getContext("2d");
  bg(x, r, ["#f4efe6", "#eaf0f4", "#f6ece6"]);
  emblem(x, 100, 95, 65);
  ctr(x, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", 560, 50, 23, true);
  ctr(x, "Độc lập - Tự do - Hạnh phúc", 560, 80, 21, true);
  ctr(x, "SOCIALIST REPUBLIC OF VIET NAM", 560, 104, 15, false);
  ctr(x, "CĂN CƯỚC", 560, 152, 38, true, "#b3121f");
  ctr(x, "IDENTITY CARD", 560, 180, 18, false);
  photo(x, 40, 200, 210, 270, r);
  txt(x, "Số định danh cá nhân / Personal identification number", 290, 232, 17, false); txt(x, p.cccd, 290, 270, 34, true);
  txt(x, "Họ, chữ đệm và tên khai sinh / Surname, middle name and given name", 290, 312, 16, false); txt(x, p.nameVN.toUpperCase(), 290, 348, 29, true);
  txt(x, "Ngày, tháng, năm sinh / Date of birth", 290, 390, 17, false); txt(x, vnDate(p.dob), 290, 424, 25, true);
  txt(x, "Giới tính / Sex:", 290, 468, 17, false); txt(x, p.gender, 430, 469, 24, true);
  txt(x, "Quốc tịch / Nationality:", 560, 468, 17, false); txt(x, "Việt Nam", 760, 469, 24, true);
  return c;
}
function backCC(p, r) {
  const c = createCanvas(CW, CH), x = c.getContext("2d");
  bg(x, r, ["#f2eee6", "#ecf1f5", "#f3ede5"]);
  fakeQR(x, 30, 25, 150, r);
  txt(x, "Nơi cư trú / Place of residence:", 210, 50, 18, false);
  const [a1, a2] = splitAddr(x, p.address, 760, 23);
  if (a1) { txt(x, a1, 210, 82, 23, true); txt(x, a2, 210, 112, 23, true); } else txt(x, a2, 210, 82, 23, true);
  txt(x, "Nơi đăng ký khai sinh / Place of birth:", 210, 150, 18, false); txt(x, p.origin, 210, 182, 23, true);
  txt(x, "Ngày, tháng, năm cấp / Date of issue:", 210, 225, 18, false); txt(x, vnDate(p.iss), 560, 226, 23, true);
  txt(x, "Ngày, tháng, năm hết hạn / Date of expiry:", 210, 262, 18, false); txt(x, p.exp === "KTH" ? "Không thời hạn" : vnDate(p.exp), 610, 263, 23, true);
  txt(x, "BỘ CÔNG AN", 260, 310, 20, true); txt(x, "MINISTRY OF PUBLIC SECURITY", 210, 334, 16, false);
  x.fillStyle = "#d4b05a"; x.fillRect(800, 290, 120, 95);
  mrzBlock(x, p, 495);
  return c;
}

// ---------- chụp ảnh: đặt thẻ lên bàn, nghiêng, mờ, nhiễu, nén ----------
function blur(img, w, h, rad) {
  if (rad < 0.5) return;
  const d = img.data, tmp = new Float32Array(d.length), R = Math.round(rad);
  for (let pass = 0; pass < 2; pass++) {
    for (let y = 0; y < h; y++) for (let ch = 0; ch < 3; ch++) { let acc = 0, n = 0; for (let x = -R; x <= R; x++) { const xx = Math.min(w - 1, Math.max(0, x)); acc += d[(y * w + xx) * 4 + ch]; n++; }
      for (let x = 0; x < w; x++) { tmp[(y * w + x) * 4 + ch] = acc / n; const a = Math.max(0, x - R), b = Math.min(w - 1, x + R + 1); acc += d[(y * w + b) * 4 + ch] - d[(y * w + a) * 4 + ch]; } }
    for (let x = 0; x < w; x++) for (let ch = 0; ch < 3; ch++) { let acc = 0, n = 0; for (let y = -R; y <= R; y++) { const yy = Math.min(h - 1, Math.max(0, y)); acc += tmp[(yy * w + x) * 4 + ch]; n++; }
      for (let y = 0; y < h; y++) { d[(y * w + x) * 4 + ch] = acc / n; const a = Math.max(0, y - R), b = Math.min(h - 1, y + R + 1); acc += tmp[(b * w + x) * 4 + ch] - tmp[(a * w + x) * 4 + ch]; } }
  }
}
async function shoot(card, r, lvl) {
  const P = { easy: { W: 1800, frac: 0.82, rot: 2, blur: 0, noise: 4, q: 0.9, glare: 0 },
              medium: { W: 1600, frac: 0.75, rot: 5, blur: 1, noise: 9, q: 0.75, glare: 0.25 },
              hard: { W: 1300, frac: 0.7, rot: 8, blur: 1.6, noise: 14, q: 0.6, glare: 0.45 } }[lvl];
  const W = P.W, H = Math.round(W * 0.75), c = createCanvas(W, H), x = c.getContext("2d");
  x.fillStyle = `rgb(${90 + r() * 60},${75 + r() * 50},${60 + r() * 40})`; x.fillRect(0, 0, W, H);
  const cw = W * P.frac * (0.95 + r() * 0.05), s = cw / CW;
  x.save(); x.translate(W / 2 + (r() - 0.5) * W * 0.05, H / 2 + (r() - 0.5) * H * 0.05); x.rotate((r() - 0.5) * 2 * P.rot * Math.PI / 180);
  x.shadowColor = "rgba(0,0,0,0.4)"; x.shadowBlur = 18;
  x.beginPath(); const rr = 30 * s, X0 = -CW * s / 2, Y0 = -CH * s / 2; x.roundRect ? x.roundRect(X0, Y0, CW * s, CH * s, rr) : x.rect(X0, Y0, CW * s, CH * s); x.fillStyle = "#fff"; x.fill();
  x.shadowBlur = 0; x.clip(); x.drawImage(card, X0, Y0, CW * s, CH * s); x.restore();
  // lóa đèn + ánh sáng không đều
  if (P.glare) { const g = x.createRadialGradient(W * (0.3 + r() * 0.4), H * (0.3 + r() * 0.3), 10, W / 2, H / 2, W * 0.5); g.addColorStop(0, `rgba(255,255,255,${P.glare})`); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, W, H);
    const g2 = x.createLinearGradient(0, 0, W, 0); g2.addColorStop(0, "rgba(0,0,0,0.18)"); g2.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g2; x.fillRect(0, 0, W, H); }
  const img = x.getImageData(0, 0, W, H);
  blur(img, W, H, P.blur);
  const d = img.data; for (let i = 0; i < d.length; i += 4) { const n = (r() - 0.5) * 2 * P.noise; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
  x.putImageData(img, 0, 0);
  const buf = c.toBuffer("image/jpeg", { quality: P.q });
  const im = await loadImage(buf), o = createCanvas(W, H); o.getContext("2d").drawImage(im, 0, 0);
  return o;
}
async function makeCase(seed, kind, lvl) {
  const r = rng(seed), p = person(r, kind);
  const f = kind === "cc" ? frontCC(p, r) : frontChip(p, r), b = kind === "cc" ? backCC(p, r) : backChip(p, r);
  return { truth: p, front: await shoot(f, r, lvl), back: await shoot(b, r, lvl), frontFlat: f, backFlat: b };
}
module.exports = { makeCase, person, mrz, rng, expiryFor };
if (require.main === module) (async () => {
  const fs = require('fs');
  for (const [k, kind, lvl] of [[1, "chip", "medium"], [2, "cc", "hard"]]) {
    const cs = await makeCase(k, kind, lvl);
    fs.writeFileSync(`/tmp/ob_${kind}_${lvl}_f.jpg`, cs.front.toBuffer("image/jpeg")); fs.writeFileSync(`/tmp/ob_${kind}_${lvl}_b.jpg`, cs.back.toBuffer("image/jpeg"));
    console.log(JSON.stringify(cs.truth));
  }
})();
