# Domain Docs

Cách các engineering skill đọc tài liệu miền của repo này khi khảo sát mã nguồn.

## Trước khi khảo sát, đọc các file sau

- **`GLOSSARY.md`** ở gốc repo (repo một bối cảnh, không có `GLOSSARY-MAP.md`).
- **`docs/adr/`**: đọc các ADR liên quan tới khu vực sắp làm việc.

Nếu file chưa tồn tại, tiếp tục bình thường; skill `domain-modeling` sẽ tạo khi thật sự có thuật ngữ hoặc quyết định được chốt.

## Cấu trúc file

Repo một bối cảnh:

```
/
├── GLOSSARY.md
├── docs/adr/
└── nesting/
```

## Dùng đúng từ vựng của glossary

Khi output đặt tên cho một khái niệm miền (tiêu đề issue, đề xuất refactor, giả thuyết, tên test), dùng đúng thuật ngữ trong `GLOSSARY.md`, không chuyển sang từ đồng nghĩa mà glossary đã loại.

Nếu khái niệm cần dùng chưa có trong glossary, ghi chú lại để bổ sung thay vì tự phát minh từ mới.

## Nêu xung đột với ADR

Nếu output mâu thuẫn với một ADR hiện có, nêu rõ thay vì âm thầm ghi đè, ví dụ: "Mâu thuẫn với ADR-0003 (điều chỉnh góc tối thiểu), nhưng nên mở lại vì...".
