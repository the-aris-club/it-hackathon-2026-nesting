# Cải thiện thuật toán tìm số bộ

Nhánh `algo-improve`, tách từ `2b3d5ad`. Kết quả nghiên cứu nội bộ, không phải điểm BTC.

## 1. Vấn đề phát hiện được

Chiến lược adaptive cũ chia đôi khoảng `[lower, upper]` với `upper` là cận diện tích. Cận này rất lỏng với xếp rập bất quy tắc (nghiệm hiện tại chỉ đạt 75–82% cận), nên các lần thử mục tiêu cao gần như chắc chắn thất bại mà vẫn đốt tới 20 giây mỗi lần. Khi khoảng khép lại, vòng lặp dừng và trả về ngay, dù mới dùng 24–66 giây trong ngân sách 96 giây (10 case phát triển, đo trên Mac). Trong khi đó, thử trực tiếp mục tiêu `n+1` một lần với hạn 60 giây đạt thêm bộ trên **6/10 case** (xem mục 4).

## 2. Cách đo

- Tập con phát triển cố định (10 case): `set_000000`, `set_000001`, `set_000003`, `set_000004`, `set_000005`, `set_000006`, `set_000007`, `set_000009`, `set_000010`, `set_000011`.
- Ngân sách 96 giây tìm kiếm mỗi case (`nesting.batch --limit 120`), chạy 3 case song song trên Mac 10 nhân. Một worker khác chạy song song trên cùng máy nên thời gian tường có thể nhiễu; số bộ và tính hợp lệ là số đo chính.
- Mọi nghiệm đều qua `nesting.validate` trước khi được tính.

## 3. Thay đổi

`nesting/optimize_worker.py`:

- Giai đoạn bracket dùng hạn 8 giây mỗi lần thử để nhanh chóng có `lower` gần đúng.
- Giữ 70% thời gian còn lại cho **biên**: thử `lower+1` với hạn lớn (50 giây, tăng dần tối đa 60 giây sau mỗi lần thất bại); mỗi lần thành công lại leo tiếp.
- Thất bại ở biên không kết luận bất khả thi; checkpoint vẫn là nghiệm hợp lệ tốt nhất.
- Biến môi trường `NESTING_TRACE` ghi một dòng JSON cho mỗi lần thử để phân tích ngoại tuyến (không bắt buộc).

`tools/frontier_probe.py` là công cụ thử nghiệm: dựng instance mục tiêu cố định như `nesting.packing.pack` nhưng đổi được objective, gap, số bin và truyền tham số cho PackingSolver, rồi kiểm tra certificate bằng `nesting.validate`.

## 4. Kết quả

### So trước/sau ở cùng ngân sách 96 giây

| Case | Chiến lược cũ | Chiến lược biên |
|---|---:|---:|
| set_000000 | 29 | 29 |
| set_000001 | 22 | **23** |
| set_000003 | 16 | 16 |
| set_000004 | 14 | 14 |
| set_000005 | 21 | 21 |
| set_000006 | 15 | 15 |
| set_000007 | 14 | 14 |
| set_000009 | 25 | 25 |
| set_000010 | 21 | 21 |
| set_000011 | 9 | 9 |
| **Tổng** | **186** | **187** |

Một lượt riêng trên 5 case (`set_000000/6/9/10/11`) trước đó: 99 → 101 (thêm bộ ở `set_000009` và `set_000010`). Lượt chạy đầy đủ sau đó chỉ đạt 99 trên đúng 5 case này: lần thử ở biên là **ngẫu nhiên**, nên hai lượt không lặp lại nhau. Kỳ vọng thực tế là `+1` đến `+2` bộ trên 10 case, không phải một con số cố định.

### Thử trực tiếp mục tiêu `n+1` một lần, hạn 60 giây

Đạt: `set_000000` (30 bộ), `set_000001` (23), `set_000005` (22), `set_000007` (15), `set_000009` (26), `set_000010` (22). Không đạt trong 60 giây: `set_000003`, `set_000004`, `set_000006`, `set_000011`.

Thời điểm thành công rải từ 12 đến 36 giây, nên một lần thử 50–60 giây mới đủ cho phần lớn case; ngân sách 96 giây vừa đủ một lần thử như vậy sau khi bracket.

## 5. Hướng đã thử và không cải thiện

- Trước đó (không lặp lại): tăng ngân sách 150 giây, polish, descending, Sparrow cấu hình mạnh hơn – 0/10 case.
- Cấu hình PackingSolver ở biên, 40 giây, trên `set_000006` (n+1 = 16) và `set_000011` (n+1 = 10): `not-anytime`, `use-tree-search-relative-positions`, `use-tree-search-maximal-spaces`, `use-tree-search-periodic-packing`, `reduce=false`, `seed=1` – không thêm bộ nào.
- Objective khác ở biên: `open-dimension-x`, `bin-packing-with-leftovers`, và bin-packing 2 bin (mở khoá column generation / value correction) – không thêm bộ nào. `open-dimension-x` đạt 26 bộ cho `set_000009` trong 40 giây, tương đương feasibility.
- Khe 1.0 mm thay vì 1.001 và approximation ratio 0.01 – không thêm bộ nào.

Bằng chứng số: `evidence/algo-improve/summary.json` và các thư mục con `current-96s`, `frontier-70-96s-full` (kèm trace), `frontier-60s`, `config-screen`, `objective-screen`, `bins-screen`, `gap-approx-screen`.

## 6. Hạn chế

- PackingSolver chạy Anytime đa luồng nên kết quả không tất định; chênh lệch ±1 bộ giữa các lượt là bình thường.
- Mẫu 10 case, một máy, có tải nền từ worker khác; chưa đánh giá trên toàn bộ 800 case phát triển.
- Chưa chứng minh tối ưu: không có case nào được solver chứng minh bất khả thi ở `n+1`.
- Checker nội bộ không phải checker BTC.

## 7. Việc nên làm tiếp

- Khi chấm chỉ chạy một case tại một thời điểm, chạy song song 2–3 lần thử ở biên với seed khác nhau và giữ nghiệm đầu tiên hợp lệ (cần giới hạn luồng cho từng tiến trình).
- Dùng sát giới hạn 2 phút ở môi trường chấm (`--seconds` lớn hơn 96) để biên có trọn 60–80 giây.
- Đánh giá lại trên 20–30 case phát triển để giảm nhiễu trước khi chốt.

## 8. Tái lập

```sh
# So sánh ở 96 giây (3 case song song)
python -m nesting.batch --limit 120 --engine adaptive --binary <binary> data/training/train/set_000000.json
# Thử biên trực tiếp
python tools/frontier_probe.py --case set_000006.json --target 16 --seconds 60 --binary <binary>
# Dựng lại summary bằng chứng
python tools/build_evidence_summary.py
```
