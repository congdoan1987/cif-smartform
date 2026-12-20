#!/usr/bin/env python3
"""Bảng trước / sau cho đặc tả V15: ô trên tab Thông tin, thời gian, số lần gọi Claude, số lần bấm.
Chạy: python3 tools/bench/so_sanh_v15.py truoc.json sau.json "Tiêu đề" """
import json, sys
B, A = (json.load(open(f, encoding="utf-8")) for f in sys.argv[1:3]); title = sys.argv[3] if len(sys.argv) > 3 else ""
TEN = {"qr_ro": "QR rõ", "qr_hong": "QR hỏng", "khong_qr": "Không QR", "nghieng": "Nghiêng", "mo": "Mờ", "loa": "Lóa", "toi": "Tối",
       "anh_trung": "Ảnh trùng", "ghep_nham": "Hai mặt khác người", "ghep_nham_qr": "Hai mặt khác người (có QR)"}
s = lambda x: f"{x['median']/1000:.2f}/{x['p95']/1000:.2f}" if x and x.get("n") else "—"
print(f"### {title}\n")
print("| Bài thử | Thẻ | Ô đúng | Ô sai | Ô bỏ sót | Gọi Claude | Lần bấm để điền | Ô đúng đầu tiên, giây (tv/p95) | Điền xong, giây (tv/p95) |")
print("|---|---|---|---|---|---|---|---|---|")
T = {"b": [0] * 5, "a": [0] * 5}
for k, n in TEN.items():
    b, a = B["chinh"]["by"].get(k), A["chinh"]["by"].get(k)
    if not b or not a: continue
    fb, fa = b.get("form", {}), a.get("form", {})
    for key, f, x in (("b", fb, b), ("a", fa, a)):
        T[key][0] += f.get("dung", 0); T[key][1] += f.get("sai", 0); T[key][2] += f.get("trong", 0); T[key][3] += x.get("aiCalls", 0); T[key][4] += x.get("tap", 0)
    print(f"| {n} | {a['n']} | {fb.get('dung',0)} → {fa.get('dung',0)} | {fb.get('sai',0)} → {fa.get('sai',0)} | {fb.get('trong',0)} → {fa.get('trong',0)} | {b.get('aiCalls',0)} → {a.get('aiCalls',0)} | {b.get('tap',0)} → {a.get('tap',0)} | {s(b.get('tGood'))} → {s(a.get('tGood'))} | {s(b['tDone'])} → {s(a['tDone'])} |")
print(f"| **Cộng** | | {T['b'][0]} → {T['a'][0]} | {T['b'][1]} → {T['a'][1]} | {T['b'][2]} → {T['a'][2]} | {T['b'][3]} → {T['a'][3]} | {T['b'][4]} → {T['a'][4]} | | |")
if B.get("lan_dau") and A.get("lan_dau"):
    def first(R, kind, key):
        v = sorted(r.get(key, 0) for r in R["lan_dau"] if r["kind"] == kind and r.get(key, 0) > 0)
        return f"{v[len(v)//2]/1000:.2f} (n={len(v)})" if v else "—"
    print("\n| Lần mở app đầu tiên | Trước | Sau |\n|---|---|---|")
    for kind, n in [("qr_ro", "QR rõ"), ("khong_qr", "Không QR")]:
        print(f"| {n}: ô đúng đầu tiên, giây | {first(B, kind, 'tGood')} | {first(A, kind, 'tGood')} |")
        print(f"| {n}: điền xong, giây | {first(B, kind, 'tDone')} | {first(A, kind, 'tDone')} |")
d1, d2 = B["chinh"]["doiThe"], A["chinh"]["doiThe"]; e1, e2 = B["chinh"]["suaTay"], A["chinh"]["suaTay"]
print(f"\n| Đổi thẻ khi đang đọc: lọt dữ liệu thẻ cũ | {d1['roRiTheCu']}/{d1['n']} | {d2['roRiTheCu']}/{d2['n']} |\n|---|---|---|")
print(f"| Ô vừa sửa tay không bị ghi đè | {e1['giuNguyen']}/{e1['n']} | {e2['giuNguyen']}/{e2['n']} |")
if "lo" in A and "lo" in B:
    lb, la = B["lo"]["by"]["khong_qr"], A["lo"]["by"]["khong_qr"]
    print(f"| Nhập liên tiếp {la['n']} hồ sơ: ô đúng / sai / bỏ sót | {lb['form']['dung']}/{lb['form']['sai']}/{lb['form']['trong']} | {la['form']['dung']}/{la['form']['sai']}/{la['form']['trong']} |")
print()
