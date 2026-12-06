# Kiểm tra giao diện website được dẫn trong đề

Ngày 06/12/2026, thử tại <https://it-hackathon-2026.vercel.app/>. Đề nói checker được công bố trên website cuộc thi, nhưng **chưa có xác nhận của BTC rằng giao diện này được dùng để chấm chính thức**. Không nhấn nút “Nộp” và không gửi hồ sơ.

## Kết quả quan sát

1. Dán nội dung input `data/training/train/set_000000.json` vào ô JSON đầu vào để giao diện dùng một nguồn dữ liệu với 6 loại mảnh.
2. Nạp `results/site-baseline-17.json`, là nghiệm baseline gồm 17 bộ / 204 mảnh. Giao diện hiển thị **“Vi phạm 0”** và “Không có vi phạm nào! Mọi mảnh đều hợp lệ.” Ảnh: `evidence/website-baseline.png`.
3. Giao diện hiển thị lại output với mã mảnh như `E1`, `A2`, thay vì ID gốc như `piece0`. Vì vậy không mặc định JSON được website xuất ra tuân thủ cùng quy tắc ID của bài thi.
4. Trên cùng input, nạp `results/set_000000-packing-30.json`, nghiệm 30 bộ có góc xoay tự do và được checker nội bộ chấp nhận. Giao diện báo **“Tệp bố trí không hợp lệ”** và giữ lại bố trí cũ. Ví dụ một mảnh trong tệp có góc khoảng 89,394944°.

Có thể tạo lại tệp baseline trên máy đã cài dependency bằng lệnh dưới. Output chỉ là dữ liệu nghiên cứu, không khẳng định được phép dùng lại trong cuộc thi:

```sh
.venv/bin/python -m nesting solve data/training/train/set_000000.json --seconds 10 > results/site-baseline-17.json
```

Kiểm tra tĩnh bundle [index-DDIBCydP.js](https://it-hackathon-2026.vercel.app/assets/index-DDIBCydP.js), SHA-256 `db342bf2d90610ffe57d47591fff0f12cb1dba50479ca769f1dbf14a537bb338`, cho thấy nhánh khôi phục góc từ `vertices` thử các góc 0°, 90°, 180°, 270°; còn một nhánh khác đọc các trường `rotation`, `x`, `y`. Bundle cũng đặt giới hạn 400 mảnh cho giao diện. Đây là quan sát về **một phiên bản giao diện**, không phải xác nhận về checker chấm bài.

**Không kết luận nghiệm 30 bộ sai chỉ từ thông báo nạp thất bại.** Đề cho phép xoay bất kỳ và quy định output bằng các đỉnh, trong khi giao diện có thể có giới hạn nhập riêng. Cần hỏi BTC cách nộp và checker chính thức.

## Chạy trực tiếp checker công bố

Giao diện có giới hạn nhập riêng (400 mảnh, và nhánh khôi phục góc từ `vertices` chỉ thử 0/90/180/270°), nên thử qua giao diện không đủ kết luận về nghiệm. Checker mà trang chạy nằm trong worker công khai `/assets/layoutAnalysis.worker-ClhI_8TV.js` (SHA-256 `707eb94db130da8a1c61be21bbfdb58a635995837cc1f74e9ec36fbf0e9707a2`). Chạy chính mã worker đó trong Node với dữ liệu đầu vào của đề (không sửa mã checker) cho kết quả:

| Nghiệm | Số mảnh | Kết quả checker của trang |
|---|---:|---|
| Baseline trên `set_000000.json` | 204 | Hợp lệ, 17 bộ |
| 30 bộ trên `set_000000.json` | 360 | Hợp lệ, 30 bộ |
| 26 bộ trên `set_000002.json` | 676 | Hợp lệ, 26 bộ |

Như vậy checker chấp nhận cả nghiệm có 676 mảnh và góc xoay tự do; lỗi trước đó là của đường nhập liệu giao diện. WA tính lại khớp checker nội bộ: 4.734.218,715235 cho baseline; 1.472.150,673945 cho 30 bộ; 1.709.294,045390 cho 26 bộ.

Cách chạy lại: dùng `F(problem, rotation, x, y)` của worker, trong đó tâm đa giác đặt tại `(x + bán kính, y + bán kính)`; chuyển mỗi placement thành mục `{uid, kit: set_id, piece: piece_id, rot, x, y}` với `rot` là góc khớp tốt nhất theo bình phương tối thiểu và `(x,y)` suy từ tâm đa giác đã nộp. Đa giác dùng để kiểm tra là bản dựng lại chính xác từ đa giác gốc, đúng như đề mô tả. Vì đây là mã minified của trang, không chép nó vào repo; chỉ đối chiếu URL và SHA-256 ở trên.

### Đối chiếu toàn bộ 1000 case

Chạy toàn bộ 1000 file dữ liệu công khai (200 case giữ riêng + 800 case phát triển) bằng engine adaptive, ngân sách 96 giây/case, 8 tiến trình song song trên xiroserver; mỗi nghiệm đã qua checker nội bộ trước khi lưu. Đưa từng nghiệm vào checker của trang:

- **1000/1000** nghiệm hợp lệ theo checker nội bộ.
- **529/1000** nghiệm bị trang báo `GAP_VIOLATION` (chỉ lỗi này), tổng cộng **1010 cặp** mảnh.
- Đo độc lập 1010 cặp bằng khoảng cách đa giác: nhỏ nhất **1,00101 mm**, lớn nhất 13,85045 mm; **không cặp nào dưới 1 mm**. Cả 529 trường hợp là dương tính giả.
- Nguyên nhân quan sát được: hàm kiểm tra giao cạnh coi hai đoạn gần song song là trùng nhau khi |tích chéo| ≤ 1e-12, rồi kiểm tra hộp bao; hai cạnh song song cách nhau vài mm mà hình chiếu chồng nhau vẫn bị coi là giao.

Để đối chiếu tiếp, mỗi mảnh được xoay thêm `δ = 1e-6·(2·((i·0,6180339887) mod 1) − 1)` rad quanh tâm và dời tối thiểu để vẫn nằm trong tấm vải; việc này do `nesting/nudge.py` thực hiện và được kiểm thử tự động. Chạy lại: `.venv/bin/python -m nesting.nudge input.json solution.json output.json`. Đây vẫn là phép biến đổi cứng hợp lệ, dịch chuyển tối đa dưới 0,0006 mm.

Kết quả sau điều chỉnh: **1000/1000 pass checker của trang**, đồng thời **1000/1000 vẫn hợp lệ theo checker nội bộ**. Phép chỉnh này không che một vi phạm thật: mọi cặp bị báo đã được đo lại trước khi chỉnh, và biên sau chỉnh vẫn lớn hơn 1 mm trừ tối đa 0,0006 mm.

Giới hạn: checker của trang chưa được BTC xác nhận là bản chấm chính thức. Kết quả chứng minh output hợp lệ theo mã checker công bố, không chứng minh điểm hay thứ hạng của cuộc thi.

## Video

`deliverables/Demo-website-baseline-khong-loi.mp4` ghi thao tác nạp bố trí baseline vào giao diện và mở bảng 0 vi phạm. `deliverables/Demo-nghien-cuu-khong-loi.mp4` ghép phần mở/kết nháp với đoạn ghi này, dài khoảng 62,5 giây. Cả hai không có lời và không chứng minh website là checker chính thức; cần đội thuyết minh và hoàn thiện trước khi cân nhắc nộp.
