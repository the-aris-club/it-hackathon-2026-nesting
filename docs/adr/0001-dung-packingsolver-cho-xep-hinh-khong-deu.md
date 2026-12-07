# Dùng PackingSolver cho xếp hình không đều

Tự viết bộ giải hình học không đều cho deadline cuộc thi là rủi ro lớn và khó có bằng chứng chất lượng. Nhóm chọn PackingSolver (giấy phép MIT) làm lõi, bọc bằng adapter riêng, checker nội bộ độc lập và quy trình benchmark có kiểm soát. Đổi lõi sau này sẽ kéo theo toàn bộ định dạng certificate, nên quyết định khó đảo ngược.

**Considered Options**: tự viết heuristic dựa trên No-Fit Polygon; dùng thư viện xếp hình thương mại.

**Consequences**: phụ thuộc bên thứ ba và chuỗi thư viện; phải rà giấy phép và xin BTC xác nhận trước khi nộp.
