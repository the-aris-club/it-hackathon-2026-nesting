# Tổng hợp đã làm

**Bản nghiên cứu trước cuộc thi, chưa phải bài nộp chính thức.** Repo: `nesting-lab`. Không tự gửi email, đăng ký hay nộp bài.

## 1. Mục tiêu và ràng buộc

- Đọc đề IT Hackathon 2026: xếp mảnh rập đa giác bất quy tắc lên tấm vải `L × W`, mỗi mảnh xoay tự do 0°–360°, không lật, khe tối thiểu 1 mm, mỗi bộ phải đủ mọi loại mảnh; mục tiêu tối đa số bộ `n`, tối thiểu vải thừa `WA`; giới hạn 2 phút/test.
- Giữ nguyên ba tài liệu gốc của BTC trong `/Users/xirothedev/Downloads/IT Hackathon`.
- Code ở local, chạy kiểm thử/benchmark qua SSH `xiroserver`; không phát sinh chi phí dịch vụ khi chưa hỏi.
- Chỉ có một người thực hiện; thể lệ yêu cầu đội 3–5 người đủ điều kiện.

## 2. Dữ liệu và môi trường

- Dataset: `https://github.com/miqua2308/ITHackathon`, commit `74dc598ba24ae50e4b483cc6d452a932927db66c`; 1000 file `set_000000.json`–`set_000999.json`.
- Tách 200 file giữ riêng và 800 file phát triển (`data/splits.json`, SHA-256 của manifest 200 file: `c177910981ffa0e28ec0455cc8f1210609e12f1add207f7b9cfd2a14201f3740`).
- macOS local + xiroserver Linux x86-64 (Intel Core i7-11800H, 8 nhân/16 luồng), Python 3.12.3, Shapely 2.2.0, NumPy 2.5.5.
- PackingSolver commit `c3b60a6dfd7f852f2b4bb77f390a4510fd0752d4`; binary Linux SHA-256 `b3de8322cd5f4a9f95354245cfe90efbbf02277c1d98a885e372c4dcb67de3d4`.

## 3. Phương pháp

- Baseline: xếp theo khung bao (bounding box) của từng mảnh.
- Adaptive: thử các mục tiêu số bộ bằng PackingSolver (irregular), giám sát tiến trình, lưu checkpoint nghiệm tốt nhất đã qua checker; không coi lần thử thất bại là chứng minh bất khả thi.
- Checker nội bộ độc lập với solver: dựng lại bản sao cứng chính xác từ đa giác gốc bằng phép khớp xoay tốt nhất, kiểm tra đỉnh lệch ≤ ε = 1e-6 mm, nằm trong vải, khe ≥ 1 mm, đủ bộ; không phải checker BTC.
- Khoảng cách an toàn khi xếp: `GAP = 1.001` mm để tránh sai số số học.

## 4. Kết quả

### Benchmark 200 test giữ riêng (`0e01a4a`)

| Chỉ số | Baseline | Adaptive |
|---|---:|---:|
| Hợp lệ theo checker nội bộ | 200/200 | 200/200 |
| Tổng số bộ | 1.766 | **3.580** |
| Tổng WA | 1.109.769.029,21 mm² | **407.356.467,94 mm²** |
| Tỷ lệ sử dụng trung bình | 38,35% | **77,37%** |
| Thời gian trung bình | 0,45 giây | 44,25 giây |
| Thời gian lớn nhất | 1,44 giây | 79,19 giây |

Adaptive thắng 199 test, hòa 1; tổng WA giảm **63,29%**. Đây là mức giảm vải thừa, không phải phần trăm giảm tổng vải tiêu thụ. Không timeout toàn lượt.

### Đối chiếu checker công bố trên website

- Chạy trực tiếp mã worker checker của trang (không qua giao diện vì UI giới hạn 400 mảnh và chỉ nhận 4 góc cố định khi nạp `vertices`).
- Toàn bộ 1000 case: 1000/1000 nghiệm hợp lệ nội bộ; checker trang báo `GAP_VIOLATION` trên 529 case (1010 cặp), nhưng đo độc lập mọi cặp đều cách nhau **≥ 1,00101 mm** → dương tính giả do lỗi xử lý cạnh gần song song của checker.
- Sau điều chỉnh góc tối thiểu (≤ 1e-6 rad, phép biến đổi cứng hợp lệ): **1000/1000 pass checker của trang** và **1000/1000 vẫn hợp lệ nội bộ**.

### Thử tối ưu thêm trên 10 case phát triển cố định

- Chạy lại cùng engine với ngân sách **150 giây/case** thay vì 96 giây: **0/10 case cải thiện**, 10/10 giữ nguyên số bộ. Nhiều thời gian hơn không giúp gì trên tập này, dấu hiệu chiến lược tìm kiếm hiện tại đã bão hòa.
- So với cận trên diện tích: đạt 75–82% cận (trung bình 78,5%). Cận bao lồi chỉ mang tính tham khảo vì bao lồi của các mảnh khác nhau có thể chồng nhau; chỉ cận diện tích là chặt về mặt toán học.
- **Không có bằng chứng tối ưu.** Muốn biết dư địa thật cần một cận dưới chặt hơn hoặc so sánh với phương pháp mạnh khác; tăng thời gian đơn thuần không cải thiện.
- Thử thêm chiến lược **polish**: sau binary search, dùng ngân sách còn lại thử lại mục tiêu `n+1` với tối đa 60 giây/lần thay vì 20 giây: **0/10 case cải thiện**. Mã thử nghiệm đã được gỡ; kết quả âm được giữ làm bằng chứng.
- Thử chiến lược **descending**: khởi tạo cao hơn nghiệm đã biết 30% rồi đi xuống theo frontier thay vì chia đôi: **0/10 case cải thiện**, số bộ giống hệt trên cả 10 case.
- Đã tính một cận trên chặt hơn có cơ sở toán học: mỗi mảnh phình thêm bán kính 0,5 mm; vì các mảnh cách nhau ≥ 1 mm nên các phần phình có phần trong rời nhau và nằm trong tấm vải nới 0,5 mm, suy ra `n × diện tích phình của một bộ ≤ L×W + L + W + π/4`. Kết quả: cận chỉ giảm tối đa **1 bộ** (trung vị 0) so với cận diện tích trên 1000 case; đạt trung bình **79,2%** cận mới, 0/1000 case chạm cận.
- So sánh với **Sparrow** (spyrrow 0.10.0, chiều cao dải 1500 mm): cấu hình xoay 1°/20 giây khớp được số bộ hiện tại trên **2/10** case; cấu hình mạnh hơn xoay 0,5°/60 giây/2 worker xếp được `n+1` bộ trên **0/10** case. Không case nào vượt kết quả hiện tại; đây không phải chứng minh Sparrow không thể tốt hơn với cấu hình khác.
- Bằng chứng: `evidence/optimization-round-150s.json`, `evidence/optimization-round-polish.json`, `evidence/optimization-round-descending.json`, `evidence/upper-bound-inflated.json`, `evidence/sparrow-comparison.json`; nghiệm tương ứng trong `results/solutions-*` (gitignored).

### Kiểm chứng độc lập và vòng tối ưu (commit f11d116)

- 2.000/2.000 nghiệm đã lưu hợp lệ theo checker nội bộ (200 giữ riêng + 800 phát triển, cả bản nudged); 414.095 điểm đặt đúng schema BTC, 0 vi phạm. Chi tiết và các phát hiện F1/F2: `docs/KIEM-CHUNG.md`.
- Chiến lược "biên" (dồn ngân sách vào mục tiêu n+1) không cải thiện: 364 so với 364 bộ trên 20 case, hai lượt. Các cấu hình solver/objective khác ở biên cũng không thêm bộ. Mã solver được hoàn lại; bằng chứng ở `evidence/algo-improve/`, tóm tắt ở `docs/TONG-HOP-THUAT-TOAN.md`.
- Hậu xử lý local search/compaction/ruin & recreate cũng không thêm bộ nào trên các nghiệm đã thử; mã được gỡ, bằng chứng ở `evidence/algo-improve/local-search/`, tóm tắt ở `docs/TONG-HOP-LOCAL-SEARCH.md`.
- Thêm `--deadline` cho một lần chạy (giới hạn cứng toàn tiến trình), vì `--seconds` chỉ là ngân sách tìm kiếm.

## 5. Sản phẩm mã nguồn

- `nesting/`: `solver.py`, `packing.py`, `optimize.py`, `optimize_worker.py`, `validate.py`, `nudge.py`, `report.py`, `batch.py`, `evaluate.py`, `split.py`, `__main__.py`.
- `tests/`: 32 test, đạt ở local và xiroserver; Ruff, mypy đạt.
- Lệnh chính: `python -m nesting {solve,pack,optimize,benchmark,validate}`; `python -m nesting.report`; `python -m nesting.nudge`.

## 6. Hồ sơ và tài liệu

- `docs/KET-QUA-HELDOUT.md`: kết quả 200 test và giới hạn. Bằng chứng: `evidence/heldout-*.jsonl`, `evidence/heldout-summary-0e01a4a.json`.
- `docs/KIEM-TRA-WEBSITE.md`: đối chiếu website, lỗi checker, kết quả 1000 case.
- `docs/THI-NGHIEM.md`: giao thức chạy và các mốc.
- `docs/CHECKLIST-NOP.md`: hạng mục còn lại của đội/BTC.
- `docs/CAU-HOI-BTC.md`: câu hỏi chưa gửi.
- `docs/KIEM-CHUNG.md`: kiểm chứng độc lập checker, 2.000 nghiệm đã lưu, nudge, deadline, schema.
- `docs/TONG-HOP-THUAT-TOAN.md`: các vòng tối ưu thuật toán và kết quả âm.
- `docs/DE-XUAT-DU-THI.md`: đề xuất đề tài.
- `docs/DEMO-VA-PHAN-BIEN.md`: kịch bản demo và phản biện.
- `docs/KHAI-BAO-AI.md`, `docs/PHU-THUOC-VA-GIAY-PHEP.md`, `PROVENANCE.md`.
- `deliverables/`: `Thuyet-minh-Ban-nhap.docx`, `IT-Hackathon-Ban-nhap.pptx`. Phần video/demo do người khác phụ trách và đã được gỡ khỏi repo.

## 7. Commit chính

- `0e01a4a`: thuật toán benchmark 200 test.
- `ee14028`: nhận diện video demo tạm.
- `47104ab`: tài liệu held-out và sản phẩm nghiên cứu.
- `e29a0ba`: checker dựng lại hình học chính xác.
- `8bbaab4`: module điều chỉnh góc hợp lệ.
- `2dc1445`, `a66fcb7`: ghi nhận đối chiếu website 200 và 1000 case.

Repo local chưa push. Remote xiroserver là bản chép phục vụ tính toán, không phải repo nộp.

## 8. Giới hạn

- Checker nội bộ và checker trang đều chưa được BTC xác nhận là bản chấm chính thức; kết quả không dự báo thứ hạng.
- Tập giữ riêng đã được xem, không còn độc lập cho lần chỉnh thuật toán sau.
- Chưa chứng minh deadline cứng trong mọi điều kiện; giới hạn thực nghiệm 2.000 mảnh.
- Chưa có đội hình, thông tin đăng ký, slide/video cuối; chưa được phép dùng lại mã viết trước, binary, thư viện hay dữ liệu theo xác nhận của BTC.

## 9. Việc cần đội/BTC

Thành lập đội 3–5 người, điền thông tin đội, duyệt và gửi câu hỏi BTC, xác nhận checker/môi trường chấm/quyền dùng mã và dữ liệu, hoàn thiện video có lời và slide, rồi mới nộp.
