# 1. Mẫu Quy Chuẩn Ghi Nhật Ký Hoàn Thành (Task Completion Log Template)

Mọi tác vụ kỹ thuật sau khi hoàn thành, kiểm thử thành công và commit Git bắt buộc phải ghi lại một file trong thư mục `Docs/5. Done/` theo đúng cấu trúc chuẩn sau:

---

### 1.1.1. Mẫu Định Dạng Bắt Buộc:

**Tác vụ X.Y:** [Tên tác vụ ngắn gọn]

- **Tên task:** Mô tả chi tiết việc đã thực hiện
- **Loại task:** `làm mới` / `feature` / `refactor` / `fixbug` / `tài liệu`
- **Người thực hiện:** [Tên tác giả]
- **Thời gian hoàn thành:** `[YYYY-MM-DD HH:mm]`
- **Tham chiếu Nghiệp vụ:** `Docs/3. Business/...`
- **Tham chiếu Plan:** `Docs/4. Plan/...`
- **Git Commit:** `[Mã commit hoặc commit message]`

---

- **Chi tiết thực hiện:**
  - Mô tả từng bước cụ thể đã can thiệp vào mã nguồn, cấu hình hoặc cơ sở dữ liệu.
  - Các file được tạo mới hoặc chỉnh sửa.
  - Kết quả kiểm thử hoặc build verification (0 Errors, pass test cases).

---

- **Rollback (Kế hoạch hoàn tác khi có sự cố):**
  - Hướng dẫn các lệnh hoặc thao tác chính xác để revert trạng thái trước khi thực hiện task nếu phát sinh lỗi nghiêm trọng.
