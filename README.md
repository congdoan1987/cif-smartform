# ĐĂNG KÝ CIF&TK THEO LÔ Smartform (bản web)

Mở bằng Safari: https://congdoan1987.github.io/cif-smartform/

- Quét mã QR CCCD liên tục bằng camera, chụp 2 mặt thẻ, tạo bản A4, xuất Excel mẫu CIF.
- Mẫu Excel CIF được **mã hoá**: lần đầu mở, nhập mã mở khoá (hoặc chọn tệp mẫu .xlsx có trong máy).
- Đọc bằng AI: cần nhập khóa API Anthropic riêng trong ⚙ Cài đặt.
- Dữ liệu khách chỉ lưu trên điện thoại, không gửi lên đây.

## Sửa app (dành cho người phát triển)

Sửa **một nơi duy nhất**: `src/index.src.html`, rồi tạo lại 2 bản:

- Bản web (trang này): `python3 tools/build.py web` → `index.html`
- Bản chạy trong Claude: `python3 tools/build.py claude MAU.b64 claude.html` (tệp mẫu CIF gốc `.b64` giữ riêng, không đưa lên đây)

Khối chỉ dành cho một bản nằm giữa `#@claude … #@end` hoặc `#@web … #@end`.
