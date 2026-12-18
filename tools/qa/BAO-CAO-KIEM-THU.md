# Báo cáo kiểm thử — KBACDOAN- SMARTFORM bản 10 (18/12/2026)

Chạy tự động bằng `tools/qa/qa.py` (Playwright, Chrome giả lập iPhone 14 Pro Max), mỗi ca một phiên trình duyệt sạch, dữ liệu giả.

| Mã | Nhóm | Ca kiểm thử | Bản GitHub | Bản Claude | Bằng chứng (bản GitHub) |
|---|---|---|---|---|---|
| F01 | Functional | Mở app: không lỗi JS, hiện phiên bản, 4 tab hoạt động | PASS | PASS | ver=18/12/2026 (bản 10) • đọc QR: zxing (bộ  errs=[] |
| F02 | Functional | Nhập tay hồ sơ hợp lệ -> Lưu -> có trong danh sách | PASS | PASS | n=1 rec=['Trần Văn Bình', '064088004321', '19880101'] toasts=['Đã lưu: Trần Văn Bình'] |
| F03 | Functional | Tên không dấu tự sinh từ họ tên | PASS | PASS | noAccent='DINH THI ON' |
| F04 | Functional | Sửa hồ sơ -> cập nhật, không tạo dòng mới | PASS | PASS | n=1 phone=0912345678 |
| F05 | Functional | Xoá hồ sơ: Huỷ thì giữ, Đồng ý thì xoá | PASS | PASS | sau Huỷ=2 sau Xoá=1 sau tải lại=1 |
| F06 | Functional | Đọc QR từ ảnh thư viện -> điền đúng biểu mẫu | PASS | PASS | fields=['064195012345', 'Nguyễn Thị Hồng Nhung', '19950815', '230123456', '20210720'] |
| F07 | Functional | Xuất CSV: đúng số dòng, có tiêu đề, UTF-8 | PASS | PASS | Tong_Hop_Du_Lieu_CCCD_20261218_2221.csv dòng=6 bom=False |
| F08 | Functional | Xuất Excel mẫu CIF: tệp .xlsx mở được, đủ khách, đúng số CCCD | PASS | PASS | Mau_mo_CIF_V8_KH_moi_7_KH_20261218_2221.xlsx có 7/7 số CCCD |
| F09 | Functional | Sao lưu JSON -> khôi phục sang máy mới (phiên sạch) đủ hồ sơ | PASS | PASS | Sao_luu_CCCD_10_KH_20261218_2221.json khôi phục=10/10 toast=['Đã khôi phục 10 hồ sơ.'] |
| F10 | Functional | Quét QR -> Lưu -> tự tạo bản A4 -> tải PDF A4 | PASS | PASS | a4=1 NGUYEN_THI_HONG_NHUNG_064195012345.pdf head=b'%PDF-' |
| B01 | Boundary | Số CCCD 11 số / có chữ cái -> không cho lưu | PASS | PASS | số hồ sơ sau mỗi lần=[0, 0, 0] maxlength=12 |
| B02 | Boundary | Ngày không tồn tại (30/02, 31/04) -> báo lỗi, không lưu âm thầm | PASS | PASS | n=0 cảnh báo=có '\n    \n      Còn 4 lỗi:\n- Ngày sinh "19900230" không hợp lệ (YYYYMMDD).\n- Ngày cấp "20210431" không hợp lệ (YYYYMMDD).\n- ' [] |
| B03 | Boundary | Ngày 29/02 năm nhuận (2000) hợp lệ; 29/02/2001 không hợp lệ | PASS | PASS | [True, False, False, True, False] |
| B04 | Boundary | Họ tên rất dài (300 ký tự) -> lưu được, danh sách không tràn ngang | PASS | PASS | tràn ngang=0px |
| B05 | Boundary | Ngày sinh ở tương lai / ngày cấp trước ngày sinh -> có cảnh báo | PASS | PASS | '\n    \n      Còn 6 lỗi:\n- Số thứ 4 (0) cho biết sinh năm 1900–1999, nhưng ngày sinh là 01/01/2030 — sai số CCCD hoặc ngày sinh.\n- Số thứ 5–6 ' |
| B06 | Boundary | Hết hạn 'KHÔNG THỜI HẠN' được chấp nhận | PASS | PASS | exp='KHÔNG THỜI HẠN' |
| B07 | Boundary | Số điện thoại: 9 số / có chữ -> cảnh báo; 10 số hợp lệ | PASS | PASS | 9 số cảnh báo/lưu=True chữ=True 10 số=True |
| N01 | Negative | Bỏ trống họ tên -> báo, không lưu | PASS | PASS | ['Vui lòng nhập Họ và tên'] |
| N02 | Negative | Biểu mẫu trống hoàn toàn -> báo, không lưu | PASS | PASS | ['Vui lòng nhập Họ và tên'] |
| N03 | Negative | Khôi phục tệp không phải JSON -> báo lỗi, dữ liệu cũ còn nguyên | PASS | PASS | ['Tệp không đúng định dạng sao lưu (.json).'] errs=[] |
| N04 | Negative | Khôi phục JSON sai cấu trúc (null, số, mảng rác, CCCD sai) -> bỏ qua an toàn | PASS | PASS | số hồ sơ sau từng tệp=[0, 0, 0, 1, 1] lỗi=[] |
| N05 | Negative | Chọn tệp không phải ảnh (txt) làm ảnh thẻ -> báo, không treo | PASS | PASS | status='Không đọc được ảnh vừa chụp — chụp lại giúp.' toasts=['Không đọc được ảnh này — chụp lại giúp'] errs=[] |
| N06 | Negative | Ảnh JPEG hỏng (cắt cụt) -> báo lỗi, không treo | PASS | PASS | status='Chưa đọc được dữ liệu từ ảnh (3.5 giây). Hãy chụp lại gần hơn, thẳng, đủ sáng.' đang đọc=False errs=[] |
| N07 | Negative | Chèn mã độc vào họ tên (XSS) -> hiển thị dạng chữ, không chạy mã | PASS | PASS | xss=0 img chèn=0 |
| N08 | Negative | Ký tự công thức đầu tên (=, +, @) khi xuất CSV -> bị vô hiệu (chống CSV injection) | PASS | PASS | dòng nguy hiểm=[] |
| D01 | Duplicate | Lưu trùng số CCCD -> hỏi; Huỷ không tạo dòng; Cập nhật giữ 1 dòng | PASS | PASS | hỏi=True sau Huỷ=1 sau Cập nhật=1 phone=0987654321 |
| D02 | Duplicate | Trùng họ tên + ngày sinh, khác CCCD -> cảnh báo 'có thể trùng' | PASS | PASS | ⚠ Có thể trùng: Nguyễn Văn Aab Thử • 064088000001 (trùng HỌ TÊN và NGÀY SINH, dòng 1, lưu lúc 18/12/ |
| D03 | Duplicate | Khôi phục cùng 1 tệp sao lưu 2 lần -> không nhân đôi | PASS | PASS | n=5 |
| C01 | Rapid | Bấm Lưu 5 lần liên tục rất nhanh -> chỉ 1 hồ sơ | PASS | PASS | số hồ sơ=1 |
| C02 | Rapid | Chuyển tab 60 lần liên tục -> không lỗi | PASS | PASS | errs=[] |
| C03 | Rapid | Nạp 6 ảnh QR liền nhau (chọn nhiều ảnh 1 lúc) -> lưu đủ 6, không trùng | PASS | PASS | lưu=6 khác nhau=6 toasts=['Đã tạo bản A4 từ ảnh thư viện — ảnh nhạt màu như bản phô tô, đối chiếu thẻ gốc trước khi ký'] |
| R01 | Reload | Đang nhập dở -> tải lại trang -> khôi phục bản nháp | PASS | PASS | sau tải lại=['Nháp Văn Dở', '064088007777'] |
| R02 | Reload | Lưu 3 hồ sơ -> tải lại -> còn đủ 3 (IndexedDB) | PASS | PASS | n=3 |
| R03 | Reload | Mất mạng (bản GitHub đã cài) -> tải lại vẫn mở được app | CHƯA KIỂM THỬ | CHƯA KIỂM THỬ | service worker chỉ bật trên https://*.github.io — môi trường thử chạy http://127.0.0.1, không giả lập được |
| R04 | Network | AI lỗi mạng giữa chừng -> rơi về đọc offline, báo rõ, không treo | PASS | PASS | 2.6s status='Đã đọc xong (2.1 giây) bằng bộ đọc offline — AI: Failed to fetch. Kiểm tra kết quả bên dưới.' |
| P01 | Performance | 1000 hồ sơ: hiển thị danh sách, tìm kiếm, sao lưu, khôi phục trong thời gian chấp nhận được | PASS | PASS | {"tIns": 238, "tRender": 167, "tSearch": 3, "n": 1000, "shown": 1, "backup_s": 0.15, "backup_kb": 265, "restore_s": 0.35, "restored": 1000} |
| P02 | Performance | Xuất Excel/CSV 1000 hồ sơ | PASS | PASS | {"csv_s": 0.02, "csv_lines": 1001, "xlsx_s": 5.62, "xlsx": "Mau_mo_CIF_V8_KH_moi_500_KH_20261218_2222_phan1.xlsx", "xlsx_mo_bang_openpyxl": true, "xlsx_so_dong" |
| CP01 | Compatibility | 5 cỡ màn hình: không tràn ngang ở cả 4 tab và hộp thoại | PASS | PASS | tràn=[] |
| U01 | Usability | Nút bấm đủ lớn (>=44px) và có nhãn; ô nhập có nhãn; chữ >= 12px | PASS | PASS | {"scan": {"small": [], "nolabel": [], "tiny": []}, "form": {"small": [], "nolabel": [], "tiny": []}, "list": {"small": [], "nolabel": [], "tiny": []}, "a4": {"s |
| I01 | Integration | Lô: hồ sơ vào đúng lô; xuất CSV/ sao lưu chỉ lấy lô đang chọn; tên tệp có tên lô | PASS | PASS | csv=2 dòng, tệp Tong_Hop_Du_Lieu_CCCD_Truong_B_20261218_2223.csv; sao lưu=2 |
| I02 | Integration | Hồ sơ lưu xong -> kiểm tra CIF (tab danh sách) không báo lỗi giả | PASS | PASS | {'n': 0, 'ex': []} |
| F11 | Functional | Bấm lần lượt mọi nút đang hiện trên 4 tab + Cài đặt: không lỗi JS, nút nào cũng có phản hồi | PASS | PASS | đã bấm 36 nút; không thấy phản hồi: ['scan:▶ Bật Camera', 'form:CĂN CƯỚC CÔNG DÂNMã 318', 'list:Sửa', 'list:Sửa']; lỗi JS: [] |
| E01 | End-to-end | Quy trình đủ: tạo lô -> quét 3 thẻ QR -> sửa SĐT -> xuất CSV lô -> sao lưu -> xoá hết -> khôi phục -> A4 PDF | PASS | PASS | quét=3 vào lô=3 csv=3 sau xoá=0 khôi phục=3 sđt=['0911222333'] |
| C04 | Rapid | Chụp lại mặt trước 3 lần liên tiếp khi đang đọc -> chỉ giữ kết quả ảnh cuối, không treo | PASS | PASS | kết quả=064195012342 (mong đợi thẻ cuối 064195012342) |
| N09 | Negative | Tệp sao lưu rất lớn (5 MB rác) / tệp rỗng -> báo, không treo | PASS | PASS | n=1 toasts=['Tệp không đúng định dạng sao lưu (.json).', 'Đã khôi phục 0 hồ sơ, bỏ qua 2500001 (trùng hoặc không hợp lệ).'] |
| S01 | Security | Không gửi dữ liệu ra mạng khi chưa bật AI (quét + lưu + xuất) | PASS | PASS | yêu cầu ra ngoài: [] |
| S02 | Security | Khoá API AI không lưu bền trên máy (chỉ phiên), không xuất hiện trong tệp sao lưu | PASS | PASS | trong localStorage=False trong sao lưu=False |

## Ngoài bộ trên, chạy thêm

| Hạng mục | Kết quả |
|---|---|
| Bộ đo QR (80 ảnh chụp ở nhiều khoảng cách) | 65/80 đọc được, **0 đọc sai** (mã quá nhỏ 1,6 mô-đun: không đọc được — giới hạn vật lý) |
| Bộ đo căn khung A4 (42 ảnh) | 39/39 lệch < 0,5 mm, không lộ nền, không cắt mép |
| Bộ đo thẻ chụp dọc / lộn ngược (30 ảnh) | tìm thấy 28, xoay đúng 28/28 |
| Ca MRZ (3 dòng mã mặt sau) | đúng đủ các ca (năm đọc nhầm, hạn rác) |
| Kịch bản cũ: quét/lưu/A4, lô sửa-xoá, đặt tên tệp, giao diện | đạt cả 2 bản |
| 53–54 nút bấm có hàm xử lý thật | đạt cả 2 bản |

## Chưa kiểm thử được (giới hạn môi trường)

- iPhone thật / Safari (WebKit): môi trường chỉ có Chrome; đã giả lập kích thước và cảm ứng iPhone.
- Camera thật, ảnh thẻ thật, AI thật (Claude), bảng chia sẻ iPhone.
- Chạy khi mất mạng của bản GitHub đã cài (service worker chỉ bật trên https://*.github.io).
- Mở tệp .xlsx bằng Microsoft Excel thật (đã mở được bằng thư viện openpyxl).
