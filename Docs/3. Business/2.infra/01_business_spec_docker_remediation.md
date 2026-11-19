# 1. Đặc Tả Nghiệp Vụ & Kỹ Thuật: Chuẩn Hóa và Khắc Phục Hạ Tầng Docker (Infra Remediation)

## 1.1. Bối Cảnh Nghiệp Vụ & Hạ Tầng
- **Dự án**: TC MART Data Lakehouse.
- **Môi trường máy chủ phát triển**: macOS (Intel x86_64), 16 GB RAM vật lý.
- **Hiện trạng sự cố**:
  1. Thư mục dự án đã được đổi tên/di chuyển từ `.../project/tcmart_datalakehouse` sang `.../Đồ án/project/tcmart_datalakehouse`.
  2. Các container Docker cũ (`tcmart-clickhouse`, `tcmart-airflow`, `tcmart-mssql`, `tcmart-minio`, `tcmart-superset`) được tạo trước đó mang liên kết bind mounts trỏ tới đường dẫn tuyệt đối cũ không còn tồn tại trên máy host $\rightarrow$ Gây lỗi OCI runtime mount failure (`file does not exist`), container lập tức thoát với Exit code 127/137.
  3. Mạng Docker bị phân mảnh: Mỗi file compose (`sources`, `lakehouse`, `bi`) dùng network riêng biệt (`tcmart-sources_default`, `tcmart-lakehouse_default`, `tcmart-bi_default`), khiến các container ở tầng Lakehouse (Airflow, Steward) không thể phân giải tên miền (DNS) hoặc kết nối tới tầng Nguồn (MinIO, MSSQL).
  4. Dockerfile của Airflow (`Dockerfile.airflow`) thiếu các thư viện Python quan trọng (`clickhouse-connect`, `pyyaml`, `pandas`, `openpyxl`, `boto3`), khiến các DAG ETL báo lỗi khi import thư viện.

---

## 1.2. Yêu Cầu Kỹ Thuật Đạt Chuẩn Enterprise

### 1.2.1. Mạng Cầu Nối Thống Nhất (`tcmart-network`)
- Tất cả dịch vụ trong toàn bộ dự án (`sources`, `lakehouse`, `bi`) phải tham gia vào cùng một Docker network có tên `tcmart-network`.
- Đảm bảo các container có thể gọi nhau thông qua hostname cố định:
  - `tcmart-mssql:1433`
  - `tcmart-minio:9000`
  - `tcmart-clickhouse:8123`
  - `tcmart-airflow-db:5432`

### 1.2.2. Đảm Bảo An Toàn Dữ Liệu (Data Persistence)
- Giữ nguyên các named volumes đã có dữ liệu:
  - `tcmart-sources_mssql_data`
  - `tcmart-sources_minio_data`
  - `tcmart-lakehouse_clickhouse_data`
  - `tcmart-lakehouse_airflow_db_data`
- Việc xóa và tạo lại container (`docker rm` & `docker compose up -d`) chỉ cập nhật lại bind mount host path, tuyệt đối không xóa dữ liệu trong persistent volume.

### 1.2.3. Khởi Động Theo Pha (Phased Startup) & Giới Hạn Tài Nguyên
- Tuân thủ nghiêm ngặt giới hạn RAM của máy host 16 GB:
  - **Pha 1 (Sources)**: MSSQL (1.5GB limit) + MinIO (512MB limit) $\le$ 2.0 GB.
  - **Pha 3 (Lakehouse)**: ClickHouse (1.5GB) + Airflow DB (256MB) + Airflow (1.5GB) $\le$ 3.5 GB.
  - **Pha 4 (BI)**: Superset (768MB).
- Tách biệt kiểm thử từng pha, không khởi động ồ ạt toàn bộ hệ thống cùng lúc.

### 1.2.4. Cập Nhật Dependency Cho Airflow Image
- Bổ sung `curl` và `procps` vào tầng hệ thống Debian.
- Bổ sung các gói pip: `pyspark==3.5.1`, `pyyaml`, `clickhouse-connect`, `pandas`, `openpyxl`, `boto3`.

