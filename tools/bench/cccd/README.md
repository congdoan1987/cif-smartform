# Đo độ chính xác đọc CCCD offline (thẻ giả)

Tạo ảnh thẻ CCCD **giả** (dữ liệu bịa: tên, số, địa chỉ) theo 2 mẫu — CCCD gắn chip 2021 và Căn cước 2024 —
ở 3 mức ảnh (rõ / hơi mờ, nghiêng / rất mờ, loá), rồi cho bộ đọc offline của app đọc mặt trước + mặt sau
và so từng mục: số CCCD, họ tên, ngày sinh, giới tính, ngày cấp, hạn thẻ, quê quán, nơi thường trú.

Ảnh không có mã QR thật, nên đây là trường hợp khó nhất: phải đọc chữ in + 3 dòng MRZ.

```
npm i canvas            # một lần
tools/bench/cccd/bench.sh 8 thu1   # 8 thẻ mỗi nhóm, 6 nhóm chạy song song
```

Kết quả bản 8 (14/12/2026, 8 thẻ mỗi nhóm): ảnh rõ 128/128 mục đúng (bản 7: 111),
ảnh hơi mờ 118/128 (bản 7: 94), ảnh rất mờ 58/128 (bản 7: 56).
Thẻ giả không thay được việc thử bằng thẻ thật tại quầy.
