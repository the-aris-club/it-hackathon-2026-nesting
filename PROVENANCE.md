# Nguồn và giấy phép

| Thành phần | Nguồn | Tình trạng |
|---|---|---|
| Dữ liệu huấn luyện | https://github.com/miqua2308/ITHackathon, `74dc598ba24ae50e4b483cc6d452a932927db66c` | Không thấy tệp license trong repository; hỏi BTC trước khi tái phân phối hoặc dùng ngoài phạm vi được phép. Không commit dữ liệu. |
| PackingSolver | https://github.com/fontanf/packingsolver, `c3b60a6dfd7f852f2b4bb77f390a4510fd0752d4` | Repository ghi MIT; đã build trên macOS và tích hợp chế độ thử số bộ cố định. Rà giấy phép dependency trước khi phân phối binary. |
| Shapely | https://github.com/shapely/shapely | Dependency của checker; kiểm tra giấy phép của Shapely và các dependency đóng gói khi phân phối. |
| AI | OpenAI GPT-6.1 Terra trong OpenCode | Hỗ trợ khảo sát, thiết kế, viết mã, kiểm thử và tài liệu. Người dự thi cần kiểm tra, hiểu và khai báo phạm vi sử dụng thực tế theo mẫu BTC. |

Repository thử nghiệm này không cấp quyền sử dụng tài nguyên của bên thứ ba. Không coi ghi chép này là giấy phép hay xác nhận của BTC.

Kiểm kê file license tìm thấy trong cây build và các thư viện động trên xiroserver: `docs/PHU-THUOC-VA-GIAY-PHEP.md`. Kiểm kê đó chưa chứng minh đầy đủ nghĩa vụ phân phối.
