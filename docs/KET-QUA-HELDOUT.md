# Kết quả trên 200 test giữ riêng

**Kết quả nghiên cứu nội bộ, không phải điểm BTC.** Tập này được tách từ dữ liệu công khai; không phải test ẩn của BTC. Kết quả đã được xem, nên không còn là tập đánh giá độc lập cho các lần điều chỉnh thuật toán về sau.

## Thiết lập

- Dữ liệu: commit `74dc598ba24ae50e4b483cc6d452a932927db66c`; manifest 200 test giữ riêng, SHA-256 `c177910981ffa0e28ec0455cc8f1210609e12f1add207f7b9cfd2a14201f3740`.
- Mã solver: commit `0e01a4a3c78effd652c4268f332f1691a64d17ee`. Mã runtime trên xiroserver được đối chiếu với commit sau khi chạy; bản ghi đều ghi đúng revision và dataset.
- Máy: xiroserver Linux x86-64, Intel Core i7-11800H, 8 nhân/16 luồng; Python 3.12.3, Shapely 2.2.0, NumPy 2.5.5.
- PackingSolver commit `c3b60a6dfd7f852f2b4bb77f390a4510fd0752d4`; binary Linux SHA-256 `b3de8322cd5f4a9f95354245cfe90efbbf02277c1d98a885e372c4dcb67de3d4`.
- Một lượt cho mỗi phương pháp; chạy tuần tự, deadline giám sát 120 giây/test. Tải nền máy không được kiểm soát hoàn toàn.

## Kết quả

| Chỉ số | Baseline | Adaptive |
|---|---:|---:|
| Test có bản ghi | 200/200 | 200/200 |
| Hợp lệ theo checker nội bộ | 200/200 | 200/200 |
| Timeout toàn lượt ghi nhận | 0 | 0 |
| Tổng số bộ trên 200 test | 1.766 | 3.580 |
| Tổng diện tích vải thừa | 1.109.769.029,21 mm² | 407.356.467,94 mm² |
| Trung bình tỷ lệ sử dụng | 38,35% | 77,37% |
| Thời gian trung bình | 0,45 giây | 44,25 giây |
| Thời gian trung vị | 0,41 giây | 44,80 giây |
| Thời gian lớn nhất ghi nhận | 1,44 giây | 79,19 giây |

Adaptive đạt nhiều bộ hơn baseline trên **199 test**, bằng trên **1 test**, và không ít hơn trên test nào. Tổng WA thấp hơn khoảng **63,29% so với tổng WA của baseline** trên tập này; đây là mức giảm *vải thừa*, không phải tỷ lệ giảm tổng vải tiêu thụ trong thực tế.

Không có timeout của **toàn lượt** trong bản ghi. Những lần thử mục tiêu bên trong adaptive có thể thất bại hoặc hết thời gian riêng mà không được ghi chi tiết; không thể suy ra rằng mọi lần thử bên trong đều thành công.

## Kiểm tra và bằng chứng

Các file `evidence/heldout-{baseline,adaptive}-0e01a4a.jsonl` là bản sao 200 bản ghi từ xiroserver. `nesting.report` xác nhận mỗi test xuất hiện một lần, dữ liệu và mã ghi nhận nhất quán, và các phép tính diện tích/điểm khớp input. SHA-256:

- Baseline: `168c8c3e7ac96d89aaa9975932289b91fad98b834391a79d5a8c26366007a1c0`
- Adaptive: `d1537498f78d2672976fa27855e645ea442698b13df377d2a58d716e860de28f`

Bản ghi **không lưu placements của từng test**, nên báo cáo này không thể kiểm chứng độc lập hình học của cả 200 nghiệm. Một lượt chạy lại riêng trên test `set_000002.json` cho 26 bộ và được checker nội bộ chấp nhận; kết quả khớp số bộ và WA đã ghi cho test đó. Đây không chứng minh tất cả các nghiệm khác hợp lệ theo checker BTC.

Đã đối chiếu thêm với checker công bố trên website cuộc thi, chạy trực tiếp mã worker thay vì qua giao diện: một lượt chạy lại 200 case cho 200/200 nghiệm hợp lệ theo checker nội bộ; checker của trang báo lỗi khoảng cách trên 101 nghiệm nhưng đo độc lập 173 cặp bị báo đều cách nhau ≥ 1,00106 mm, tức dương tính giả. Sau một điều chỉnh góc cực nhỏ vẫn là phép biến đổi cứng, 200/200 pass checker của trang. Xem `docs/KIEM-TRA-WEBSITE.md`. Chưa xác nhận website là checker chấm chính thức.

## Giới hạn

- Checker nội bộ dùng dung sai bảo thủ hơn đề, chưa đối chiếu checker BTC. Hợp lệ nội bộ không bảo đảm được BTC chấp nhận.
- Chỉ một lần chạy mỗi phương pháp; kết quả không chứng minh tối ưu, độ ổn định theo seed hay thứ hạng so với đội khác.
- Nghiệm đã lưu trong `results/solutions-0e01a4a` không khớp placements của đúng lượt chạy ghi trong bằng chứng: 39/200 case thấp hơn (tổng 3.539 so với 3.580), có mtime khác. Các số liệu JSONL vẫn nhất quán, nhưng hình học của đúng lượt đó không thể kiểm chứng lại từ dữ liệu đã lưu. Chi tiết: `docs/KIEM-CHUNG.md`.
- Bộ tìm kiếm có giới hạn thực nghiệm 2.000 mảnh, và không bảo đảm deadline cứng trong mọi điều kiện máy hay dữ liệu.
- Quyền dùng dữ liệu, mã viết trước, binary và cách chấm phải được BTC xác nhận trước khi nộp.

## Tái lập báo cáo

```sh
.venv/bin/python -m nesting.report --manifest data/splits.json --data data/training/train --baseline evidence/heldout-baseline-0e01a4a.jsonl --adaptive evidence/heldout-adaptive-0e01a4a.jsonl
```

Lệnh kiểm tra cấu trúc và tính nhất quán số liệu, **không tái tạo hoặc kiểm tra hình học** các placements chưa được lưu.
