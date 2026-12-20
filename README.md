# Phòng thí nghiệm xếp rập

[![CI](https://github.com/the-aris-club/it-hackathon-2026-nesting/actions/workflows/ci.yml/badge.svg)](https://github.com/the-aris-club/it-hackathon-2026-nesting/actions/workflows/ci.yml)

**Chỉ dùng để nghiên cứu trước cuộc thi. Đây không phải bài nộp chính thức.**
Xác nhận với BTC trước khi dùng lại mã viết trước, dữ liệu, thư viện hoặc kết quả.

## Trạng thái

- Lệnh `solve` dùng **baseline xếp theo khung chữ nhật bao ngoài và hàng**, không xoay. Nó không thể tận dụng các vùng lõm và không bảo đảm tối ưu.
- Lệnh `pack` dùng PackingSolver để thử một số bộ **được chỉ định**. Bộ chuyển đổi từ chối certificate không đủ bộ hoặc không hợp lệ theo checker nội bộ. Đây chưa phải bộ tự tìm số bộ tối đa; không tìm được nghiệm cũng không chứng minh bất khả thi.
- Lệnh `optimize` thử nhiều mục tiêu và ghi checkpoint sau khi kiểm tra mỗi nghiệm. Nó dùng cận diện tích và giới hạn thực nghiệm 2.000 mảnh; tìm kiếm bằng heuristic không chứng minh tối ưu và có thể bỏ sót nghiệm tốt.
- Checker nội bộ dùng Shapely cho đa giác và phép tính giải tích cho hình tròn. Nó độc lập với solver, nhưng **không phải checker BTC**, chưa được đối chiếu với checker chính thức và có thể nghiêm ngặt hơn do dung sai.
- Tìm kiếm bị giới hạn bằng đồng hồ trong solver. **Lệnh `solve` không bảo đảm deadline cứng toàn tiến trình**: đọc input, xác minh và in output nằm ngoài ngân sách tìm kiếm.
- Batch benchmark giám sát toàn bộ tiến trình bằng timeout; quá hạn được ghi là thất bại. Điều này không chứng minh máy chấm BTC đo thời gian giống vậy.
- `optimize` dùng tiến trình giám sát và chừa thời gian dự phòng. Thời gian đọc input, kiểm tra cuối và xuất dữ liệu vẫn có thể vượt ngân sách; chưa có bảo đảm deadline cứng với mọi input hoặc khi hệ điều hành quá tải.
- Mã thử nghiệm được hỗ trợ bởi AI; khai báo theo mẫu BTC và kiểm tra giấy phép trước khi sử dụng trong cuộc thi.

## Cài đặt

Yêu cầu Python 3.12 và mạng để cài dependency lần đầu. Sau khi cài, solver và checker không cần mạng.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
```

## Chạy

```sh
# Input từ file hoặc stdin (-); output là JSON placements trên stdout.
.venv/bin/python -m nesting solve data/training/train/set_000000.json --seconds 10
cat data/training/train/set_000000.json | .venv/bin/python -m nesting solve - --seconds 10

# Kiểm tra một lời giải JSON.
.venv/bin/python -m nesting validate data/training/train/set_000000.json --solution solution.json

# Một test, có giới hạn thời gian toàn tiến trình bằng subprocess.
.venv/bin/python -m nesting.batch --limit 120 data/training/train/set_000000.json
.venv/bin/python -m nesting.batch --limit 120 --engine packing --sets 30 --binary "$PWD/vendor/packingsolver-build/src/irregular/packingsolver_irregular" data/training/train/set_000000.json
.venv/bin/python -m nesting.batch --limit 120 --engine adaptive --binary "$PWD/vendor/packingsolver-build/src/irregular/packingsolver_irregular" data/training/train/set_000000.json

# Tự tìm nhiều mục tiêu; input từ file hoặc stdin (-).
# --deadline áp giới hạn cứng toàn tiến trình (nên dùng khi nộp).
.venv/bin/python -m nesting optimize data/training/train/set_000000.json --seconds 105 --deadline 115 --binary "$PWD/vendor/packingsolver-build/src/irregular/packingsolver_irregular"

# Thử một số bộ cố định với PackingSolver đã build ở local.
.venv/bin/python -m nesting pack data/training/train/set_000000.json --sets 1 --seconds 20 --binary "$PWD/vendor/packingsolver-build/src/irregular/packingsolver_irregular"

# Kiểm thử và kiểm tra kiểu.
.venv/bin/python -m pytest
.venv/bin/python -m mypy nesting
.venv/bin/ruff format --check nesting tests
.venv/bin/ruff check nesting tests
```

`benchmark` là lệnh nội bộ đo search và kiểm tra trên một input; `nesting.batch` là lớp giám sát deadline. `--seconds` là ngân sách tìm kiếm, **không phải** giới hạn cứng toàn tiến trình. `--deadline` (tuỳ chọn) áp giới hạn cứng toàn tiến trình và chừa thời gian cho kiểm tra/xuất kết quả; nên dùng khi nộp. Kết quả không hợp lệ được thay bằng danh sách rỗng ở lệnh `solve`.

PackingSolver đã được build trên macOS và xiroserver Linux từ commit trong `PROVENANCE.md`. Trên test phát triển `set_000000.json`, benchmark macOS với cùng giới hạn 120 giây cho baseline **17 bộ**, còn PackingSolver khi thử mục tiêu 30 bộ cho **30 bộ**. Hai kết quả qua checker nội bộ; thời gian toàn tiến trình quan sát lần lượt khoảng 0,11 và 16,37 giây. Phép thử này không chứng minh đó là số bộ tối đa và không đại diện cho toàn bộ dữ liệu. **Chưa đánh giá hiệu quả cạnh tranh hoặc xác nhận tương đương checker BTC.**

Để tái lập build cần CMake >= 3.28, trình biên dịch C++ và mạng để tải dependencies. Cài CMake vào môi trường ảo rồi chạy:

```sh
git clone https://github.com/fontanf/packingsolver.git vendor/packingsolver
git -C vendor/packingsolver checkout c3b60a6dfd7f852f2b4bb77f390a4510fd0752d4
.venv/bin/python -m pip install cmake
.venv/bin/cmake -S vendor/packingsolver -B vendor/packingsolver-build -DCMAKE_BUILD_TYPE=Release -DPACKINGSOLVER_BUILD_TEST=OFF -DPACKINGSOLVER_USE_CLP=OFF -DPACKINGSOLVER_USE_HIGHS=ON
.venv/bin/cmake --build vendor/packingsolver-build --target PackingSolver_irregular_main -j 4
```

Binary được build riêng theo hệ điều hành và kiến trúc; không sao chép binary macOS sang Linux. Lệnh `pack` có thể thất bại nếu solver không xuất certificate hợp lệ. Timeout hiện chưa bao phủ toàn bộ các bước chuyển đổi, kiểm tra và xuất kết quả.

## Dữ liệu và đánh giá

Nguồn: <https://github.com/miqua2308/ITHackathon>, commit `74dc598ba24ae50e4b483cc6d452a932927db66c`. Bản sao dữ liệu được để ngoài git và không được đóng gói vào commit; chưa tìm thấy license trong repository nguồn. Xác nhận quyền sử dụng với BTC.

```sh
git clone https://github.com/miqua2308/ITHackathon.git data/training
git -C data/training checkout 74dc598ba24ae50e4b483cc6d452a932927db66c
```

`data/splits.json` ghi danh sách cố định: 800 test phát triển và 200 test giữ riêng, chia theo SHA-256 tên file. Không dùng tập giữ riêng để điều chỉnh. Tập giữ riêng công khai này **không phải test ẩn của BTC**.

Lượt kiểm tra đầu tiên với 20 test đầu của tập phát triển: 20/20 hợp lệ theo checker nội bộ, không có timeout; số bộ từ 4 đến 17. Kết quả thô trên máy chạy nằm ở `results/baseline-dev-20.json`, không được commit. Chưa có cơ sở so sánh với các đội khác hoặc phương pháp tiên tiến.

Trên 5 test phát triển đầu tiên của lượt này, PackingSolver đạt mục tiêu được đặt là hơn baseline 1 bộ trong mỗi test, với deadline 20 giây/lượt; kết quả nằm ở `results/packing-dev-5.json`. Lượt thử này không tìm số bộ tối đa và không đại diện cho kết quả các test còn lại.

Xem `docs/KET-QUA-SO-BO.md` cho pilot trên xiroserver, `docs/THI-NGHIEM.md` cho giao thức và các tài liệu nháp khác trong `docs/` cho hồ sơ, demo, khai báo và câu hỏi BTC. Kiểm chứng độc lập: `docs/KIEM-CHUNG.md`; các vòng tối ưu thuật toán (kể cả kết quả âm): `docs/TONG-HOP-THUAT-TOAN.md`, `docs/TONG-HOP-LOCAL-SEARCH.md`. Tổng hợp toàn bộ việc đã làm, kết quả và sản phẩm: `docs/TONG-HOP.md`. Từ vựng miền: `GLOSSARY.md`; các quyết định kỹ thuật: `docs/adr/`; quy ước làm việc cho agent: `AGENTS.md` và `docs/agents/`.

Kết quả 200 test giữ riêng của commit `0e01a4a` và giới hạn của phép đo nằm trong `docs/KET-QUA-HELDOUT.md`. Bản ghi và báo cáo máy đọc được lưu ở `evidence/`; `nesting.report` kiểm tra tính nhất quán số liệu, không kiểm tra lại hình học do bản ghi không chứa placements.

```sh
.venv/bin/python -m nesting.report --manifest data/splits.json --data data/training/train --baseline evidence/heldout-baseline-0e01a4a.jsonl --adaptive evidence/heldout-adaptive-0e01a4a.jsonl
```

Thuyết minh nháp (chưa điền trực tiếp mẫu BTC): `deliverables/Thuyet-minh-Ban-nhap.docx`; slide nháp có ghi chú: `deliverables/IT-Hackathon-Ban-nhap.pptx`. Xem `docs/KIEM-TRA-WEBSITE.md` để biết vì sao giao diện website chưa được coi là checker chính thức. Danh sách việc chưa thể hoàn thành thay đội/BTC: `docs/CHECKLIST-NOP.md`.

## Hạn chế và việc tiếp theo

1. Đo và cải thiện bộ tìm kiếm nhiều mục tiêu; so sánh với các thuật toán khác. Không suy ra kết quả từ tài liệu dự án.
2. Xác minh checker chính thức, giao diện chạy, máy chấm, deadline và quy tắc mã viết trước với BTC.
3. Đối chiếu checker nội bộ với các trường hợp sát dung sai, sai hình dạng, va chạm và dữ liệu thực tế.
4. Cải thiện solver, xử lý deadline toàn tiến trình và đánh giá tập giữ riêng sau khi chốt thuật toán.
5. Xác nhận giới hạn tài nguyên và giao diện máy chấm; kết quả xiroserver không thay thế kết quả trên máy BTC.
