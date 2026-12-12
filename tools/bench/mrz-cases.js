/* Kiểm thử bộ giải mã MRZ bằng dòng mã dựng sẵn (dữ liệu giả). Chạy: python3 /tmp/runprobe.py tools/bench/mrz-cases.js */
[(() => {
  const C = [...CardOCR.CLASSES], cd = CardOCR.checkDigit, dec = CardOCR._decodeMRZ;
  const num = "064197012345", dob = "970202", exp = "370202";
  const l1s = "IDVNM" + num.slice(3) + cd(num.slice(3)) + num + "<<" + cd(num);
  const comp = cd(l1s.slice(5, 30) + dob + cd(dob) + exp + cd(exp) + "<<<<<<<<<<<");
  const l2s = dob + cd(dob) + "F" + exp + cd(exp) + "VNM" + "<<<<<<<<<<<" + comp;
  const l3s = ("NGUYEN<<THI<AN" + "<".repeat(30)).slice(0, 30);
  const vec = (ch, over) => { const v = C.map(() => 0.1 / C.length); if (C.indexOf(ch) >= 0) v[C.indexOf(ch)] = 0.9; if (over) for (const k in over) v[C.indexOf(k)] = over[k]; return v; };
  const mk = (s, over) => s.split("").map((ch, i) => vec(ch, over && over[i]));
  const run = (o2) => { const m = dec(mk(l1s), mk(l2s, o2), mk(l3s)); return m ? { dob: m.dobYYMMDD, exp: m.expYYMMDD, cccd: m.cccd } : null; };
  const wrongCd = cd("940202");
  return {
    A_sach: run(),
    B_nam_sinh_doc_nham: run({ 1: { "7": 1e-6, "4": 0.9 }, 6: { [cd(dob)]: 0.02, [wrongCd]: 0.9 } }),
    C_han_the_rac: run({ 8: { "3": 0.02, "8": 0.9 }, 10: { "0": 0.02, "1": 0.9 }, 11: { "2": 0.9 }, 12: { "0": 0.9 }, 13: { "2": 0.02, "7": 0.9 }, 14: { [cd(exp)]: 0.02, [cd("871207")]: 0.9 } }),
    D_ca_2_so_nam: run({ 0: { "9": 1e-6, "3": 0.9 }, 1: { "7": 1e-6, "4": 0.9 }, 6: { [cd(dob)]: 0.02, [cd("340202")]: 0.9 } })
  };
})(), (() => {
  const C = [...CardOCR.CLASSES], cd = CardOCR.checkDigit, dec = CardOCR._decodeMRZ;
  const mkCase = (num, dob, exp, sex) => {
    const l1s = "IDVNM" + num.slice(3) + cd(num.slice(3)) + num + "<<" + cd(num);
    const comp = cd(l1s.slice(5, 30) + dob + cd(dob) + exp + cd(exp) + "<<<<<<<<<<<");
    return [l1s, dob + cd(dob) + sex + exp + cd(exp) + "VNM" + "<<<<<<<<<<<" + comp, ("TRAN<<VAN<B" + "<".repeat(30)).slice(0, 30)];
  };
  const vec = (ch, over) => { const v = C.map(() => 0.1 / C.length); if (C.indexOf(ch) >= 0) v[C.indexOf(ch)] = 0.9; if (over) for (const k in over) v[C.indexOf(k)] = over[k]; return v; };
  const mk = (s, over) => s.split("").map((ch, i) => vec(ch, over && over[i]));
  const run = ([a, b, c], o1, o2) => { const m = dec(mk(a, o1), mk(b, o2), mk(c)); return m ? { dob: m.dobYYMMDD, exp: m.expYYMMDD, cccd: m.cccd } : null; };
  const k1 = mkCase("064060012345", "600101", "991231", "M");
  const k2 = mkCase("064197012345", "970202", "370202", "F");
  // số CCCD mờ: 2 số kiểm tra dòng 1 đọc sai -> không được ép năm sinh theo số CCCD
  const o1 = { 14: { [cd("197012345")]: 0.02 }, 29: { [cd("064197012345")]: 0.02 } };
  o1[14][String((+cd("197012345") + 1) % 10)] = 0.9; o1[29][String((+cd("064197012345") + 1) % 10)] = 0.9;
  return { E_khong_thoi_han: run(k1), F_so_cccd_mo: run(k2, o1) };
})()]
