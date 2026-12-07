# Đối chiếu với checker công bố trên website

Công cụ nghiên cứu chạy **chính mã checker** mà website cuộc thi công bố, không qua giao diện (giao diện giới hạn 400 mảnh và chỉ thử 4 góc cố định khi nạp `vertices`).

## Nguồn checker

- Trang: <https://it-hackathon-2026.vercel.app/>
- Worker: `https://it-hackathon-2026.vercel.app/assets/layoutAnalysis.worker-ClhI_8TV.js`
- SHA-256 của bản đã kiểm tra: `707eb94db130da8a1c61be21bbfdb58a635995837cc1f74e9ec36fbf0e9707a2`

Không chép mã worker vào repo: đây là mã của bên thứ ba, có thể đổi phiên bản. Tải lại và đối chiếu SHA trước khi dùng:

```sh
curl -fsSL 'https://it-hackathon-2026.vercel.app/assets/layoutAnalysis.worker-ClhI_8TV.js' -o /tmp/layoutAnalysis.worker.js
shasum -a 256 /tmp/layoutAnalysis.worker.js
```

## Chạy

Cần Node.js. Danh sách case là mảng JSON các cặp `{input, solution}`:

```sh
node tools/site_checker/harness.mjs /tmp/layoutAnalysis.worker.js '[{"input":"data/training/train/set_000000.json","solution":"results/solutions-0e01a4a-nudged/set_000000.json"}]'
```

Mỗi dòng kết quả gồm `valid`, `n`, `WA`, `util`, `errorCount`, `gapPairs` và `firstErrors`.

## Cách quy đổi

Với mỗi placement, harness tính phép xoay khớp tốt nhất bằng bình phương tối thiểu trên các đỉnh, rồi biểu diễn vị trí theo `{uid, kit: set_id, piece: piece_id, rot, x, y}` mà worker dùng: tâm đa giác đặt tại `(x + bán kính, y + bán kính)`. Đa giác kiểm tra là bản dựng lại chính xác từ đa giác gốc, đúng như mô tả của đề.

## Giới hạn

Checker này **chưa được BTC xác nhận** là bản chấm chính thức. Kết quả chỉ chứng minh output hợp lệ theo mã công bố, không chứng minh điểm hay thứ hạng. Chi tiết các lần đối chiếu: `docs/KIEM-TRA-WEBSITE.md`.
