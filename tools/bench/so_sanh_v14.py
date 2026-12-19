#!/usr/bin/env python3
"""Bảng trước / sau cho bản 14: tự điền tab Thông tin (run_flow.py) và bản A4 đo trên PDF (run_a4pdf.py).
Chạy: python3 tools/bench/so_sanh_v14.py td-truoc.json td-sau.json a4-truoc.json a4-sau.json"""
import json, sys
TB, TA, AB, AA = (json.load(open(f, encoding="utf-8")) for f in sys.argv[1:5])
TEN = {"qr_ro": "QR rõ", "qr_hong": "QR hỏng", "khong_qr": "Không QR", "nghieng": "Nghiêng", "mo": "Mờ", "loa": "Lóa", "toi": "Tối",
       "anh_trung": "Ảnh trùng", "ghep_nham": "Hai mặt khác người", "ghep_nham_qr": "Hai mặt khác người (có QR)"}
s = lambda x: f"{x['median']/1000:.2f} / {x['p95']/1000:.2f}" if x and x.get("n") else "—"
print("## 1. Tự điền tab Thông tin (5 thẻ giả mỗi bài, 8 ô mỗi thẻ)\n")
print("Bản 13 không tự điền: phải bấm thêm \"Kiểm tra & bổ sung\" mới có giá trị trong ô (bảng tính sau 1 lần bấm đó).\n")
print("| Bài thử | Ô đúng (trước → sau) | Ô sai | Ô trống | Ô phải sửa tay | Lần bấm thêm | Ô đầu tiên có giá trị, giây (trung vị / p95) | Đối chiếu xong, giây |")
print("|---|---|---|---|---|---|---|---|")
tot = {"b": [0, 0, 0, 0], "a": [0, 0, 0, 0]}
for k, n in TEN.items():
    b, a = TB["chinh"]["by"].get(k), TA["chinh"]["by"].get(k)
    if not b or not a: continue
    fb, fa = b.get("form", {}), a.get("form", {})
    for key, f in (("b", fb), ("a", fa)):
        for i, x in enumerate(["dung", "sai", "trong", "sua"]): tot[key][i] += f.get(x, 0)
    print(f"| {n} | {fb.get('dung',0)} → {fa.get('dung',0)} | {fb.get('sai',0)} → {fa.get('sai',0)} | {fb.get('trong',0)} → {fa.get('trong',0)} | {fb.get('sua',0)} → {fa.get('sua',0)} | {b.get('tap',0)} → {a.get('tap',0)} | phải bấm → {s(a.get('tField'))} | {s(b['tDone'])} → {s(a['tDone'])} |")
print(f"| **Cộng** | {tot['b'][0]} → {tot['a'][0]} | {tot['b'][1]} → {tot['a'][1]} | {tot['b'][2]} → {tot['a'][2]} | {tot['b'][3]} → {tot['a'][3]} | | | |")
def first(R, kind, key):
    v = sorted(r.get(key, 0) for r in R["lan_dau"] if r["kind"] == kind and r.get(key, 0) > 0)
    return f"{v[len(v)//2]/1000:.2f} (n={len(v)})" if v else "—"
print("\n| Lần mở app đầu tiên | Trước | Sau |\n|---|---|---|")
for kind, n in [("qr_ro", "QR rõ"), ("khong_qr", "Không QR")]:
    print(f"| {n}: ô đầu tiên có giá trị, giây | phải bấm | {first(TA, kind, 'tField')} |")
    print(f"| {n}: đối chiếu xong, giây | {first(TB, kind, 'tDone')} | {first(TA, kind, 'tDone')} |")
for nm, key in [("Đổi thẻ khi đang đọc: lọt dữ liệu thẻ cũ", "doiThe")]:
    b, a = TB["chinh"][key], TA["chinh"][key]; print(f"| {nm} | {b['roRiTheCu']}/{b['n']} | {a['roRiTheCu']}/{a['n']} |")
b, a = TB["chinh"]["suaTay"], TA["chinh"]["suaTay"]; print(f"| Ô vừa sửa tay không bị ghi đè | {b['giuNguyen']}/{b['n']} | {a['giuNguyen']}/{a['n']} |")
if "lo" in TA and "lo" in TB:
    lb, la = TB["lo"]["by"]["khong_qr"], TA["lo"]["by"]["khong_qr"]
    print(f"| Lô {lb['n']} hồ sơ liên tiếp: ô phải sửa tay | {lb.get('form',{}).get('sua','—')} | {la.get('form',{}).get('sua','—')} |")
# ----- A4
print("\n## 2. Bản A4 đo trên PDF (vẽ lại 600 dpi), 3 bộ ảnh giả mỗi bài × 2 mặt\n")
print("Mục tiêu: khung lệch ≤ 0,1 mm; nghiêng còn lại ≤ 0,2°. \"Mép lệch trong khung\" = mép thẻ thật lệch so với khung in (lẹm nền hoặc cắt mất mép).\n")
print("| Bài thử | Khung lệch tối đa, mm | Nghiêng còn lại tối đa, ° | Mép lệch trong khung tối đa, mm | Mặt đạt cả 2 mục tiêu | Mặt máy tự đánh dấu \"cần kiểm tra\" | Đọc lại QR |")
print("|---|---|---|---|---|---|---|")
def agg(R, kind):
    pos, tilt, shift, ok, flag, n, qr = [], [], [], 0, 0, 0, []
    for r in R["rows"]:
        if r["kind"] != kind: continue
        if r.get("qrBack") is not None: qr.append(r["qrBack"]["ok"])
        for side, v in (r.get("do") or {}).items():
            n += 1; fl = (r.get("flags") or {}).get(side) if r.get("flags") else None
            if fl and any(fl): flag += 1
            if not v or v.get("tilt") is None: continue
            pos.append(v["pos"]); tilt.append(v["tilt"]); shift.append(v["shift"])
            if v["pos"] <= 0.1 and v["tilt"] <= 0.2 and v["shift"] <= 0.1: ok += 1
    return pos, tilt, shift, ok, flag, n, qr
mx = lambda a: f"{max(a):.3f}" if a else "không đo được"
kinds = []
for r in AA["rows"]:
    if r["kind"] not in kinds: kinds.append(r["kind"])
for k in kinds:
    b, a = agg(AB, k), agg(AA, k)
    print(f"| {k} | {mx(b[0])} → {mx(a[0])} | {mx(b[1])} → {mx(a[1])} | {mx(b[2])} → {mx(a[2])} | {b[3]}/{b[5]} → {a[3]}/{a[5]} | {b[4]} → {a[4]} | {sum(b[6])}/{len(b[6])} → {sum(a[6])}/{len(a[6])} |")
tb = [sum(r.get("tSheet", 0) for r in R["rows"]) / max(1, len(R["rows"])) for R in (AB, AA)]
print(f"\n| Thời gian | Trước | Sau |\n|---|---|---|")
print(f"| Dựng bản A4 từ 2 ảnh (trung bình), ms | {tb[0]:.0f} | {tb[1]:.0f} |")
print(f"| Lần đầu sau khi mở app, ms | {AB['first'].get('tSheet')} | {AA['first'].get('tSheet')} |")
print(f"| Bấm xuất -> có PDF 20 hồ sơ, ms | {AB['batch']['ms']} ({AB['batch']['bytes']//1024} KB) | {AA['batch']['ms']} ({AA['batch']['bytes']//1024} KB) |")
cp = AA["rows"][0].get("cardPx") or [0, 0]
print(f"| Độ phân giải mỗi mặt thẻ trên A4 | 674 × 425 (200 dpi) | {cp[0]} × {cp[1]} (300 dpi) |")
print(f"| Ảnh chụp 1 tờ có cả 2 mặt thẻ | tách được: {AB['two'].get('split')} | tách được: {AA['two'].get('split')} |")
