# Vòng local search trên nghiệm hợp lệ

Nhánh `local-search`, tách từ `f11d116`. Kết quả nghiên cứu nội bộ, không phải điểm BTC. Không kết luận tối ưu.

## 1. Hướng

Thay vì thử mục tiêu mù, giữ nghiệm adaptive `n` bộ đã qua `nesting.validate` rồi tìm chỗ cho thêm một bộ bằng hậu xử lý:

- **Insertion LNS**: raster hoá tấm vải (ô 10 mm), đề xuất vị trí cho từng mảnh bằng tương quan FFT với vùng trống và trường khoảng cách; mọi ứng viên được kiểm tra chính xác bằng Shapely (`STRtree` + `dwithin`), nghiệm chỉ được nhận khi `nesting.validate` chấp nhận.
- **Ruin & recreate**: khi một mảnh không chèn được, bỏ vài mảnh gần chỗ thất bại rồi chèn lại tất cả.
- **Compaction**: đẩy mảnh về phía trái để dồn vải thừa (lưới đếm được, không dựng lại).
- **Strip repack**: cắt tấm vải tại một khe dọc không mảnh nào vượt qua, bỏ các mảnh trong dải bên phải và dùng PackingSolver xếp lại các mảnh đó cộng một bộ thừa trong dải.

## 2. Kết quả

| Thí nghiệm | Trước | Sau |
|---|---:|---:|
| `set_000000` (adaptive 60 s), LNS 120 s | 31 | 31 |
| `set_000000`, LNS 120 s có compaction | 31 | 31 |
| `set_000310` (adaptive 96 s), LNS 60 s | 8 | 8 |
| `set_000000` bị gỡ còn 28 bộ, LNS 5 s | 28 | **29** |
| `set_000000` bị gỡ còn 28 bộ, LNS 90 s có compaction | 28 | 28 |
| Strip repack, dải 2400 mm (120 mảnh), 60 s | 31 | không có certificate |
| Strip repack, dải 3288 mm (312 mảnh), 60 s | 31 | không có certificate |

Cơ chế chèn hoạt động: từ nghiệm 28 bộ (bỏ đi 3 bộ) nó lấp lại được một bộ trong 5 giây khi tắt compaction. Nhưng nó không thêm được bộ nào vào nghiệm do solver tạo ra, kể cả case yếu `set_000310` (8 bộ) với 60 giây. Compaction làm kết quả tệ hơn: sau khi dồn mảnh, việc chèn thất bại, nên mặc định tắt.

## 3. Kết luận: không giữ

Tiêu chí giữ là rõ ràng tốt hơn. Không có nghiệm hợp lệ nào được cải thiện, nên `nesting/postprocess.py` và `tools/strip_repack.py` đã được gỡ; nhánh chỉ còn bằng chứng và tài liệu này. Thuật toán của nhánh giống hệt `f11d116`, nên bảng 20 case trước đó (364 bộ mỗi chiến lược qua hai lượt) vẫn áp dụng, không có bảng mới để so.

Không chạy vòng 20 case cho hậu xử lý vì nó chưa từng cải thiện một nghiệm nào trong thử nghiệm ngoại tuyến; một vòng như vậy chỉ đo nhiễu của solver.

Lý do thất bại: nghiệm của solver đã dày và "khớp" cục bộ; chèn tham lam không tái xếp được cả cụm để mở chỗ. Ruin & recreate làm tăng dần số mảnh chờ chứ không hội tụ, vì mỗi lần bỏ `k` mảnh lại phải chèn `k+1`.

## 4. Hạn chế

- Mới thử trên vài nghiệm (31, 31, 8 bộ) và một nghiệm bị gỡ nhân tạo; solver không tất định.
- LNS là tham lam, không quay lui; chưa thử simulated annealing hay tái xếp cả vùng bằng solver với warm start (PackingSolver CLI không nhận nghiệm khởi tạo).
- Không kết luận tối ưu: không case nào được chứng minh bất khả thi ở `n+1`.

## 5. Việc nên làm tiếp

- Tái xếp cả vùng bằng PackingSolver chỉ khả thi nếu có warm start hoặc nếu vùng đủ nhỏ; hiện CLI chưa hỗ trợ warm start.
- Nếu muốn theo hướng này, cần một local search có quay lui hoặc simulated annealing trên vị trí/góc, không chỉ chèn tham lam.
