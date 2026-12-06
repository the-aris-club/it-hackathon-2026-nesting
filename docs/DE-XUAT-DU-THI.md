# Dự thảo thuyết minh: Tối ưu xếp rập vải

> **Chưa sẵn sàng nộp.** Điền thông tin đội và điều chỉnh theo mẫu, quy định và xác nhận mới nhất của BTC. Mã trong repo này được xây dựng trước thời gian thi; chưa được xác nhận có thể đưa vào bài nộp.

## A. Thông tin đội

- Tên đội: **[cần điền]**
- Trưởng đội và thành viên đủ điều kiện: **[cần điền; thể lệ yêu cầu 3–5 người]**
- Đơn vị và thông tin liên hệ: **[cần điền theo yêu cầu BTC]**
- Tên đề tài dự kiến: **Tối ưu xếp rập hình học để giảm vải thừa**

Không cung cấp CCCD hoặc tài khoản ngân hàng trước khi xác nhận với BTC về thời điểm và cách thu thập.

## B. Tổng quan và tính cấp thiết

Trong cắt may, lựa chọn vị trí và góc đặt rập ảnh hưởng lượng vải sử dụng. Đề thi yêu cầu xếp các mảnh đa giác đơn hoặc hình tròn trên tấm vải chữ nhật, tối đa số bộ hoàn chỉnh, với khoảng cách giữa mảnh ít nhất 1 mm; không được lật mảnh. Đây là bài toán xếp hình không đều dưới ràng buộc hình học.

Tài liệu liên quan: [PackingSolver](https://github.com/fontanf/packingsolver), [Sparrow](https://github.com/JeroenGar/sparrow), và [bài báo Sparrow](https://arxiv.org/abs/2509.13329). Không coi thành tích công bố trên bài toán khác là bằng chứng cho bài thi này.

## C. Mục tiêu

1. Tạo nghiệm có đủ bộ, đúng hình học và đúng cấu trúc JSON theo đề.
2. Tăng số bộ hoàn chỉnh trên mỗi test trong giới hạn thời gian.
3. Đo tính hợp lệ, số bộ, thời gian, timeout và mức sử dụng vải.
4. Chạy không truy cập mạng trong khi giải; khai báo công cụ AI và nguồn bên thứ ba.

## D. Phương pháp đề xuất

- Xây phương án nền theo khung bao để sớm có nghiệm dự phòng.
- Dùng PackingSolver irregular để thử các mục tiêu số bộ, cho phép xoay và không phản chiếu. Số bản sao mỗi loại bằng số bộ mục tiêu nhân số lượng trong bộ.
- Kiểm tra nghiệm trên hình học gốc, lưu nghiệm hợp lệ tốt nhất bằng checkpoint và chừa thời gian xuất kết quả.
- Đánh giá trên tập phát triển, rồi đánh giá tập giữ riêng sau khi cố định phương án. Checker nội bộ chưa thay thế checker BTC.

**Điểm cần kiểm chứng:** việc heuristic không tìm ra nghiệm không chứng minh bài toán bất khả thi; mô hình nghiên cứu không bảo đảm tối ưu toàn cục.

## E. Kết quả sơ khởi

Trên một test phát triển `set_000000.json`, baseline đạt 17 bộ; PackingSolver thử mục tiêu cố định đạt 30 bộ, theo checker nội bộ. Trên 20 test phát triển, baseline cho 20 nghiệm hợp lệ theo checker nội bộ. Đây không phải kết quả test ẩn, không phải đánh giá chính thức và không đại diện cho toàn bộ bộ dữ liệu.

Trong một lượt trên 200 test giữ riêng từ dữ liệu công khai, adaptive được checker nội bộ đánh dấu hợp lệ 200/200, cao hơn baseline về số bộ trên 199 test và bằng trên 1 test. Tổng WA thấp hơn baseline khoảng 63,29% trên chính tập này. Xem `docs/KET-QUA-HELDOUT.md` để biết phương pháp và giới hạn; không dùng các số này làm khẳng định về test bí mật hoặc khả năng đạt giải.

## F. Sản phẩm dự kiến

Chương trình đọc và xuất JSON; mã nguồn và README; quy trình benchmark; thuyết trình và demo theo giới hạn BTC. Phiên bản nộp chính thức, thành viên, lịch và quyền dùng mã viết trước đều phải xác nhận trước.
