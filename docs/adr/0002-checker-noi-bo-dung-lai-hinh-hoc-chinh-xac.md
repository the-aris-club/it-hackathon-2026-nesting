# Checker nội bộ dựng lại hình học chính xác

Checker phải độc lập với solver và kiểm tra đúng thứ đề mô tả. Nhóm chọn khớp phép xoay tốt nhất bằng số phức trên các đỉnh, dựng lại bản sao cứng chính xác từ đa giác gốc, từ chối nếu đỉnh nộp lệch quá 1e-6 mm, rồi mới kiểm tra biên vải, khe 1 mm và tính đủ bộ.

**Considered Options**: kiểm tra trực tiếp đa giác tạo từ tọa độ đã nộp (đã dùng và bị loại vì che sai số làm tròn, có thể bỏ sót khe hẹp); chỉ dùng checker của website (không độc lập, không kiểm soát được phiên bản).

**Consequences**: checker nội bộ nghiêm ngặt và chậm hơn, nhưng mọi nghiệm phải qua nó trước khi lưu.
