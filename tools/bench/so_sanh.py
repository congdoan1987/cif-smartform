#!/usr/bin/env python3
"""Lập bảng trước / sau từ 2 tệp kết quả run_flow.py.
Chạy: python3 tools/bench/so_sanh.py truoc.json sau.json > bang.md"""
import json, sys
B, A = (json.load(open(f, encoding="utf-8")) for f in sys.argv[1:3])
TEN = {"qr_ro": "QR rõ", "qr_hong": "QR hỏng", "khong_qr": "Không QR", "nghieng": "Nghiêng", "mo": "Mờ", "loa": "Lóa", "toi": "Tối",
       "anh_trung": "Ảnh trùng (1 ảnh cho 2 mặt)", "ghep_nham": "Ghép nhầm 2 người (không QR)", "ghep_nham_qr": "Ghép nhầm 2 người (mặt trước có QR)"}
FT = {"cccd": "Số CCCD", "nameVN": "Họ tên", "dob": "Ngày sinh", "gender": "Giới tính", "issueDate": "Ngày cấp", "expiryDate": "Hết hạn", "origin": "Quê quán", "address": "Nơi thường trú"}
s = lambda x: f"{x['median']/1000:.2f} / {x['p95']/1000:.2f}" if x.get("n") else "—"
print("## Kết quả theo bài thử (8 thẻ giả mỗi bài, 8 ô mỗi thẻ)\n")
print("| Bài thử | Khớp hoàn toàn (trước → sau) | Ô SAI được tự điền | trong đó báo xanh | Ô phải kiểm tra | Thẻ phải xác nhận 2 mặt | Hiện kết quả, giây (trung vị / p95) | Đối chiếu xong, giây (trung vị / p95) | Chặn ghép nhầm |")
print("|---|---|---|---|---|---|---|---|---|")
for k, n in TEN.items():
    b, a = B["chinh"]["by"].get(k), A["chinh"]["by"].get(k)
    if not b or not a: continue
    ch = f"{b.get('chan', 0)}/{b['n']} → {a.get('chan', 0)}/{a['n']}" if "chan" in a else "—"
    print(f"| {n} | {b['perfect']}/{b['n']} → {a['perfect']}/{a['n']} | {b['saiTuDien']} → {a['saiTuDien']} | {b['saiXanh']} → {a['saiXanh']} | {b['canKiemTra']} → {a['canKiemTra']} | {b.get('canXacNhan', 0)} → {a.get('canXacNhan', 0)} | {s(b['tShow'])} → {s(a['tShow'])} | {s(b['tDone'])} → {s(a['tDone'])} | {ch} |")
print("\n## Tỷ lệ khớp hoàn toàn từng trường (gộp các bài 1 người: QR rõ, QR hỏng, không QR, nghiêng, mờ, lóa, tối)\n")
print("| Trường | Trước: đúng / sai tự điền / trống | Sau: đúng / sai tự điền / trống |")
print("|---|---|---|")
ONE = ["qr_ro", "qr_hong", "khong_qr", "nghieng", "mo", "loa", "toi"]
for f, t in FT.items():
    def agg(R):
        d = {"dung": 0, "sai": 0, "trong": 0, "n": 0}
        for k in ONE:
            x = R["chinh"]["by"].get(k, {}).get("truong", {}).get(f)
            if not x: continue
            d["dung"] += x["dung"] + x["dung_vang"]; d["sai"] += x["SAI_XANH"] + x["sai_vang"]; d["trong"] += x["trong"]; d["n"] += sum(x.values())
        return d
    b, a = agg(B), agg(A)
    print(f"| {t} | {b['dung']}/{b['n']} ({100*b['dung']/max(1,b['n']):.0f}%) / {b['sai']} / {b['trong']} | {a['dung']}/{a['n']} ({100*a['dung']/max(1,a['n']):.0f}%) / {a['sai']} / {a['trong']} |")
print("\n## Lần đầu mở app và các lần sau\n")
def first(R, kind, key):
    v = sorted(r[key] for r in R["lan_dau"] if r["kind"] == kind and r[key] > 0)
    return f"{v[len(v)//2]/1000:.2f} (n={len(v)})" if v else "—"
print("| | Trước | Sau |\n|---|---|---|")
for kind, n in [("qr_ro", "QR rõ"), ("khong_qr", "Không QR")]:
    print(f"| Lần đầu — {n}: hiện kết quả, giây (trung vị) | {first(B, kind, 'tShow')} | {first(A, kind, 'tShow')} |")
    print(f"| Lần đầu — {n}: đối chiếu xong, giây (trung vị) | {first(B, kind, 'tDone')} | {first(A, kind, 'tDone')} |")
    print(f"| Các lần sau — {n}: hiện (trung vị / p95) — xong (trung vị / p95) | {s(B["chinh"]["by"][kind]["tShow"])} — {s(B['chinh']['by'][kind]['tDone'])} | {s(A["chinh"]["by"][kind]["tShow"])} — {s(A['chinh']['by'][kind]['tDone'])} |")
if "lo" in A and "lo" in B:
    lb, la = B["lo"]["by"]["khong_qr"], A["lo"]["by"]["khong_qr"]
    print(f"\n## Lô 50 hồ sơ liên tiếp (không QR, ảnh tốt)\n\n| | Trước | Sau |\n|---|---|---|")
    print(f"| Khớp hoàn toàn | {lb['perfect']}/50 | {la['perfect']}/50 |\n| Ô sai được tự điền (báo xanh) | {lb['saiTuDien']} ({lb['saiXanh']}) | {la['saiTuDien']} ({la['saiXanh']}) |")
    print(f"| Ô phải kiểm tra | {lb['canKiemTra']} | {la['canKiemTra']} |\n| Đối chiếu xong, giây (trung vị / p95) | {s(lb['tDone'])} | {s(la['tDone'])} |")
print("\n## Đổi thẻ khi đang đọc, sửa tay khi đang đọc\n")
print(f"| | Trước | Sau |\n|---|---|---|\n| Đổi thẻ giữa chừng: lỗi / lọt dữ liệu thẻ cũ / ra đúng thẻ mới | {B['chinh']['doiThe']['loi']} / {B['chinh']['doiThe']['roRiTheCu']} / {B['chinh']['doiThe']['dungTheMoi']} trên {B['chinh']['doiThe']['n']} | {A['chinh']['doiThe']['loi']} / {A['chinh']['doiThe']['roRiTheCu']} / {A['chinh']['doiThe']['dungTheMoi']} trên {A['chinh']['doiThe']['n']} |")
print(f"| Ô người dùng vừa sửa không bị kết quả muộn ghi đè | {B['chinh']['suaTay']['giuNguyen']}/{B['chinh']['suaTay']['n']} | {A['chinh']['suaTay']['giuNguyen']}/{A['chinh']['suaTay']['n']} |")
