# Đánh giá chiến lược tìm kiếm biên cho adaptive

Nhánh `algo-improve`, tách từ `2b3d5ad`. Kết quả nghiên cứu nội bộ, không phải điểm BTC. Không kết luận tối ưu.

## 1. Bối cảnh

Chiến lược adaptive cũ chia đôi khoảng `[lower, upper]` với `upper` là cận diện tích. Cận này rất lỏng với xếp rập bất quy tắc (nghiệm chỉ đạt 75–82% cận), nên các lần thử mục tiêu cao gần như chắc chắn thất bại mà vẫn đốt tới 20 giây mỗi lần. Khi khoảng khép lại, vòng lặp dừng ngay, dù mới dùng 24–66 giây trong ngân sách 96 giây. Thử trực tiếp mục tiêu `n+1` một lần với hạn 60 giây lại đạt thêm bộ trên 6/10 case đầu tiên.

Vì vậy `optimize_worker` được đổi ở commit `c7d7723` thành: bracket nhanh (hạn 8 giây/lần), giữ 70% thời gian cho biên, hạn tăng dần sau thất bại và leo tiếp sau thành công. Trên 10 case phát triển đầu tiên chiến lược này cho 187 bộ so với 186 của chiến lược cũ; một lượt riêng trên 5 case cho 99 → 101. Mẫu nhỏ và được chọn từ bằng chứng cũ nên đánh giá lại dưới đây mới là căn cứ chính.

## 2. Giao thức đánh giá lại

- 20 case phát triển cố định, chọn `sorted(development)[::40]` từ `data/splits.json`; danh sách ghi ở `evidence/algo-improve/rounds/cases-20.txt`. Không dùng tập giữ riêng.
- Ngân sách 96 giây tìm kiếm mỗi case (`nesting.batch --limit 120`), 3 case song song, Mac 10 nhân. Một worker khác chạy song song trên cùng máy nên thời gian tường có thể nhiễu; số bộ và tính hợp lệ là số đo chính.
- Mã cũ chạy từ snapshot `git archive 2b3d5ad`; mã mới từ worktree.
- Lượt 1: cũ rồi mới. Nếu tổng chênh ≤ 2 bộ thì chạy lượt 2 với thứ tự đảo (mới rồi cũ), ghi từng lượt.
- Mọi nghiệm đều qua `nesting.validate` trước khi được tính.

## 3. Kết quả 20 case

| Lượt | Thứ tự | Chiến lược cũ | Chiến lược biên | Chênh |
|---|---|---:|---:|---:|
| 1 | cũ → mới | 364 | 364 | 0 |
| 2 | mới → cũ | 364 | 364 | 0 |
| **Trung bình** | | **364** | **364** | **0** |

Theo từng case, gộp hai lượt: chiến lược biên hơn ở `set_000505` (+1) và `set_000669` (+1), kém ở `set_000564` (−1) và `set_000767` (−1), 16 case hòa. Mỗi chiến lược cho cùng số bộ ở cả hai lượt, tức thực tế tất định trên tập này.

Thời gian: chiến lược cũ dùng 24–78 giây/case (chạm hạn 77 giây ở `set_000767`), chiến lược biên luôn 77–78 giây/case.

## 4. Kiểm tra ngắn ở ngân sách 110 giây

Sáu case (`000000`, `000104`, `000505`, `000564`, `000669`, `000767`), mỗi chiến lược một lượt:

| Ngân sách | Chiến lược cũ | Chiến lược biên |
|---|---:|---:|
| 96 giây | 139 | 139 |
| 110 giây | 144 | 147 |

Cả hai chiến lược đều được thêm bộ khi có thêm thời gian (chiến lược cũ cũng chạm hạn ở một case). Chênh +3 bộ của chiến lược biên trên 6 case, một lượt, nằm trong nhiễu ±1–2 bộ/case; không đủ để kết luận.

## 5. Kết luận

Tiêu chí chốt: giữ nếu trung bình tốt hơn rõ ràng (ví dụ +≥ 0,5 bộ/10 case hoặc thắng ở ≥ 2/3 số lượt so sánh). Kết quả: trung bình 0 bộ/10 case, 2 case thắng và 2 case thua, hai lượt hòa. **Không đủ bằng chứng để giữ.**

Vì vậy `nesting/optimize_worker.py` đã được hoàn lại như `2b3d5ad`; công cụ thử nghiệm, bằng chứng và tài liệu này được giữ. Ngoài chuyện không cải thiện số bộ, chiến lược biên còn dùng nhiều thời gian hơn hẳn (77–78 giây so với 24–78 giây mỗi case), làm tăng rủi ro chạm hạn chót mà không đổi kết quả.

## 6. Những hướng đã thử và không cải thiện

- Tăng ngân sách lên 150 giây, polish, descending, Sparrow cấu hình mạnh hơn: 0/10 case (bằng chứng trước).
- Cấu hình PackingSolver ở biên, 40 giây, trên `set_000006` (n+1 = 16) và `set_000011` (n+1 = 10): `not-anytime`, `use-tree-search-relative-positions`, `use-tree-search-maximal-spaces`, `use-tree-search-periodic-packing`, `reduce=false`, `seed=1` – không thêm bộ.
- Objective khác ở biên: `open-dimension-x`, `bin-packing-with-leftovers`, bin-packing 2 bin – không thêm bộ. `open-dimension-x` đạt 26 bộ cho `set_000009` trong 40 giây, tương đương feasibility.
- Khe 1.0 mm thay vì 1.001 và approximation ratio 0.01 – không thêm bộ.

## 7. Hạn chế

- 20 case, hai lượt, một máy có tải nền; phần 110 giây chỉ 6 case, một lượt.
- PackingSolver chạy Anytime đa luồng nên kết quả không tất định; chênh ±1 bộ giữa các lượt là nhiễu.
- Không case nào được solver chứng minh bất khả thi ở `n+1`; không kết luận tối ưu.
- Checker nội bộ không phải checker BTC.

## 8. Việc nên làm tiếp

- Muốn khai thác giới hạn 2 phút: thử portfolio nhiều seed chạy song song ở biên thay vì một lần thử dài, và đo trên ≥ 20 case.
- Đánh giá lại trên nhiều case hơn trước khi tin một chênh lệch nhỏ.
- Cân nhắc bỏ hẳn việc bracket theo cận diện tích lỏng nếu có cận dưới chặt hơn.

## 9. Tái lập

```sh
# Mã cũ
git archive 2b3d5ad | tar -x -C <snapshot>
# Một lượt chiến lược (ví dụ mã mới), 3 case song song
python -m nesting.batch --limit 120 --engine adaptive --binary <binary> data/training/train/set_000000.json
# Thử biên trực tiếp
python tools/frontier_probe.py --case set_000006.json --target 16 --seconds 60 --binary <binary>
# Dựng lại summary bằng chứng
python tools/build_evidence_summary.py
```
