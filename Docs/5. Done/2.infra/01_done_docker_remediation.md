# 1. Báo Cáo Hoàn Thành: Khắc Phục Lỗi Docker & Thống Nhất Mạng Lakehouse (Done)

## 1.1. Thông Tin Tổng Quan
- **Nhánh thực hiện**: `retail-source`
- **Tác vụ**: Sửa lỗi container Docker không khởi động được trên máy host và liên kết các dịch vụ thông suốt.
- **Ngày hoàn thành**: 21/10/2026
- **Người thực hiện**: Antigravity (AI Data Engineer)

---

## 1.2. Nguyên Nhân Gốc Rễ Đã Được Xác Định & Khắc Phục

1. **Lỗi Bind Mount do Di chuyển Thư mục Dự án**:
   - *Hiện tượng*: Tất cả container cũ (`tcmart-clickhouse`, `tcmart-airflow`, `tcmart-mssql`, `tcmart-minio`, `tcmart-superset`) bị thoát với Exit Code 127/137 khi `docker start`.
   - *Nguyên nhân*: Dự án được di chuyển vào thư mục cha `/Users/macos/Document/Documents/Đồ án/project/tcmart_datalakehouse`. Các container cũ tạo từ 4 tuần trước vẫn mang mount trỏ đến đường dẫn cũ không có `/Đồ án/` và tên file cũ (`01_init_gold.sql`).
   - *Xử lý*: Đã loại bỏ các container cũ bằng `docker rm` (bảo toàn 100% dữ liệu trong các named volumes `*_data`). Khi khởi động lại, Docker tự động gán đường dẫn mount mới chính xác.

2. **Cô Lập Mạng Giữa Các Docker Compose Files**:
   - *Hiện tượng*: Airflow và Java Data Steward ở tầng Lakehouse không thể kết nối tới MinIO (port 9000) hay SQL Server (port 1433).
   - *Nguyên nhân*: Mỗi file compose (`sources`, `lakehouse`, `bi`) dùng network riêng (`tcmart-sources_default`, `tcmart-lakehouse_default`, `tcmart-bi_default`).
   - *Xử lý*: Khai báo network thống nhất `tcmart-network` (`external: true`) trên cả 3 file compose (`infra/sources/docker-compose.yml`, `infra/lakehouse/docker-compose.yml`, `infra/bi/docker-compose.yml`).

3. **Thiếu Dependencies trong Airflow Image**:
   - *Hiện tượng*: DAGs ETL báo lỗi `No module named 'clickhouse_connect'`, `pyyaml`, `pandas`.
   - *Xử lý*: Đã cập nhật `infra/lakehouse/Dockerfile.airflow` cài đặt bổ sung `curl`, `procps`, `clickhouse-connect`, `pyyaml`, `pandas`, `openpyxl`, `boto3`. Image `tcmart-airflow:latest` đã được build thành công.

4. **Tối Ưu Hóa Makefile & RAM Check trên macOS**:
   - Tinh chỉnh lệnh `ram-check` tính chính xác tổng RAM khả dụng (Pages Free + Inactive + Purgeable) thay vì chỉ đọc Pages Free.
   - Thêm lệnh tự động tạo bridge network `tcmart-network` và tự động khởi tạo MinIO buckets (`tcmart-bronze`, `tcmart-silver`, `tcmart-gold`).

---

## 1.3. Kết Quả Kiểm Thử Thực Tế (Verification Log)

1. **Kiểm tra trạng thái Containers (`docker ps`)**:
   - `tcmart-mssql`: Up (healthy), cổng `1433`
   - `tcmart-minio`: Up (healthy), cổng `9000` (S3), `9001` (Console)
   - `tcmart-clickhouse`: Up (healthy), cổng `8123` (HTTP), `9900` (Native)
   - `tcmart-airflow-db`: Up, cổng `5432`
   - `tcmart-airflow`: Up, cổng `8080` (Webserver + Scheduler)
   - `tcmart-steward`: Up, cổng `8000`
   - `tcmart-superset`: Up, cổng `8088`

2. **Kiểm tra kết nối liên mạng giữa Airflow và các Service (`tcmart-airflow`)**:
   ```
   SUCCESS connecting to tcmart-minio:9000
   SUCCESS connecting to tcmart-mssql:1433
   SUCCESS connecting to tcmart-clickhouse:8123
   SUCCESS connecting to tcmart-airflow-db:5432
   ```

3. **Kiểm tra Dữ liệu & Schema**:
   - **SQL Server (`retail_pos_db`)**: Đủ 16 bảng nguồn.
   - **MinIO**: Đủ các buckets `tcmart-bronze`, `tcmart-silver`, `tcmart-gold`, `tcmart-quarantine`.
   - **ClickHouse**: Đủ 12 bảng Enterprise Star Schema trong database `gold` và 2 views phân tích (`BaoCao_DoanhThu`, `BaoCao_DoiSoatThuNgan`) trong database `mart`.
   - **Airflow Web UI**: Truy cập `http://localhost:8080/health` trả về `{"metadatabase": "healthy", "scheduler": "healthy"}`.

