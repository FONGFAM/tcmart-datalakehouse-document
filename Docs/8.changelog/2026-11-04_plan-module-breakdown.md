# Changelog — Phân rã kế hoạch theo module

- Date: 2026-11-04
- Branch: `main`
- Source: `review-3.11.md`

## Changes

- Giữ `Docs/4. Plan/0.common/` cho mục tiêu chung, phạm vi, phụ thuộc và
  Definition of Done.
- Tách kế hoạch triển khai thành các module:
  - `1.source_oltp`
  - `2.infra`
  - `3.bronze_lake`
  - `4.silver_lake`
  - `5.gold_lake`
  - `6.pipeline`
  - `7.bi_dashboard`
- Tổ chức `Docs/4. Plan/` chỉ chứa kế hoạch thực thi; không chứa bản sao
  Business, Technical hoặc Diagram.
- Chuyển các tài liệu phân loại nhầm trong Plan về đúng thư mục chuyên môn.
- Đánh số file theo thư mục: `0.1_*` trong `0.common`, `1.1_*` trong
  `1.source_oltp`, `2.1_*` trong `2.infra` và tương tự cho các module.
- Khôi phục nội dung plan gốc và các checkbox theo dõi tiến độ; chỉ bổ sung
  checklist cho các module mới.
- Chuẩn hóa đánh số heading trong toàn bộ `Docs/4. Plan/` theo cấp:
  `1`, `1.1`, `1.1.1` và các cấp tương ứng.
- Mở rộng chuẩn hóa heading cho toàn bộ `Docs/`, gồm Technical, Business,
  Done, Test và ADR; Diagram được rà soát theo định dạng Mermaid.
- Đánh số tên file tài liệu theo từng thư mục trong toàn bộ `Docs/`, giữ quy
  ước chữ thường `snake_case` sau tiền tố số thứ tự.
- Cập nhật các liên kết nội bộ sau khi đổi tên file và sửa các tham chiếu
  bị lặp tiền tố số trong tài liệu.

## Preservation

- Không sửa `review-3.11.md`.
- Các thay đổi trên Diagram, Done và Test chỉ thực hiện theo yêu cầu chuẩn hóa
  đánh số tài liệu; nội dung nghiệp vụ hiện có được giữ nguyên.
