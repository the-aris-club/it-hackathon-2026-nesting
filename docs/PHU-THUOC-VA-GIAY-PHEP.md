# Kiểm kê phụ thuộc — chưa phải kết luận pháp lý

Thông tin dưới đây chỉ mô tả bản build nghiên cứu. Cần kiểm tra lại toàn bộ license, thông báo bản quyền, phụ thuộc bắc cầu và quy định BTC trước khi phân phối hoặc nộp binary.

## Thành phần chính

| Thành phần | Phiên bản / nguồn | Vai trò |
|---|---|---|
| PackingSolver | `c3b60a6dfd7f852f2b4bb77f390a4510fd0752d4` | Solver thử nghiệm; repository có file MIT License |
| Python | 3.12.3 trên xiroserver | Chạy adapter, checker và benchmark |
| Shapely | 2.2.0 | Hình học checker nội bộ |
| NumPy | 2.5.5 trên xiroserver | Phụ thuộc của Shapely |
| PptxGenJS | 4.0.1, bản cài tạm khi tạo deck | Tạo slide nháp |
| Pillow 13.0.0, FFmpeg 9.1, browse | Công cụ tạo hình và video | Chỉ dùng tạo tài liệu, không phải lõi solver |

## Thư viện trong cây build PackingSolver

Kiểm tra file license ở thư mục gốc của các mã nguồn được CMake tải cho build local:

- Boost: `LICENSE_1_0.txt` ghi Boost Software License 1.0.
- HiGHS, JSON for Modern C++, Shape, OptimizationTools, MathOptSolversCMake, ColumnGenerationSolver, KnapsackSolver, LocalSearchSolver, MultipleChoiceSubsetSumSolver, SubsetSumSolver và TreeSearchSolver: các file license gốc kiểm tra được có tiêu đề MIT License.
- GoogleTest có file license; sự hiện diện trong cây build **không chứng minh** nó được liên kết vào binary đích.

Đây không phải danh sách đầy đủ về thư viện được liên kết, mã con, thư viện hệ thống hoặc nghĩa vụ phân phối. Với binary Linux hiện tại, `ldd` liệt kê `libz`, `libstdc++`, `libm`, `libgcc_s`, `libc` và loader hệ thống. Một số thư viện khác có thể đã được liên kết tĩnh. Bản build macOS khác bản Linux.

## Dữ liệu, mã và AI

Repository dữ liệu được đề dẫn không có license rõ ràng ở thời điểm kiểm tra. Không tái phân phối dữ liệu hoặc đưa mã nghiên cứu trước thi vào repo dự thi cho đến khi BTC xác nhận. `docs/KHAI-BAO-AI.md` ghi lại việc dùng AI và tài nguyên bên thứ ba, nhưng không thay thế mẫu khai báo chính thức.
