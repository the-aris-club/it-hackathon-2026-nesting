# Nesting rập may 2D

Bối cảnh của đề IT Hackathon 2026: xếp các mảnh rập lên một tấm vải hữu hạn để tối đa số bộ hoàn chỉnh và giảm vải thừa.

## Language

**Mảnh (piece)**:
Một chi tiết rập cần đặt, là đa giác hoặc hình tròn.
_Avoid_: Item, shape

**Loại mảnh (piece type)**:
Nhóm các mảnh có cùng hình dạng, kích thước và số lượng cần cho một **bộ**.
_Avoid_: Part, component

**Bộ (set)**:
Một tập đủ mọi **loại mảnh** với đúng số lượng quy định.
_Avoid_: Kit (chỉ dùng khi nói về mã của checker website)

**Tấm vải (sheet)**:
Hình chữ nhật kích thước L × W mà mọi **mảnh** phải nằm trọn trong đó.
_Avoid_: Bin, fabric roll

**Khe dao cắt (cut gap)**:
Khoảng cách tối thiểu 1 mm giữa hai **mảnh**, không áp dụng với mép vải.
_Avoid_: Spacing, margin, kerf (kerf là bề rộng đường cắt, không nhất thiết bằng khe)

**Điểm đặt (placement)**:
Một **mảnh** cụ thể đã đặt, gồm chỉ số **bộ**, loại mảnh và tọa độ các đỉnh (hoặc tâm với hình tròn).
_Avoid_: Blob, item

**Nghiệm (solution)**:
Danh sách **điểm đặt**; nghiệm rỗng vẫn hợp lệ với 0 **bộ**.
_Avoid_: Layout (dành cho giao diện), output

**WA (waste area)**:
Diện tích vải thừa = L × W − số **bộ** × diện tích một bộ.
_Avoid_: Waste, leftover

**Tỷ lệ sử dụng (utilization)**:
Số **bộ** × diện tích một bộ chia cho L × W.
_Avoid_: Fill rate, efficiency

**Baseline**:
Phương pháp xếp mỗi **mảnh** trong khung bao của nó, dùng làm mốc so sánh.
_Avoid_: Greedy, naive

**Adaptive**:
Phương pháp thử nhiều mục tiêu số **bộ** bằng bộ giải hình học và giữ **nghiệm** tốt nhất đã kiểm tra.
_Avoid_: Optimizer, search

**Checker nội bộ (internal checker)**:
Chương trình kiểm tra độc lập của nhóm, dựa trên mô tả đề; không phải checker của BTC.
_Avoid_: Validator, official checker

**Checker công bố (published checker)**:
Checker chạy trên website cuộc thi; chưa được BTC xác nhận là bản chấm chính thức.
_Avoid_: Checker BTC (chỉ dùng khi BTC xác nhận)

**Tập giữ riêng (held-out split)**:
200 file tách trước khi tinh chỉnh thuật toán; đã được xem nên không còn độc lập cho các lần chỉnh sau.
_Avoid_: Test ẩn, private test

**Tập phát triển (development split)**:
800 file còn lại, dùng trong quá trình phát triển.
_Avoid_: Train set (đây không phải huấn luyện mô hình)

**Dương tính giả (false positive)**:
Checker báo vi phạm dù hình học đo độc lập cho thấy hợp lệ.
_Avoid_: Error (khi chưa xác minh)

**Điều chỉnh góc (nudge)**:
Phép xoay cực nhỏ (≤ 1e-6 rad) quanh tâm từng **điểm đặt**, vẫn là phép biến đổi cứng hợp lệ, dùng để tránh lỗi số học của **checker công bố**.
_Avoid_: Perturbation, hack

**Certificate**:
Dữ liệu bố trí do bộ giải hình học xuất ra, gồm vị trí và góc của từng mảnh.
_Avoid_: Output (khi nói về dữ liệu thô của solver)

**Lật (mirror)**:
Phép phản chiếu, không được phép trong đề.
_Avoid_: Flip
