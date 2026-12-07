# Điều chỉnh góc tối thiểu để tránh dương tính giả của checker công bố

Checker worker trên website báo giao cạnh sai khi hai đoạn gần song song có |tích chéo| ≤ 1e-12: nó chuyển sang nhánh "trùng nhau" rồi so hộp bao, nên hai cạnh cách nhau vài mm vẫn bị coi là giao. Nhóm xác minh đây là dương tính giả (1010 cặp, khoảng cách nhỏ nhất 1,00101 mm) và chọn xoay mỗi điểm đặt thêm một góc xác định ≤ 1e-6 rad quanh tâm, dời tối thiểu để vẫn nằm trong vải, rồi chỉ chấp nhận nếu checker nội bộ vẫn hợp lệ.

**Considered Options**: tăng khe xếp lên nhiều mm (giảm chất lượng đóng gói); bỏ qua checker website (không đối chiếu được); báo lỗi BTC và dừng (vẫn nên báo, nhưng không giải quyết được việc kiểm tra).

**Consequences**: nghiệm đã chỉnh vẫn là phép biến đổi cứng hợp lệ và giữ khe > 1 mm; đây là workaround cho lỗi của checker, không phải bằng chứng nghiệm gốc sai. Đã ghi vào câu hỏi BTC.
