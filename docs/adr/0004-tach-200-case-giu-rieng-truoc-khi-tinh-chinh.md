# Tách 200 case giữ riêng trước khi tinh chỉnh

Nếu vừa chỉnh thuật toán vừa xem toàn bộ dữ liệu thì mọi con số đánh giá đều bị lạc quan. Nhóm cố định manifest 200 case giữ riêng (SHA-256 `c177910981ffa0e28ec0455cc8f1210609e12f1add207f7b9cfd2a14201f3740`) trước các lần tinh chỉnh chính.

**Considered Options**: cross-validation trên toàn bộ 1000 case (chậm hơn, và việc xem lặp lại vẫn rò rỉ thông tin); không tách tập riêng (không thể đo khách quan).

**Consequences**: sau khi xem kết quả, tập này không còn độc lập cho các lần chỉnh thuật toán tiếp theo; muốn đánh giá công bằng phải tách tập mới.
