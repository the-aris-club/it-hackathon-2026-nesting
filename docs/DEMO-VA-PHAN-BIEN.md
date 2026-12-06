# Kịch bản demo và phản biện — bản nháp

Thể lệ mô tả tối đa 12 slide, 5 phút thuyết trình, 3 phút hỏi đáp và video tối đa 3 phút. Cần kiểm tra lại quy định cuối cùng của BTC.

Đã chuẩn bị `deliverables/IT-Hackathon-Ban-nhap.pptx`: 8 slide có ghi chú thuyết trình và số liệu từ một lượt benchmark nội bộ. Đây là **bản nháp**, chưa có tên đội, chưa xác nhận thể lệ hoặc checker và chưa sẵn sàng nộp. Hãy rà soát nội dung, thay thông tin thực và cập nhật sau khi BTC phản hồi.

## Dàn ý 8 slide

1. Bài toán và mục tiêu: nhiều bộ hoàn chỉnh hơn, không chỉ nhiều mảnh.
2. Ràng buộc: không lật, khe 1 mm, đủ bộ, thời gian, JSON.
3. Kiến trúc: input → nghiệm nền → thử mục tiêu → kiểm tra → checkpoint → output.
4. Thuật toán: PackingSolver cho nghiệm ứng viên; thử nhiều mục tiêu; không xem thất bại là chứng minh bất khả thi.
5. Kiểm chứng: số lượng, biến đổi cứng, biên và khoảng cách; checker BTC cần đối chiếu.
6. Kết quả: chỉ trình bày phép đo có thể tái lập; phân biệt tập phát triển, giữ riêng và test BTC.
7. Ứng dụng, giới hạn và phương án dự phòng khi quá thời gian.
8. Vai trò đội, AI, thư viện, khai báo và hướng phát triển.

## Video tối đa 3 phút

0:00–0:25 giới thiệu đề; 0:25–1:10 nhập dữ liệu; 1:10–2:10 chạy solver và kiểm tra kết quả; 2:10–2:40 giải thích kết quả; 2:40–3:00 nêu giới hạn và AI. Dùng bản ghi thật, không dựng kết quả hoặc gọi checker nội bộ là checker chính thức.

Đã tạo `results/demo-nhap-0e01a4a.mp4` dài 35 giây: video tĩnh không lời, có hình xếp từ nghiệm thực trên test phát triển. **Đây chỉ là bản nháp minh họa**, không phải video thao tác chương trình hoặc bản cuối để nộp. Cần bổ sung bản ghi demo thật, thuyết minh, thông tin đội và kết quả đã xác minh.

Đã bổ sung `deliverables/Demo-nghien-cuu-khong-loi.mp4` dài khoảng 62,5 giây, gồm đoạn ghi thao tác thật trên website với nghiệm baseline và phần mở/kết nháp. Video không có lời, chưa trình bày chạy solver và chưa xác nhận website là checker BTC; cần đội bổ sung thuyết minh, ghi phần chạy thật và duyệt trước khi nộp. Xem `docs/KIEM-TRA-WEBSITE.md` về giới hạn giao diện.

## Câu hỏi phản biện

- **Có chứng minh tối ưu không?** Không, trừ khi nghiệm chạm một cận trên hợp lệ hoặc có chứng chỉ độc lập.
- **AI làm gì?** Hỗ trợ khảo sát, viết mã và kiểm thử; đội phải hiểu, kiểm tra và khai báo chính xác.
- **Vì sao không vi phạm mạng?** Các dependency phải được chuẩn bị trước; solver không cần truy cập mạng trong lúc chạy.
- **Nếu solver thất bại?** Trả nghiệm đã kiểm tra gần nhất hoặc danh sách rỗng hợp lệ; không xuất nghiệm dở dang.
- **Tập giữ riêng có phải test BTC?** Không. Nó chỉ là tập nội bộ từ dữ liệu công khai.
