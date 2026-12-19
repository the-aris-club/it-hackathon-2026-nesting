# Kiểm chứng độc lập kết quả nghiên cứu

**Báo cáo kiểm chứng tại HEAD `2b3d5ad` của repo chính** (`it-hackathon-2026-nesting`), ngày 18/12/2026.
Đây là báo cáo nghiên cứu nội bộ, không phải điểm hay xác nhận của BTC. Người kiểm chứng không sửa mã trong `nesting/`, không dùng tập giữ riêng để chỉnh thuật toán và không commit gì.

## 1. Phạm vi

Kiểm chứng lại: kiểm tra tĩnh, tái lập báo cáo 200 test giữ riêng, hình học toàn bộ nghiệm đã lưu (kể cả bản `-nudged`), checker nội bộ theo đặc tả chính thức, phép điều chỉnh góc, deadline, schema output và tính nhất quán của các file bằng chứng.

Môi trường: macOS local (darwin), `.venv` của repo, Python 3.12. Một worker thuật toán khác đang chạy song song trên cùng máy, nên **mọi số đo thời gian trong báo cáo này chỉ là tạm thời, chịu tranh chấp CPU**, không dùng để so sánh hiệu năng.

Đặc tả chính thức được đọc từ `~/Downloads/IT Hackathon/02 - Đề thi IT Hackathon 2026.docx` (đề BTC) cùng `README.md`, `GLOSSARY.md` và `docs/` của repo.

## 2. Kiểm tra tĩnh

| Lệnh | Kết quả |
|---|---|
| `.venv/bin/python -m pytest -q` | **51 passed, 1 xfailed** trong 7,37 s |
| `.venv/bin/python -m mypy nesting` | **Success: no issues found in 13 source files** |
| `.venv/bin/ruff format --check nesting tests` | **21 files already formatted** (sau khi thêm test mới) |
| `.venv/bin/ruff check nesting tests` | **All checks passed!** |

32 test cũ đều đạt. Tôi thêm **19 test đạt** (16 test biên cho checker, 3 test property cho nudge) và **1 test `xfail` có lý do** ghi nhận một lỗi robustness đã biết (mục 10, F2). Các file mới: `tests/test_validate_edges.py`, `tests/test_nudge_properties.py`.

## 3. Tái lập báo cáo held-out

```sh
.venv/bin/python -m nesting.report --manifest data/splits.json --data data/training/train \
  --baseline evidence/heldout-baseline-0e01a4a.jsonl \
  --adaptive evidence/heldout-adaptive-0e01a4a.jsonl
```

Output tái lập **trùng khít** `docs/KET-QUA-HELDOUT.md` và **byte-identical** với `evidence/heldout-summary-0e01a4a.json` (`diff` rỗng):

| Chỉ số | Baseline | Adaptive |
|---|---:|---:|
| Case / hợp lệ / timeout | 200 / 200 / 0 | 200 / 200 / 0 |
| Tổng số bộ | 1.766 | 3.580 |
| Tổng WA (mm²) | 1.109.769.029,21 | 407.356.467,94 |
| Tỷ lệ dùng trung bình | 38,35% | 77,37% |
| Thời gian trung bình / trung vị / lớn nhất | 0,45 / 0,41 / 1,44 s | 44,25 / 44,80 / 79,19 s |
| Thắng / hòa / thua của adaptive | — | 199 / 1 / 0 |

SHA-256 đối chiếu đúng tài liệu:

| File | SHA-256 | Khớp |
|---|---|---|
| `evidence/heldout-baseline-0e01a4a.jsonl` | `168c8c3e7ac96d89aaa9975932289b91fad98b834391a79d5a8c26366007a1c0` | `docs/KET-QUA-HELDOUT.md` |
| `evidence/heldout-adaptive-0e01a4a.jsonl` | `d1537498f78d2672976fa27855e645ea442698b13df377d2a58d716e860de28f` | `docs/KET-QUA-HELDOUT.md` |
| `data/splits.json` | `c177910981ffa0e28ec0455cc8f1210609e12f1add207f7b9cfd2a14201f3740` | `docs/TONG-HOP.md` |

`results/heldout-{baseline,adaptive}-0e01a4a.jsonl` giống từng byte các bản trong `evidence/`.

## 4. Kiểm chứng hình học các nghiệm đã lưu

Mỗi nghiệm được kiểm bằng `nesting.validate.validate` với đúng input tương ứng, chạy 6 tiến trình song song, trên cả bốn thư mục:

| Thư mục | Case | Hợp lệ | Không hợp lệ | Tổng bộ | Tổng WA (mm²) | Tổng thời gian kiểm (s)* | Max/case (s)* |
|---|---:|---:|---:|---:|---:|---:|---:|
| `results/solutions-0e01a4a` (held-out) | 200 | **200** | 0 | 3.539 | 423.101.448,54 | 118,74 | 2,35 |
| `results/solutions-0e01a4a-development` | 800 | **800** | 0 | 13.979 | 1.743.756.339,74 | 282,63 | 1,97 |
| `results/solutions-0e01a4a-nudged` | 200 | **200** | 0 | 3.539 | 423.101.448,54 | 58,86 | 1,20 |
| `results/solutions-0e01a4a-development-nudged` | 800 | **800** | 0 | 13.979 | 1.743.756.339,74 | 234,34 | 1,20 |

\* Thời gian đo local dưới tải, chỉ mang tính tham khảo. Tổng cộng **2.000/2.000 nghiệm hợp lệ**, tương ứng 828.190 lượt đặt mảnh được kiểm (414.095 điểm đặt × 2 bản gốc/nudged). Bản `-nudged` giống hệt bản gốc theo từng case về `n` và WA.

### Đối chiếu 200 case giữ riêng với bằng chứng

**Không khớp hoàn toàn:** 161/200 case khớp `n` và WA với `evidence/heldout-adaptive-0e01a4a.jsonl`; **39/200 case lệch, tất cả đều thấp hơn**: 37 case ít hơn 1 bộ, 2 case ít hơn 2 bộ (tổng −41 bộ). Ngược lại, 161 case khớp và 39 case lệch trùng với cách `evidence/upper-bound-inflated.json` phân bố, tức file cận trên dùng cùng nguồn số bộ với nghiệm đã lưu, còn JSONL held-out là một lượt chạy khác.

Thời điểm sửa file củng cố điều này: `evidence/heldout-adaptive-0e01a4a.jsonl` ghi lúc 20:12 ngày 06/12, còn `results/solutions-0e01a4a/` được ghi lúc 21:10–21:39. Tên thư mục theo **commit mã**, không phải theo lượt chạy, nên không được coi các nghiệm này là placements của lượt ghi trong bằng chứng. Hệ quả: hình học của 200 nghiệm *đã lưu* đã được kiểm chứng (200/200 hợp lệ), nhưng hình học của *đúng lượt chạy được ghi trong bằng chứng* vẫn không thể kiểm chứng vì placements của lượt đó không được lưu.

Case `set_000002.json` cho 26 bộ, khớp ghi chú trong `docs/KET-QUA-HELDOUT.md`; tổng 3.539 so với 3.580 đã ghi.

Cách tái hiện nhanh phần lệch:

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path
from nesting.validate import validate
saved = {}
for p in Path("results/solutions-0e01a4a").glob("set_*.json"):
    problem = json.loads((Path("data/training/train") / p.name).read_text())
    saved[p.name] = validate(problem, json.loads(p.read_text()))
evidence = {Path(r["input"]).name: r for r in map(json.loads, Path("evidence/heldout-adaptive-0e01a4a.jsonl").read_text().splitlines())}
deltas = {}
for name, row in evidence.items():
    deltas[saved[name].sets - row["sets"]] = deltas.get(saved[name].sets - row["sets"], 0) + 1
print(deltas)  # {0: 161, -1: 37, -2: 2}
PY
```

## 5. Audit checker nội bộ theo đặc tả BTC

Đặc tả yêu cầu: bản sao cứng `Q_i = T + Rot(θ)·P_i` (cùng số đỉnh, cùng thứ tự, không lật), sai số đỉnh ε = 1e-6 mm; nằm trong `[−ε, L+ε] × [−ε, W+ε]`; khe ≥ 1 − ε mm; mỗi bộ đủ mọi loại đúng `quantity`; `n` = số `set_id` khác nhau; nghiệm rỗng hợp lệ. `nesting/validate.py` dựng lại đúng bản khớp tốt nhất (trung bình đỉnh + phép quay số phức), đúng như đề mô tả.

16 test biên mới trong `tests/test_validate_edges.py` đều **đạt**, xác nhận các hành vi:

| Trường hợp thử | Kết quả |
|---|---|
| Mảnh bị lật (mirror) | Bị từ chối |
| Thiếu / thừa / đổi thứ tự / đảo chiều đỉnh | Bị từ chối |
| Phép xoay hợp lệ tùy ý | Được chấp nhận |
| Đổi kích thước (scale) | Bị từ chối |
| Bộ dở dang, thừa bản sao | Bị từ chối |
| Hai mảnh chồng lấn / chạm nhau | Bị từ chối |
| Khe đúng 1 mm | **Được chấp nhận** |
| Khe 0,999999 mm | Bị từ chối |
| Mảnh ngoài vải | Bị từ chối |
| Chạm mép / chạm góc vải | Được chấp nhận |
| Hình tròn chỉ có tâm | Được chấp nhận |
| Hình tròn có `vertices` mà thiếu `center` | Bị từ chối |
| Đa giác chỉ có `center` | Bị từ chối |
| Mảnh lõm lồng vào hõm, cách ≥ 1 mm | Được chấp nhận |
| Lồng vào hõm quá sát | Bị từ chối |
| `set_id` trùng / nhảy bậc / âm | Theo đặc tả: `n` là số `set_id` khác nhau; trùng hợp lệ nếu bộ đủ, nhảy bậc hợp lệ |
| `set_id` là `bool` / `float` / chuỗi | Bị từ chối |
| Tọa độ NaN / ±inf / bool | Bị từ chối |
| Đa giác suy biến, đỉnh trùng | Bị từ chối |
| Nghiệm rỗng | Hợp lệ, `n = 0`, WA = L×W |
| `placements` không phải list / thiếu khóa | Bị từ chối |

**Khác biệt có chủ ý so với đặc tả:** checker dùng `EPS = 1e-8` cho khớp đỉnh, biên vải và khe, trong khi đề cho ε = 1e-6. Checker vì vậy **nghiêm ngặt hơn** đề: ví dụ một đa giác nằm ngoài vải 5e-7 mm bị từ chối dù đặc tả chấp nhận (đã thử). Đây là hướng an toàn (không sinh dương tính giả) nhưng có thể loại oan nghiệm hợp lệ theo checker BTC.

**Không thể kiểm chứng:** checker chấm thật của BTC không có trong repo hay máy này; tất cả kết luận trên là đối chiếu với mô tả văn bản, không phải chạy checker chính thức.

## 6. Audit nudge (`nesting/nudge.py`)

3 test property mới trong `tests/test_nudge_properties.py` đều đạt, kiểm trên 40 đa giác ngẫu nhiên (3–12 đỉnh, có lõm):

- Góc xoay khôi phục bằng phép khớp cứng: **|θ| ≤ 1e-6 + 1e-12 rad**; phần dư khớp ≤ 1e-9 mm → đúng là phép biến đổi cứng, không scale.
- Không lật: dấu diện tích có hướng được giữ nguyên; mọi cặp khoảng cách đỉnh–đỉnh bảo toàn (sai khác ≤ 1e-9 mm) → hình dạng không đổi.
- Nghiệm sau nudge vẫn hợp lệ, cùng số bộ; đa giác vẫn nằm trong tấm vải.
- Hình tròn và các trường `set_id`/`piece_id` không bị đổi; nudge có tính tất định.

Trên dữ liệu thật: với 10 case lấy mẫu (5 held-out + 5 phát triển), chạy lại `nudge` từ nghiệm gốc cho ra file **trùng khít** bản `-nudged` đã lưu; **dịch chuyển đỉnh lớn nhất 0,00037 mm** (< 0,0006 mm tài liệu ghi). Toàn bộ 1.000 nghiệm `-nudged` đã được kiểm hợp lệ ở mục 4.

Giới hạn: điều này chứng minh nudge hợp lệ về hình học, **không** chứng minh checker công bố trên website là checker chấm chính thức; mã worker của website không có trong repo nên không chạy lại được.

## 7. Audit deadline

Đọc mã: `nesting/batch.py` chạy mỗi case trong process group riêng và `killpg` sau `--limit`; `nesting/optimize.py` chừa 20% ngân sách, giám sát worker rồi `terminate`/`kill`; `__main__` cộng thêm thời gian đọc input, validate và in output **ngoài** ngân sách tìm kiếm. `--seconds` không phải deadline toàn tiến trình.

Số đo trên `set_000000.json` (case phát triển), `--seconds 115`:

```sh
/usr/bin/time -p .venv/bin/python -m nesting optimize data/training/train/set_000000.json \
  --seconds 115 --binary vendor/packingsolver-build/src/irregular/packingsolver_irregular
```

**real 51,62 s** (user 117,90 s), nghiệm 29 bộ hợp lệ. Lượt này hội tụ sớm nên không phải trường hợp xấu nhất.

Kiểm thêm đường giám sát khi worker không chịu dừng: binary giả `sleep 100`, `--seconds 5` → **real 4,35 s** (≈ 0,8 × 5 s + dọn tiến trình).

Phân tích trường hợp xấu nhất: tổng ≤ khởi động + 0,8·(115 − khởi động) + 0,5 s chờ kill + đọc checkpoint + validate/output ≈ **93,5 s < 120 s** cho `--seconds 115`; với `--seconds 120` ≈ 98 s. Đường `nesting.batch --limit 120` còn chắc chắn hơn: nó truyền `--seconds 96` và tự kill ở 120 s (đã có test `test_batch_timeout_kills_solver`).

**Không bảo đảm deadline cứng:** `nesting solve --seconds 115` dùng gần trọn 115 s tìm kiếm rồi mới validate; với `--seconds 120` nó có thể vượt 2 phút. Chỉ `nesting.batch`/`nesting.evaluate` là có kill cứng, và cách BTC đo thời gian vẫn chưa được công bố.

## 8. Audit schema output theo đặc tả BTC

Quét toàn bộ 1.000 nghiệm đã lưu (4 thư mục): **414.095 điểm đặt, 0 vi phạm schema**.

- Khóa cấp cao nhất đúng `{"placements"}`; mỗi điểm đặt đúng `{set_id, piece_id, vertices}` hoặc `{set_id, piece_id, center}`.
- `set_id` là `int` thật (không bool/float); thực tế liên tục từ 0: held-out 0–33, phát triển 0–35.
- `piece_id` luôn thuộc input; đa giác có đúng số đỉnh và đúng thứ tự (đã kiểm bằng khớp cứng), hình tròn chỉ có `center`.
- Mọi tọa độ hữu hạn (không có literal `NaN`/`Infinity` trong file), đủ bộ theo `nesting.validate`.

## 9. Nhất quán bằng chứng

- Tổng tính lại từ JSONL khớp chính xác `docs/KET-QUA-HELDOUT.md` và `evidence/heldout-summary-0e01a4a.json` (mục 3).
- `evidence/site-checker-1000-summary.json` tự nhất quán và khớp số trong `docs/KIEM-TRA-WEBSITE.md`: 1.000 case, 529 case bị báo lỗi, 1.010 cặp, khoảng cách nhỏ nhất 1,00101 mm, lớn nhất 13,85045 mm, 0 cặp dưới 1 mm, sau nudge 1.000/1.000 pass. **Không kiểm lại được** từng case vì repo chỉ giữ bản tổng hợp, không giữ dữ liệu thô của checker website.
- `evidence/upper-bound-inflated.json`: tự tính lại từ 1.000 hàng cho đúng phần tóm tắt (không case nào chạm cận, trung bình 0,792034, trung vị 0,8, siết cận trung vị 0, tối đa 1); không case nào có `sets > inflated_upper` hay `inflated_upper > area_upper`; đúng 200 held-out + 800 phát triển. Công thức cận `floor((L·W + L + W + π/4) / diện tích phình 0,5 mm)` được tính lại độc lập bằng Shapely buffer trên 22 case mẫu: khớp 22/22.
- `evidence/optimization-round-{150s,polish,descending}.json`: đếm lại từ các hàng cho 0/10 cải thiện, 10/10 giữ nguyên, khớp trường khai báo.
- `evidence/sparrow-comparison.json`: `matched_baseline = 2` khớp đúng 2 hàng có `fits_baseline = true`; cấu hình mạnh hơn 0/10 cải thiện.

## 10. Phát hiện và lỗi nghi ngờ

**F1 (mức trung bình, bằng chứng/tài liệu) — nghiệm đã lưu không phải placements của lượt chạy trong bằng chứng.**
`results/solutions-0e01a4a` lệch 39/200 case so với `evidence/heldout-adaptive-0e01a4a.jsonl` (37 case −1 bộ, 2 case −2 bộ; tổng 3.539 so với 3.580). Tên thư mục chỉ ghi commit. Hệ quả: báo cáo held-out vẫn đúng số học (mục 3), nhưng không có placements nào chứng minh hình học của đúng lượt được ghi. Tái hiện: đoạn script ở mục 4.

**F2 (mức thấp, robustness) — checker ném `GEOSException` với tọa độ hữu hạn cực lớn.**
Với đa giác đầu vào hợp lệ và điểm đặt `[[0,0],[1e308,0],[0,1e308],[0,0]]`, phép khớp cứng tràn số (`real/imaginary → inf → nan`) và `Polygon` của Shapely ném `GEOSException: IllegalArgumentException: Points of LinearRing do not form a closed linestring` thay vì trả `Result(valid=False)`. Tọa độ 1e200 / 1e160 được từ chối bình thường. Không ảnh hưởng dữ liệu thật (tọa độ ≤ vài nghìn mm) nhưng một checker không nên crash. Đã ghi bằng test `xfail` `test_extreme_finite_coordinates_are_rejected_without_crashing`.

**F3 (mức thấp, hướng an toàn) — checker nghiêm ngặt hơn đặc tả.**
`EPS = 1e-8` thay vì ε = 1e-6: có thể từ chối nghiệm mà BTC chấp nhận (ví dụ ngoài vải 5e-7 mm). Không thể sinh trường hợp checker nhận mà BTC từ chối trong điều kiện thực tế, trừ khác biệt số học double rất nhỏ.

**F4 (thông tin) — `--seconds` không phải deadline.**
Chỉ `nesting.batch`/`evaluate` có kill cứng; `solve --seconds 120` có thể vượt 2 phút. Đã ghi trong README, nhắc lại để tránh hiểu nhầm.

## 11. Rủi ro còn lại

- Checker nội bộ và checker website đều chưa được BTC xác nhận là bản chấm chính thức; kết quả hợp lệ nội bộ không bảo đảm điểm.
- Tập giữ riêng đã được xem; không còn là đánh giá độc lập cho các lần chỉnh thuật toán sau.
- Không có placements của đúng lượt chạy held-out; hình học của lượt đó chưa được kiểm chứng.
- Số bộ chưa được chứng minh tối ưu; cận diện tích và cận phình chỉ là cận trên.
- Deadline thực tế phụ thuộc tải máy và cách BTC đo; chưa có bảo đảm cứng ngoài `batch`.
- Nghiệm được sinh bằng tìm kiếm theo thời gian nên không tất định; hai lượt cùng mã cho kết quả khác nhau (chính là F1).
- Quyền dùng dữ liệu, mã viết trước, binary PackingSolver và thư viện vẫn cần BTC xác nhận.

## 12. Không thể kiểm chứng tại đây

- Checker chính thức của BTC và môi trường/máy chấm, cách đo thời gian.
- Checker công bố trên website: không có mã trong repo (chỉ SHA-256), không chạy lại trong lượt này.
- Dữ liệu thô của lượt đối chiếu website 1.000 case (chỉ có bản tổng hợp).
- Đúng placements của lượt chạy held-out đã ghi trong bằng chứng.
- Việc tái lập số đo thời gian gốc trên xiroserver (khác máy, khác tải).
- Tính tối ưu của nghiệm.

## 13. Thay đổi trong repo

Chỉ thêm (không sửa `nesting/`, không commit):

- `tests/test_validate_edges.py` — 16 test biên + 1 `xfail`.
- `tests/test_nudge_properties.py` — 3 test property.
- `docs/KIEM-CHUNG.md` — báo cáo này.
