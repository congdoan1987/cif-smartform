# Hướng dẫn chạy kiểm thử và đo (bản 13)

Mọi bài đo dùng **thẻ giả do máy tự vẽ, có đáp án**. Không dùng ảnh thẻ thật và không dùng nút "Thử với thẻ mẫu".

Cần có: Python 3, Playwright (`pip install playwright` rồi `playwright install chromium`).

## 1. Dựng app

    cd tools
    python3 build.py web            # ra index.html (bản GitHub)

## 2. Bộ kiểm thử chức năng (53 ca)

    python3 tools/qa/qa.py index.html index.html

## 3. Kiểm tra phần AI (không cần mạng)

Thay hàm gọi AI bằng câu trả lời giả theo đúng định dạng prompt V10. Có 17 ca: sai kiểu, chữ O trong số căn cước, ngày không có trên lịch, 2 người trong 1 ảnh, câu lệnh in trong ảnh, thẻ có QR thì không gọi AI…

    python3 tools/qa/ai_checks.py index.html

## 4. Đo toàn luồng đọc, trước và sau

    python3 tools/bench/run_flow.py ban_cu.html --n=8 --cold=5 --batch=50 --out=truoc.json
    python3 tools/bench/run_flow.py index.html  --n=8 --cold=5 --batch=50 --out=sau.json
    python3 tools/bench/so_sanh.py truoc.json sau.json > bang-truoc-sau.md

Các bài thử: QR rõ, QR hỏng, không QR, nghiêng, mờ, lóa, tối, ảnh trùng, ghép nhầm 2 người (có và không có QR), đổi thẻ khi đang đọc, sửa tay khi app còn đọc nền, và lô 50 hồ sơ.

Cách tính:

- **Hiện kết quả:** từ lúc nhận ảnh mặt trước đến khi bảng kết quả có số CCCD.
- **Đối chiếu xong:** đã đọc cả 2 mặt và mọi việc chạy nền đã xong.
- **Lần đầu:** mở app mới rồi đọc ngay thẻ đầu tiên. Lặp 5 lần mới tính.
- **Ô SAI được tự điền:** ô có sẵn giá trị khác đáp án.
- **Ô phải kiểm tra:** ô để trống hoặc ô báo vàng.

Số đo lấy trên Chromium không giao diện, máy chủ Linux 2 nhân, nên **không phải số của iPhone**. Chỉ dùng để so trước và sau trên cùng một máy.
