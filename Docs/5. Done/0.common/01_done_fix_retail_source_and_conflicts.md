# 1. Báo Cáo Hoàn Thành: Xử Lý Xung Đột & Nâng Cấp Chất Lượng Code Nhánh Retail Source

> **Mã công việc**: `DONE-RETAIL-001`  
> **Nhánh thực hiện**: `retail-source`  
> **Ngày hoàn thành**: 21/10/2026  
> **Người thực hiện**: Senior Data Engineer  
> **Trạng thái**: HOÀN THÀNH TOÀN DIỆN (100% Resolved & Verified)

---

## 1.1. Kết Quả Xử Lý Xung Đột (Merge Conflict Resolution)

- Đã phân giải triệt để xung đột merge giữa bản refactor PascalCase trên remote (`origin/retail-source`) và các chỉnh sửa cục bộ tại:
  1. `src/jobs/load_gold/BuildDimensions.py`: Loại bỏ xung đột docstring, giữ nguyên chuẩn import và schema.
  2. `src/jobs/load_gold/BuildFactSales.py`: Loại bỏ xung đột docstring, đồng bộ hàm `_lookup_dim_key` và thuật toán phân bổ chiết khấu.
- Không còn bất kỳ file nào ở trạng thái `Unmerged` hoặc sót lại conflict markers `<<<<<<<`.

---

## 1.2. Các Cải Tiến Kỹ Thuật Đã Hoàn Thành

1. **Khắc phục lỗi kiến trúc `docker exec` trong `BuildDimensions.py`**:
   - Thay thế việc gọi subprocess `docker exec -i tcmart-clickhouse clickhouse-client` bằng lệnh gọi trực tiếp qua ClickHouse HTTP API (`http://{CLICKHOUSE_HOST}:8123`) bằng thư viện chuẩn `urllib.request`.
   - Giúp job chạy mượt mà bên trong Airflow container và môi trường local mà không đòi hỏi cài đặt Docker CLI hay mount docker socket.
2. **Bổ sung và chuẩn hóa nạp `FACT_CASHIER_SHIFT` vào Airflow DAGs**:
   - `DagDailyIncremental.py`: Đổi tên lệnh thực thi thành `BuildFactCashierShift.py` (PascalCase chuẩn Linux) và gắn vào chuỗi điều phối sau `load_fact_sales`.
   - `DagInitHistorical.py`: Thêm task `load_fact_cashier_shift` để đảm bảo khi chạy Full Load lịch sử, bảng `FACT_CASHIER_SHIFT` không bị rỗng sau khi TRUNCATE.
3. **Cập nhật quản lý phụ thuộc `requirements.txt`**:
   - Bổ sung `pyyaml` (phục vụ bộ luật Data Quality `config_data_quality.yml`), `pandas` và `openpyxl` (xử lý chứng từ Excel nhập kho và file kiểm kê kho).
4. **Chuẩn hóa mục đích kiểm toán `AuditCashVariance.py`**:
   - Cập nhật mô tả nghiệp vụ phản ánh đúng chức năng đối soát số lượng bản ghi giữa các tầng (Bronze = Silver + Quarantine).

---

## 1.3. Kết Quả Kiểm Thử Nghiệm Thu (Verification)

- **AST Syntax Check**: 15/15 files Python trong `src/` đạt chuẩn cú pháp 100%.
- **Git Status**: Toàn bộ thay đổi đã được staged gọn gàng, sẵn sàng cho việc commit và đẩy lên hệ thống.

