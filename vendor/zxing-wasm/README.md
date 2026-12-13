# zxing-wasm 3.1.9 (bộ đọc mã QR)

- Nguồn: gói npm `zxing-wasm@3.1.9` (https://github.com/Sec-ant/zxing-wasm), bản `dist/iife/reader/index.js` và `dist/reader/zxing_reader.wasm`.
- Giấy phép: zxing-wasm — MIT (Ze-Zheng Wu, xem LICENSE); bên trong là zxing-cpp — Apache-2.0 (https://github.com/zxing-cpp/zxing-cpp) và zint — BSD-3-Clause.
- `zxing_reader.wasm` SHA-256: 98354cd653ca45dd875673c34ab4b0e995672f3eda758d6ab79a1ed8b77811f1 (`tools/build.py` kiểm tra trước khi nhúng).

`tools/build.py` nhúng thẳng 2 tệp này vào `index.html` (wasm nén gzip, base64) để app chạy offline, không tải gì từ mạng.
Khi nhúng, build.py chèn thêm hàm `readBarcodesSync` (đọc đồng bộ, dùng lại đúng hàm đọc gốc của thư viện) và `__zxSetModule`;
không sửa gì khác trong mã thư viện.
