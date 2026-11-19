# 1. Đặc Tả Nghiệp Vụ: Chuẩn Hóa Kiến Trúc, Khắc Phục Lỗ Hổng Kỹ Thuật & Đảm Bảo Tính Toàn Vẹn Pipeline

> **Mã tài liệu**: `BUS-HARDENING-001`  
> **Phân hệ**: `0.common`  
> **Mục tiêu**: Xác lập rõ quy tắc nghiệp vụ và tiêu chuẩn kỹ thuật để xử lý triệt để 6 cảnh báo phát hiện trong quá trình rà soát hệ thống.

---

## 1.1. Nghiệp Vụ Quản Trị Môi Trường Thực Thi & Đóng Gói Phụ Thuộc (Dependency Management)

### 1.1.1. Vấn đề
- Hệ thống đa nguồn tích hợp 5 nguồn dữ liệu (SQL Server, CSV, Excel `.xlsx`, JSONL, REST API).
- Các extractor và transformer yêu cầu các thư viện đặc thù:
  - `pyyaml`: Đọc cấu hình quy tắc Data Quality (`config_data_quality.yml`).
  - `pandas` & `openpyxl`: Bóc tách bảng tính Excel 2 sheets (`GRN_HEADER`, `GRN_DETAILS`) của phân hệ Chuỗi cung ứng (Procurement).
  - `boto3`: Tải trực tiếp file sao kê Fintech, sự kiện E-Commerce và dữ liệu tỷ giá vĩ mô vào MinIO Bronze mà không cần bật cụm Spark cồng kềnh.
- Môi trường ảo `.venv` trên host macOS bị gãy đường dẫn shebang interpreter do thư mục cha được đổi tên thành `Đồ án`.

### 1.1.2. Yêu cầu chuẩn hóa nghiệp vụ
1. **Single Source of Dependencies**: File `requirements.txt` phải chứa đầy đủ 8 thư viện cốt lõi: `pyspark==3.5.1`, `py4j`, `pytest`, `clickhouse-connect`, `pyyaml`, `pandas`, `openpyxl`, `boto3`.
2. **Khôi phục Virtualenv**: Môi trường ảo `.venv` trên host macOS phải được thiết lập bằng đúng `python3.10` và trỏ đúng đường dẫn tuyệt đối mới của dự án.

---

## 1.2. Tiêu Chuẩn Cách Ly Môi Trường Container (Zero Docker CLI Dependency)

### 1.2.1. Vấn đề
- Các job PySpark trong tầng Presentation (Gold Zone) như `BuildDimensions.py` cần làm sạch (TRUNCATE) bảng chiều trước khi nạp lại SCD Type 2 để tránh trùng lặp Surrogate Key.
- Việc gọi lệnh `docker exec -i tcmart-clickhouse clickhouse-client ...` bên trong code Python là vi phạm nguyên tắc bảo mật và kiến trúc container (Container không được phép và không nên có quyền điều khiển Docker Daemon của máy chủ). Khi Airflow chạy job này sẽ bị lỗi sập `FileNotFoundError: 'docker'`.

### 1.2.2. Yêu cầu kỹ thuật
- **Giao tiếp hoàn toàn qua giao thức mạng HTTP / Native Protocol**:
  Mọi thao tác quản trị DDL/DML (như `TRUNCATE TABLE`, `ALTER TABLE ... DELETE`) trên ClickHouse phải được gửi trực tiếp qua cổng HTTP `8123` (`http://{CLICKHOUSE_HOST}:8123`) bằng thư viện chuẩn Python `urllib.request` hoặc driver JDBC.
  - Chạy được ở cả môi trường Local (Host).
  - Chạy được bên trong Airflow Container / Spark Worker.
  - Không cần cài đặt `docker CLI`, không cần mount `docker.sock`.

---

## 1.3. Quy Tắc Đồng Bộ Nhất Quán Về Tên Bảng & Đường Dẫn MinIO Bronze $\rightarrow$ Silver

### 1.3.1. Vấn đề
- Hệ thống tệp MinIO (S3 Object Storage) và hệ điều hành Linux trong Docker Container là **Case-Sensitive** (phân biệt chữ hoa/thường tuyệt đối).
- Bộ trích xuất `ExtractPosToRaw.py` và `ExtractPosIncremental.py` lưu file Parquet theo PascalCase: `s3a://tcmart-bronze/Orders`, `s3a://tcmart-bronze/OrderDetail`, `s3a://tcmart-bronze/CashierShift`...
- Trong khi đó, bộ làm sạch `CleanseAndValidateData.py` duyệt danh sách theo UPPERCASE: `ORDERS`, `ORDER_DETAIL`, `CASHIER_SHIFT`...
- Nếu không có cơ chế xử lý tương thích, Spark sẽ ném lỗi `AnalysisException: Path does not exist`, dẫn đến việc bỏ sót toàn bộ các bảng hóa đơn quan trọng khi đưa vào Silver.

### 1.3.2. Yêu cầu kỹ thuật
- `CleanseAndValidateData.py` bắt buộc phải có cơ chế đọc an toàn `_read_bronze_df()` tích hợp từ điển ánh xạ hai chiều giữa UPPERCASE và PascalCase. Dù nguồn đẩy lên theo định dạng nào thì tầng Silver vẫn đọc chính xác 100%.
- Các bảng lưu trong Silver Zone (Iceberg) phải chuẩn hóa thống nhất theo chuẩn UPPERCASE (`ORDERS`, `ORDER_DETAIL`, `CASHIER_SHIFT`, `STORE`, `CUSTOMERS`, `PRODUCT`...) để các job tầng Gold (`BuildFactSales`, `BuildFactCashierShift`) truy vấn đồng nhất.

---

## 1.4. Nghiệp Vụ Bảo Đảm Tính Lũy Đẳng (Idempotency) Trong Điều Phối Airflow

### 1.4.1. Vấn đề
- Trong các Airflow DAGs (`DagInitHistorical.py`, `DagDailyIncremental.py`), bước 2 đều thực hiện xóa trắng hoặc xóa phân vùng của `FACT_CASHIER_SHIFT` (`ALTER TABLE gold.FACT_CASHIER_SHIFT DELETE WHERE date_key = ...`).
- Tuy nhiên, trong chuỗi task điều phối lại thiếu task gọi `BuildFactCashierShift.py` $\rightarrow$ Dữ liệu ca thu ngân sau khi bị xóa sẽ không bao giờ được nạp bù lại.

### 1.4.2. Yêu cầu nghiệp vụ
1. Mọi bảng Fact trong ClickHouse có lệnh xóa/truncate tại bước đầu của DAG đều bắt buộc phải có task tương ứng nạp bù lại ở bước cuối của DAG:
   - `load_fact_sales` nạp `FACT_SALES`.
   - `load_fact_cashier_shift` nạp `FACT_CASHIER_SHIFT`.
   - `load_fact_payment` nạp `FACT_PAYMENT` (khi phân hệ Fintech kích hoạt).
2. Tên file thực thi trong lệnh `BashOperator` phải là chữ hoa/thường chuẩn xác theo tên file trên ổ đĩa Linux (`BuildFactCashierShift.py`).

---

## 1.5. Nghiệp Vụ Kiểm Toán Kép Trong `AuditCashVariance.py`

### 1.5.1. Vấn đề
- File `AuditCashVariance.py` có docstring mô tả kiểm toán ca thu ngân lệch két > 50,000 VND trên ClickHouse, nhưng code bên trong lại thực hiện kiểm toán đối soát số lượng dòng giữa Bronze, Silver và Quarantine.

### 1.5.2. Yêu cầu nghiệp vụ (Kiểm toán kép - Two-tier Audit)
File `AuditCashVariance.py` phải thực hiện đầy đủ 2 tầng kiểm toán độc lập:
1. **Tầng 1 (Volume Reconciliation)**: Kiểm toán bảo toàn dữ liệu:
   $$\text{Count}(\text{Bronze}) = \text{Count}(\text{Silver}) + \text{Count}(\text{Quarantine})$$
   Đảm bảo không thất thoát bất kỳ bản ghi nào trong quá trình ETL.
2. **Tầng 2 (Financial Cash Variance Audit)**: Truy vấn trực tiếp vào ClickHouse `gold.FACT_CASHIER_SHIFT`:
   - Lọc các ca thu ngân có `abs(variance_amount) > 50,000 VND`.
   - In báo cáo danh sách thu ngân, cửa hàng và số tiền thất thoát để phục vụ thanh tra nội bộ.

---

## 1.6. Cơ Chế Thư Mục Log An Toàn Cho `callbacks.py`

- Đường dẫn log kiểm toán phải có cơ chế fallback linh hoạt:
  - Nếu tồn tại thư mục container `/opt/airflow/logs`: Ghi log tại `/opt/airflow/logs/tcmart_dag_audit.log`.
  - Nếu chạy trên host macOS hoặc môi trường kiểm thử: Tự động fallback ghi log tại `/tmp/tcmart_dag_audit.log` hoặc thư mục do biến môi trường `AIRFLOW_LOG_DIR` chỉ định, tuyệt đối không được làm crash việc import DAGs.

