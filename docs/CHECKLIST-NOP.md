# Checklist trước khi nộp bài

**Trạng thái: chưa đủ điều kiện nộp chính thức.** Các tài liệu và mã trong repo chỉ là bản nghiên cứu trước cuộc thi.

## Đội dự thi và BTC

- [ ] Thành lập đội **3–5 người đủ điều kiện**, chỉ định trưởng đội và phân công việc thực tế.
- [ ] Điền thông tin đội, đề tài và phần thuyết minh theo mẫu BTC; không tự điền hay gửi thông tin định danh nhạy cảm khi chưa xác nhận yêu cầu.
- [ ] Duyệt và gửi câu hỏi ở `docs/CAU-HOI-BTC.md`; xác nhận giờ khóa mã, hạn nộp, tiêu chí giải và cách kết hợp leaderboard.
- [ ] Xác nhận đề chính thức, môi trường chấm, định dạng vào/ra, cách đo 2 phút và checker chính thức.
- [ ] Xác nhận phạm vi được phép sử dụng lại mã viết trước, thư viện, binary và dữ liệu; khai báo theo quy định BTC.

## Sản phẩm

- [ ] Tạo repo chính thức đúng thời điểm và cho BTC quyền đọc theo thể lệ; không nhầm repo nghiên cứu này với repo nộp.
- [x] Đối chiếu output với checker công bố trên website: 1000/1000 pass sau điều chỉnh góc hợp lệ (xem `docs/KIEM-TRA-WEBSITE.md`); vẫn cần BTC xác nhận đây là checker chấm chính thức.
- [x] Thêm `--deadline` (giới hạn cứng toàn tiến trình, có test CLI) và kiểm chứng deadline nội bộ; **vẫn cần** kiểm tra offline/deadline trên môi trường BTC vì `--seconds` một mình không phải deadline cứng.
- [x] Kiểm chứng nội bộ 2.000 nghiệm đã lưu, schema output, nudge, checker biên: `docs/KIEM-CHUNG.md`. Phát hiện còn mở: placements đã lưu không khớp đúng lượt held-out trong bằng chứng (F1); checker ném `GEOSException` với tọa độ cực lớn (F2, đã sửa).
- [ ] Hoàn tất rà giấy phép của PackingSolver và mọi dependency được phân phối, cộng với quyền dùng dữ liệu; kiểm kê sơ bộ ở `docs/PHU-THUOC-VA-GIAY-PHEP.md`.
- [ ] Khai báo trung thực AI và mã bên thứ ba theo mẫu chính thức; thành viên phải hiểu và giải thích được giải pháp.

## Hồ sơ và trình bày

- [ ] Cập nhật `deliverables/IT-Hackathon-Ban-nhap.pptx` bằng tên đội, kết quả được phép sử dụng và xác nhận mới nhất; giới hạn slide theo BTC.
- [ ] Bổ sung thuyết minh và ghi thao tác chạy solver; video 62,5 giây hiện có ghi website với baseline nhưng không có lời và chưa thể xem là video nộp cuối cùng.
- [ ] Luyện thuyết trình và phản biện trong giới hạn BTC; chuẩn bị trả lời về checker, thời gian, AI và giới hạn thuật toán.
- [ ] Kiểm tra README, link repo, slide, video và mốc khóa mã; chỉ gửi/nộp sau khi đội duyệt.

Các giới hạn thời gian và số slide ở trên dựa trên thể lệ hiện có; BTC có thể cập nhật và cần xác nhận.
