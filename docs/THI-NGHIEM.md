# Giao thức đánh giá

## Dữ liệu và cách tránh điều chỉnh theo tập giữ riêng

Manifest `data/splits.json` cố định 800 test phát triển và 200 test giữ riêng từ commit dataset ghi trong manifest. Không xem tập giữ riêng như test bí mật của BTC. Trước khi đo, cố định commit mã và ghi mã commit vào từng bản ghi. Nếu thay đổi thuật toán sau khi đã xem kết quả giữ riêng, báo rõ việc tập đó không còn là đánh giá độc lập cho phiên bản mới.

## Bài đo

- Chạy baseline và adaptive trên cùng máy, cùng danh sách, mỗi test có deadline giám sát 120 giây.
- Ghi JSONL một dòng sau mỗi test: hợp lệ, số bộ, WA, tỷ lệ sử dụng, thời gian, timeout, thuật toán và commit.
- Khi lỗi hoặc timeout, ghi số bộ 0 và WA bằng diện tích tấm vải; vẫn giữ trường lỗi/timeout để phân biệt với nghiệm rỗng hợp lệ.
- Chạy hai lượt tuần tự để tránh chúng cạnh tranh CPU với nhau. Không suy luận nghiệm tối ưu từ việc thuật toán thất bại.
- Ghi phiên bản binary PackingSolver và thư viện đã dùng. So sánh với checker nội bộ; chỉ gọi là hợp lệ chính thức sau khi được checker BTC xác nhận.

Ví dụ trên xiroserver, sau khi tạo thư mục `results` và chọn tên file chưa tồn tại:

```sh
.venv/bin/python -m nesting.evaluate --manifest data/splits.json --data data/training/train --split held_out --output results/heldout-baseline.jsonl --engine baseline --limit 120 --revision <commit>
.venv/bin/python -m nesting.evaluate --manifest data/splits.json --data data/training/train --split held_out --output results/heldout-adaptive.jsonl --engine adaptive --binary "$PWD/vendor/packingsolver-build/src/irregular/packingsolver_irregular" --limit 120 --revision <commit>
```

Lệnh không ghi đè file kết quả. Kết quả được flush theo từng test nhưng chưa hỗ trợ tiếp tục một lần chạy bị gián đoạn. Công cụ benchmark chưa thay thế quy trình đo của BTC và không kiểm soát được tải của những dịch vụ khác trên cùng máy.

Lượt đánh giá commit `af4a35c` đã bị dừng sau khi phát hiện lỗi dọn tiến trình và checkpoint. Không dùng kết quả của lượt bị dừng để kết luận về phiên bản đã sửa; chạy lại với commit mới và tên file mới.

Lượt chạy lại `0e01a4a` đã hoàn tất trên 200 test cho mỗi phương pháp; kết quả và giới hạn được ghi trong `docs/KET-QUA-HELDOUT.md`. Tập giữ riêng này đã được xem sau khi chạy.

Ngày 06–07/12/2026, chạy toàn bộ 1000 case công khai bằng engine adaptive, ngân sách 96 giây/case, 8 tiến trình song song trên xiroserver, mỗi nghiệm lưu sau khi qua checker nội bộ. Sau đó đưa từng nghiệm qua checker worker công bố trên website: 529 case bị báo `GAP_VIOLATION` nhưng cả 1010 cặp đều cách nhau ≥ 1,00101 mm khi đo độc lập; sau điều chỉnh góc tối thiểu hợp lệ, 1000/1000 pass checker website và vẫn hợp lệ nội bộ. Chi tiết: `docs/KIEM-TRA-WEBSITE.md`.

## Kiểm tra mạng

Một lượt phát triển trên xiroserver đã được theo dõi với `strace -f -e trace=network`; không ghi nhận lời gọi hệ thống mạng trong lượt đó. Đây là bằng chứng cho **một lần chạy**, không chứng minh mọi đường thực thi luôn không có mạng. Không tạo được network namespace không đặc quyền trên máy tại thời điểm thử.
