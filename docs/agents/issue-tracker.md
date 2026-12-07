# Issue tracker: Local Markdown

Issue và spec của repo này là các file markdown trong `.scratch/`.

## Quy ước

- Mỗi tính năng một thư mục: `.scratch/<feature-slug>/`
- Spec: `.scratch/<feature-slug>/spec.md`
- Issue triển khai: mỗi ticket một file `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, đánh số từ `01`, không gộp nhiều ticket vào một file
- Trạng thái triage ghi bằng dòng `Status:` ở đầu mỗi issue
- Bình luận và lịch sử trao đổi nối vào cuối file dưới tiêu đề `## Comments`

## Khi skill yêu cầu "publish to the issue tracker"

Tạo file mới trong `.scratch/<feature-slug>/`, tạo thư mục nếu chưa có.

## Khi skill yêu cầu "fetch the relevant ticket"

Đọc file tại đường dẫn được nêu; người dùng thường truyền đường dẫn hoặc số issue trực tiếp.
