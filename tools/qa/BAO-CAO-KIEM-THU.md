# BÁO CÁO BÀN GIAO — KBACDOAN- SMARTFORM bản 11 (18/12/2026)

Tất cả số liệu dưới đây là **kết quả chạy thực tế** trong môi trường thử (Chrome trên Linux, máy 2 nhân, giả lập iPhone 14 Pro Max), dùng **dữ liệu giả**. Không có số liệu nào được ước đoán.

## 1. Lỗi đã sửa ở bản 11

| # | Mức | Lỗi | Nguyên nhân gốc | Cách sửa |
|---|---|---|---|---|
| 1 | **Cao (độ chính xác)** | Địa chỉ đúng bị tự đổi sang địa danh khác: "Xã Đăk Hring" → "Đăk Rong", "Thôn Hợp Thành" → "Hợp Thịnh", "Thôn Tuy An" → "Tú An" | Bộ sửa địa danh thay chữ đọc được bằng địa danh gần giống nhất trong danh sách, kể cả khi chữ đọc được đã đúng chính tả | Chỉ sửa khi có căn cứ: âm tiết đã đúng chính tả thì giữ; chữ lạ chỉ sửa khi lệch đúng 1 ký tự |
| 2 | **Cao (độ chính xác)** | Họ tên đúng bị đổi: "Huỳnh Mỹ Thảo" → "Huỳnh My Thảo" | Danh sách âm tiết tên thường gặp thiếu "Mỹ" và 25 âm tiết khác (Thúy, Huyền, Bích, Vân, Nguyệt…) nên bị thay bằng cách viết khác | Bổ sung 26 âm tiết; vẫn giữ việc sửa chữ thiếu dấu ("Thi"→"Thị", "Hông"→"Hồng") |
| 3 | Trung bình | Thiếu Ngày cấp khi nhãn "Ngày, tháng, năm" đọc méo dù con số ngày đọc đúng | Chỉ nhận ngày cấp khi khớp được nhãn | Dự phòng: lấy ngày hợp lệ (2012 → hôm nay) trong dòng chữ mặt sau, đánh dấu **VÀNG** để xác nhận |
| 4 | Thấp | "Xã Ea Kao TP Buôn Ma Thuột" mất dấu phẩy; "TP Quy Nhơn" thành "TP, Quy Nhơn" | Bộ tách địa chỉ không coi "TP", "TX" là cấp hành chính | Thêm TP / TX / TT |
| 5 | Thấp (trải nghiệm) | Xoá nhầm hồ sơ không lấy lại được | Không có hoàn tác | Thanh **Hoàn tác** 8 giây sau khi xoá: trả lại hồ sơ đúng vị trí, kèm bản A4 |
| 6 | Thấp (bảo mật) | "Xóa tất cả" còn để lại bản nháp đang nhập và ảnh thẻ đang chờ | Chỉ xoá hồ sơ và A4 | Xoá thêm bản nháp, ảnh chờ đọc, kết quả đọc |
| 7 | Thấp | Bản Claude: camera bị chặn hiện mã "NotAllowedError" | In thẳng mã lỗi trình duyệt | Câu tiếng Việt + hướng dùng nút Chụp ảnh thẻ |

Các lỗi đã sửa ở bản 10 (cùng đợt kiểm thử): chèn công thức vào CSV, khôi phục tệp sai cấu trúc, cảnh báo trùng họ tên + ngày sinh, thông báo AI lỗi bị che, câu lỗi camera tiếng Anh, nút nhỏ / thiếu nhãn.

## 2. Độ chính xác dữ liệu (bộ dữ liệu giả có đáp án)

Bộ dữ liệu: 50 thẻ giả 2 mặt (họ tên, địa chỉ tiếng Việt có dấu thật của Gia Lai, Bình Định, Đắk Lắk, Kon Tum; 3 dòng MRZ đúng chuẩn và số kiểm tra), chụp giả lập ở 5 điều kiện: **tốt, nghiêng + phối cảnh, mờ, tối, lóa** (mỗi điều kiện 10 thẻ). Đọc bằng bộ đọc **offline** của app (không AI), so với đáp án.

### 2a. Đọc chữ (không có mã QR) — trước và sau

| Chỉ số | Bản 9 (trước) | Bản 11 (sau) |
|---|---|---|
| Hồ sơ đúng **toàn bộ** 8 trường | 7/50 (14%) | **31/50 (62%)** |
| **Sai nhưng app báo XANH** (nguy hiểm nhất) | 0 | **0** |
| Hồ sơ cần người kiểm tra (có trường VÀNG / trống) | 43 | 19 |
| Thời gian 2 mặt: trung bình / P95 | 5.8 s / 8.4 s | 6.0 s / 8.8 s |

| Trường | Bản 9 đúng | Bản 11 đúng | Bản 11: sai báo vàng | Bản 11: trống |
|---|---|---|---|---|
| Số CCCD | 50/50 | **50/50** | 0 | 0 |
| Họ và tên | 43/50 | **48/50** | 2 | 0 |
| Ngày sinh | 50/50 | **50/50** | 0 | 0 |
| Giới tính | 50/50 | **50/50** | 0 | 0 |
| Ngày cấp | 38/50 | **48/50** | 0 | 2 |
| Ngày hết hạn | 50/50 | **50/50** | 0 | 0 |
| Quê quán | 22/50 | **37/50** | 8 | 5 |
| Nơi thường trú | 14/50 | **40/50** | 10 | 0 |

| Điều kiện ảnh | Bản 9: đúng toàn bộ | Bản 11: đúng toàn bộ |
|---|---|---|
| Tốt | 1/10 | 10/10 |
| Nghiêng + phối cảnh | 2/10 | 10/10 |
| Mờ | 3/10 | 6/10 |
| Tối | 1/10 | 4/10 |
| Lóa | 0/10 | 1/10 |

Lỗi còn lại (đều được báo **VÀNG**, không có ca sai-báo-xanh): dấu nhỏ bị nhầm khi ảnh mờ/tối ("Đăk" ↔ "Đắk", "Thành" ↔ "Thanh"), một ký tự trong tên xã đọc nhầm ("Ea Kao" → "Ea Kac"), ảnh lóa che chữ. Số CCCD, ngày sinh, giới tính, ngày hết hạn đúng 50/50 nhờ đối chiếu 3 dòng MRZ có số kiểm tra.

### 2b. Mặt trước có mã QR (bản 11)

| Chỉ số | Kết quả |
|---|---|
| Hồ sơ đúng toàn bộ (6 trường có trong QR) | 43/50 (86%) |
| Sai nhưng báo xanh | 0 |
| Thời gian trung bình / P95 | 0.9 s / 4.7 s |
| Theo điều kiện (đúng toàn bộ) | Tốt 10/10, Nghiêng + phối cảnh 10/10, Mờ 3/10, Tối 10/10, Lóa 10/10 |

Ảnh **mờ** làm mã QR nhỏ không đọc được → app tự chuyển sang đọc chữ (chậm hơn, thiếu Ngày cấp vì bài đo chỉ chụp mặt trước). Bộ đo QR riêng (80 ảnh ở nhiều khoảng cách): 65/80 đọc được, **0 đọc sai**.

## 3. Hiệu năng trước / sau (cùng máy, cùng kịch bản)

| Chỉ số | Mục tiêu | Bản 9 | Bản 11 |
|---|---|---|---|
| Mở app (đến khi dùng được) | < 2 s | 179 ms | 173 ms |
| Đọc QR trên ảnh chụp rõ | < 1 s | 29 ms | 29 ms |
| Đọc chữ offline 1 mặt (trung vị) | < 3 s | 2397 ms | 2458 ms |
| Phản hồi chuyển tab | < 100 ms | 1.2 ms | 1.3 ms |
| Hiện danh sách 1000 hồ sơ | — | 128 ms | 136 ms |
| Tìm trong 1000 hồ sơ | < 100 ms | 2 ms | 3 ms |
| Bộ nhớ JS sau 1000 hồ sơ | — | 19 MB | 20 MB |

Bản 11 không làm chậm app (các tối ưu tốc độ lớn đã có từ bản 9: bỏ dò QR / nắn thẻ lặp, đọc 1 lượt khi có AI). Xuất Excel 1000 hồ sơ ≈ 4,5 s (tự chia 2 tệp × 500 khách theo giới hạn mẫu CIF). Số đo trên iPhone thật sẽ khác.

## 4. Kết quả kiểm thử chức năng (53 ca × 2 bản)

| Mã | Nhóm | Ca kiểm thử | Bản GitHub | Bản Claude |
|---|---|---|---|---|
| F01 | Functional | Mở app: không lỗi JS, hiện phiên bản, 4 tab hoạt động | PASS | PASS |
| F02 | Functional | Nhập tay hồ sơ hợp lệ -> Lưu -> có trong danh sách | PASS | PASS |
| F03 | Functional | Tên không dấu tự sinh từ họ tên | PASS | PASS |
| F04 | Functional | Sửa hồ sơ -> cập nhật, không tạo dòng mới | PASS | PASS |
| F05 | Functional | Xoá hồ sơ: Huỷ thì giữ, Đồng ý thì xoá | PASS | PASS |
| F06 | Functional | Đọc QR từ ảnh thư viện -> điền đúng biểu mẫu | PASS | PASS |
| F07 | Functional | Xuất CSV: đúng số dòng, có tiêu đề, UTF-8 | PASS | PASS |
| F08 | Functional | Xuất Excel mẫu CIF: tệp .xlsx mở được, đủ khách, đúng số CCCD | PASS | PASS |
| F09 | Functional | Sao lưu JSON -> khôi phục sang máy mới (phiên sạch) đủ hồ sơ | PASS | PASS |
| F10 | Functional | Quét QR -> Lưu -> tự tạo bản A4 -> tải PDF A4 | PASS | PASS |
| B01 | Boundary | Số CCCD 11 số / có chữ cái -> không cho lưu | PASS | PASS |
| B02 | Boundary | Ngày không tồn tại (30/02, 31/04) -> báo lỗi, không lưu âm thầm | PASS | PASS |
| B03 | Boundary | Ngày 29/02 năm nhuận (2000) hợp lệ; 29/02/2001 không hợp lệ | PASS | PASS |
| B04 | Boundary | Họ tên rất dài (300 ký tự) -> lưu được, danh sách không tràn ngang | PASS | PASS |
| B05 | Boundary | Ngày sinh ở tương lai / ngày cấp trước ngày sinh -> có cảnh báo | PASS | PASS |
| B06 | Boundary | Hết hạn 'KHÔNG THỜI HẠN' được chấp nhận | PASS | PASS |
| B07 | Boundary | Số điện thoại: 9 số / có chữ -> cảnh báo; 10 số hợp lệ | PASS | PASS |
| N01 | Negative | Bỏ trống họ tên -> báo, không lưu | PASS | PASS |
| N02 | Negative | Biểu mẫu trống hoàn toàn -> báo, không lưu | PASS | PASS |
| N03 | Negative | Khôi phục tệp không phải JSON -> báo lỗi, dữ liệu cũ còn nguyên | PASS | PASS |
| N04 | Negative | Khôi phục JSON sai cấu trúc (null, số, mảng rác, CCCD sai) -> bỏ qua an toàn | PASS | PASS |
| N05 | Negative | Chọn tệp không phải ảnh (txt) làm ảnh thẻ -> báo, không treo | PASS | PASS |
| N06 | Negative | Ảnh JPEG hỏng (cắt cụt) -> báo lỗi, không treo | PASS | PASS |
| N07 | Negative | Chèn mã độc vào họ tên (XSS) -> hiển thị dạng chữ, không chạy mã | PASS | PASS |
| N08 | Negative | Ký tự công thức đầu tên (=, +, @) khi xuất CSV -> bị vô hiệu (chống CSV injection) | PASS | PASS |
| D01 | Duplicate | Lưu trùng số CCCD -> hỏi; Huỷ không tạo dòng; Cập nhật giữ 1 dòng | PASS | PASS |
| D02 | Duplicate | Trùng họ tên + ngày sinh, khác CCCD -> cảnh báo 'có thể trùng' | PASS | PASS |
| D03 | Duplicate | Khôi phục cùng 1 tệp sao lưu 2 lần -> không nhân đôi | PASS | PASS |
| C01 | Rapid | Bấm Lưu 5 lần liên tục rất nhanh -> chỉ 1 hồ sơ | PASS | PASS |
| C02 | Rapid | Chuyển tab 60 lần liên tục -> không lỗi | PASS | PASS |
| C03 | Rapid | Nạp 6 ảnh QR liền nhau (chọn nhiều ảnh 1 lúc) -> lưu đủ 6, không trùng | PASS | PASS |
| R01 | Reload | Đang nhập dở -> tải lại trang -> khôi phục bản nháp | PASS | PASS |
| R02 | Reload | Lưu 3 hồ sơ -> tải lại -> còn đủ 3 (IndexedDB) | PASS | PASS |
| R03 | Reload | Mất mạng (bản GitHub đã cài) -> tải lại vẫn mở được app | CHƯA KIỂM THỬ | CHƯA KIỂM THỬ |
| R04 | Network | AI lỗi mạng giữa chừng -> rơi về đọc offline, báo rõ, không treo | PASS | PASS |
| P01 | Performance | 1000 hồ sơ: hiển thị danh sách, tìm kiếm, sao lưu, khôi phục trong thời gian chấp nhận được | PASS | PASS |
| P02 | Performance | Xuất Excel/CSV 1000 hồ sơ | PASS | PASS |
| CP01 | Compatibility | 5 cỡ màn hình: không tràn ngang ở cả 4 tab và hộp thoại | PASS | PASS |
| U01 | Usability | Nút bấm đủ lớn (>=44px) và có nhãn; ô nhập có nhãn; chữ >= 12px | PASS | PASS |
| I01 | Integration | Lô: hồ sơ vào đúng lô; xuất CSV/ sao lưu chỉ lấy lô đang chọn; tên tệp có tên lô | PASS | PASS |
| I02 | Integration | Hồ sơ lưu xong -> kiểm tra CIF (tab danh sách) không báo lỗi giả | PASS | PASS |
| F11 | Functional | Bấm lần lượt mọi nút đang hiện trên 4 tab + Cài đặt: không lỗi JS, nút nào cũng có phản hồi | PASS | PASS |
| E01 | End-to-end | Quy trình đủ: tạo lô -> quét 3 thẻ QR -> sửa SĐT -> xuất CSV lô -> sao lưu -> xoá hết -> khôi phục -> A4 PDF | PASS | PASS |
| C04 | Rapid | Chụp lại mặt trước 3 lần liên tiếp khi đang đọc -> chỉ giữ kết quả ảnh cuối, không treo | PASS | PASS |
| N09 | Negative | Tệp sao lưu rất lớn (5 MB rác) / tệp rỗng -> báo, không treo | PASS | PASS |
| S01 | Security | Không gửi dữ liệu ra mạng khi chưa bật AI (quét + lưu + xuất) | PASS | PASS |
| S02 | Security | Khoá API AI không lưu bền trên máy (chỉ phiên), không xuất hiện trong tệp sao lưu | PASS | PASS |
| F12 | Functional | Xoá rồi bấm Hoàn tác -> hồ sơ trở lại đúng vị trí, kèm bản A4; sau tải lại vẫn còn | PASS | PASS |
| SC01 | Stress | Quy mô 10 / 50 / 100 / 500 / 1000 hồ sơ: lưu, hiển thị, tìm, sao lưu, khôi phục, CSV | PASS | PASS |
| CAM01 | Negative | Camera bị từ chối quyền -> báo rõ cách cấp quyền + gợi ý cách khác, không treo | PASS | PASS |
| X01 | Excel | Excel mẫu CIF: số CCCD / điện thoại giữ số 0 đầu, là ô chữ (không dạng khoa học), đủ dòng, tiếng Việt đúng | PASS | PASS |
| S03 | Security | Console không ghi số CCCD / họ tên khách hàng khi quét, lưu, xuất | PASS | PASS |
| S04 | Security | Xoá tất cả -> sạch hồ sơ, bản A4, bản nháp, ảnh thẻ đang chờ | PASS | PASS |

**Tổng:** bản GitHub 52 PASS / 0 FAIL / 1 chưa kiểm thử; bản Claude 52 PASS / 0 FAIL / 1 chưa kiểm thử. Bằng chứng từng ca: `tools/qa/ket-qua-*.json` (chạy lại bằng `python3 tools/qa/qa.py index.html`).

Ngoài bộ trên: căn khung A4 39/39 lệch < 0,5 mm; thẻ chụp dọc / lộn ngược xoay đúng 28/28; ca MRZ khó (năm đọc nhầm, hạn rác) đúng; 53–54 nút đều gọi hàm thật.

## 5. Chưa kiểm chứng được (giới hạn môi trường)

| Hạng mục | Lý do | Cách kiểm |
|---|---|---|
| Safari trên iPhone thật, camera sau iPhone | Môi trường chỉ có Chrome, không có điện thoại | Anh dùng thử, gửi ảnh màn hình (che dữ liệu khách) |
| Microsoft Edge, Windows 10/11, Android, webcam Logitech C270 | Không có thiết bị | Edge dùng cùng nhân Chromium với Chrome đã thử; cần thử thật |
| Ảnh chụp **thẻ thật** | Chỉ dùng dữ liệu giả theo nguyên tắc bảo mật | Thử bằng thẻ của chính anh |
| Đọc bằng AI thật (Claude) | Không gọi AI thật khi kiểm thử | Đã thử luồng AI bằng AI giả lập (đúng / lỗi mạng) |
| Chạy khi mất mạng của bản GitHub đã cài | Chỉ bật trên https://*.github.io | Cài lên màn hình chính, bật chế độ máy bay, mở lại |
| Mở .xlsx bằng Microsoft Excel thật | Không có Excel | Đã mở bằng thư viện openpyxl: đúng số dòng, số 0 đầu, tiếng Việt |
| Đo CPU / RAM trên điện thoại | Chỉ đo được RAM JS trong Chrome | — |

## 6. Hạn chế còn tồn tại

- Đọc chữ offline vẫn nhầm dấu nhỏ khi ảnh mờ / tối / lóa (đều báo VÀNG). Bật **AI** hoặc chụp lại rõ hơn sẽ đúng hơn; mặt có mã QR luôn đúng khi đọc được QR.
- Mã QR quá nhỏ / quá xa / quá mờ không đọc được (giới hạn vật lý của ảnh).
- Danh sách địa danh để sửa lỗi chính tả chủ yếu ở Gia Lai, Bình Định; địa danh tỉnh khác không có trong danh sách sẽ được giữ nguyên như đọc được (an toàn, nhưng không được sửa lỗi).
- Mẫu CIF nhận tối đa 500 khách mỗi tệp — app tự chia tệp.
