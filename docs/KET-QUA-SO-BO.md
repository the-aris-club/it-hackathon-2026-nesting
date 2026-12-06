# Kết quả nghiên cứu sơ bộ

> Không phải kết quả chấm của BTC. Checker nội bộ chưa đối chiếu checker chính thức, chưa thể kết luận về giải thưởng hoặc tối ưu toàn cục.

## Môi trường

- xiroserver: Linux x86-64, Intel Core i7-11800H, 8 nhân/16 luồng; Python 3.12.3, Shapely 2.2.0.
- PackingSolver commit `c3b60a6dfd7f852f2b4bb77f390a4510fd0752d4`; dataset commit `74dc598ba24ae50e4b483cc6d452a932927db66c`.
- Pilot adaptive chạy mã commit `af4a35c`, trước bản sửa checkpoint và dọn tiến trình `0e01a4a`. Sau sửa, test đầu được chạy lại riêng và đạt 26 bộ theo checker nội bộ.

## Năm test phát triển

Mỗi lượt được giám sát với deadline 20 giây. Hai phương pháp được chạy riêng trên cùng xiroserver. Số liệu adaptive là một lượt thử, không phản ánh độ biến thiên theo seed, tải máy hoặc cách đo của BTC.

| Test | Baseline: số bộ | Adaptive: số bộ | Adaptive: giây toàn tiến trình |
|---|---:|---:|---:|
| `set_000000.json` | 17 | 26 | 13,65 |
| `set_000001.json` | 15 | 22 | 14,23 |
| `set_000003.json` | 6 | 13 | 13,76 |
| `set_000004.json` | 7 | 12 | 13,66 |
| `set_000005.json` | 13 | 20 | 13,41 |

Cả 10 lượt được checker nội bộ đánh dấu hợp lệ; không có timeout. Tập mẫu được chọn từ tập phát triển, quá nhỏ để suy rộng.

Nguồn thô trên xiroserver: `results/baseline-dev-5-linux.json` và `results/adaptive-dev-5-linux.json`. Không công bố hay tái phân phối dataset khi chưa xác nhận quyền.

## Giới hạn

- Lượt đánh giá 200 test giữ riêng đã hoàn tất; xem `docs/KET-QUA-HELDOUT.md` để biết số liệu và giới hạn.
- Test giữ riêng được chia từ dữ liệu công khai, không phải test ẩn của BTC.
- Không bảo đảm output được BTC chấp nhận, thời gian đáp ứng trên máy BTC, hoặc kết quả này cạnh tranh với các đội khác.

Kết quả đầy đủ hơn: `docs/KET-QUA-HELDOUT.md` (200 test giữ riêng) và `docs/KIEM-TRA-WEBSITE.md` (đối chiếu checker website trên 1000 case). Tổng hợp toàn bộ: `docs/TONG-HOP.md`.
- Test hệ thống mạng bằng `strace` chỉ bao phủ một lượt cụ thể; không thay thế kiểm thử offline toàn diện.
