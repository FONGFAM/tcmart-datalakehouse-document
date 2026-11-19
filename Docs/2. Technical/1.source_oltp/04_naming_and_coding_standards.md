# 1. Tiêu Chuẩn Đặt Tên & Viết Mã Nguồn (Naming & Coding Standards) — TC MART Lakehouse

> Status: PARTIAL
> Verified against: integration/lakehouse-baseline/6b14d52
> Last verified: 2026-11-03

> **Implementation status:** Quy tắc dưới đây phân biệt convention hiện trạng
> với quy tắc áp dụng cho file mới. Không đổi tên hàng loạt file legacy trong
> đợt đồng bộ tài liệu này.

Tài liệu này quy định các chuẩn mực bắt buộc về đặt tên file, cấu trúc thư mục, đối tượng cơ sở dữ liệu và chuẩn viết code (PySpark, SQL, Airflow DAGs) cho toàn bộ dự án.

---

## 1.1. Chuẩn Đặt Tên File & Thư Mục (Files & Folders Naming Standard)

Nhằm tối ưu hóa cho đồ án cá nhân, toàn bộ dự án thống nhất nguyên tắc: **Chữ thường, phân tách bằng dấu gạch dưới (`snake_case`), ngắn gọn, rõ nghĩa và có tiền tố thứ tự khi cần thực thi tuần tự**.

### 1.1.1. Thư Mục Tài Liệu (`Docs/`)
Hệ thống tài liệu gồm đúng 6 thư mục chức năng:
- `1. Diagram/`
- `2. Technical/`
- `3. Business/`
- `4. Plan/`
- `5. Done/`
- `6. Test/`

Bên trong mỗi thư mục trên, các file được phân bổ theo **Module nghiệp vụ / Pha triển khai**:
- `0.common/`: Kiến trúc, tiêu chuẩn, luật gốc dùng chung.
- `1.source_oltp/`: CSDL nguồn bán lẻ POS (SQL Server).
- `2.infra/`: Hạ tầng Docker (SQL Server, MinIO, Spark, ClickHouse, Airflow).
- `3.bronze_lake/`: Ingestion dữ liệu thô Bronze.
- `4.silver_lake/`: Làm sạch, SCD, mô hình hình sao Silver (Fact/Dim).
- `5.gold_lake/`: Tổng hợp Data Marts phân tích kinh doanh.
- `6.pipeline/`: Điều phối luồng xử lý Airflow DAGs.
- `7.bi_dashboard/`: Báo cáo trực quan Superset / PowerBI.

**Quy tắc đặt tên file tài liệu:** `<tiền_tố_loại>_<tên_ngắn_gọn>.<ext>`
- Sơ đồ: `02_lakehouse_architecture.mmd`, `01_erd_source_retail_pos.mmd`
- Kế hoạch: `2.3_plan_setup_lakehouse_docker.md`, `3.1_plan_bronze_ingestion_and_quarantine.md`
- Hoàn thành: `01_done_init_source_retail_pos.md`
- Kiểm thử: `01_test_data_integrity_retail_pos.md`

### 1.1.2. Mã Nguồn & Scripts (`infra/`, `src/`)
1. **Script SQL khởi tạo / Migration**: Đặt tên bằng Tiếng Việt rõ nghĩa, kèm tiền tố số thứ tự 2 chữ số:
   - `01_tao_bang_ban_le_pos.sql`: Khởi tạo CSDL và 16 bảng POS nguồn (chuẩn PascalCase: Store, Orders, OrderDetail...).
   - `02_nap_du_lieu_mau_pos.sql`: Nạp dữ liệu giả lập (>200,000 dòng).
   - `01_tao_bang_kho_du_lieu_gold.sql`: Khởi tạo bảng Star Schema trên ClickHouse.
   - `02_tao_bao_cao_kinh_doanh.sql`: Khởi tạo Views báo cáo Semantic.
2. **PySpark Extraction Jobs (Phase đầu)**: Sử dụng chuẩn **PascalCase**:
   - `ExtractPosToRaw.py`: Trích xuất toàn bộ dữ liệu lịch sử từ SQL Server sang Bronze MinIO.
   - `ExtractPosIncremental.py`: Trích xuất tăng dần theo ngày từ SQL Server sang Bronze MinIO.
3. **Airflow DAGs (`src/orchestration/dags/`)**:
   - `dag_pos_bronze_daily.py`: DAG chạy hàng ngày nạp Bronze.
   - `dag_lakehouse_etl_pipeline.py`: DAG chạy luồng ETL tổng hợp.

---

## 1.2. Tiêu Chuẩn Đặt Tên Bảng & Đối Tượng Dữ Liệu (Lakehouse Data Objects)

Mọi bảng trong hệ thống Lakehouse phải tuân thủ tiền tố theo tầng Medallion:

| Tầng Dữ Liệu | Tiền Tố Chuẩn | Ví Dụ | Định Dạng Lưu Trữ |
| :--- | :--- | :--- | :--- |
| **Bronze (Raw)** | `bronze_pos_<tên_nguồn>` | `bronze_pos_orders`, `bronze_pos_store` | Parquet / Iceberg Append-only |
| **Silver - Dimension** | `silver_dim_<tên_thực_thể>` | `silver_dim_store`, `silver_dim_product`, `silver_dim_customer` | Apache Iceberg |
| **Silver - Fact** | `silver_fact_<tên_sự_kiện>` | `silver_fact_pos_sales`, `silver_fact_inventory_snapshot` | Apache Iceberg |
| **Gold - Data Mart** | `gold_mart_<chủ_đề>` | `gold_mart_daily_store_sales`, `gold_mart_customer_rfm` | Apache Iceberg / ClickHouse MergeTree |

### 1.2.1. Quy Tắc Đặt Tên Cột (Column Naming)
1. Sử dụng chuẩn **`snake_case`**, toàn bộ chữ thường, không dấu tiếng Việt:
   - Khóa chính nguồn: `order_id`, `product_id`.
   - Khóa thay thế Data Warehouse: `store_key`, `product_key`, `customer_key` (`_key` suffix).
   - Khóa thời gian: `date_key` (số nguyên `YYYYMMDD`, ví dụ `20261013`).
   - Cột tài chính: `_amount_vnd`, `_price_vnd`, `_rate`.
   - Cột cờ logic: `is_active`, `is_current`, `has_discount`.
   - Cột Audit hệ thống: Bắt đầu bằng dấu gạch dưới `_ingested_at`, `_batch_id`.

---

## 1.3. Tiêu Chuẩn Đường Dẫn MinIO S3 (Storage Path Taxonomy)

```text
s3a://tcmart-lakehouse/
├── bronze/
│   ├── pos_orders/ingestion_date=YYYY-MM-DD/
│   ├── pos_order_detail/ingestion_date=YYYY-MM-DD/
│   └── ...
├── silver/
│   ├── dim_store/
│   ├── dim_product/
│   ├── fact_pos_sales/year=YYYY/month=MM/
│   └── ...
└── gold/
    ├── mart_daily_store_sales/year=YYYY/
    ├── mart_customer_rfm/year=YYYY/month=MM/
    └── ...
```

---

## 1.4. Tiêu Chuẩn Viết Code PySpark (PySpark Standards)

1. **Explicit Schema Definition**:
   - Khi đọc dữ liệu không tự động infer schema với file lớn; định nghĩa `StructType` rõ ràng.
2. **Tránh Dùng `.collect()` Trên Dữ Liệu Lớn**:
   - Chỉ dùng `.collect()` hoặc `.toPandas()` trên bảng đã tổng hợp nhỏ gọn (< 10,000 dòng).
3. **Chiến Lược Ghi Idempotent (Idempotency)**:
   - Mọi job ghi dữ liệu phải có tính bất biến (chạy lại nhiều lần vẫn cho ra cùng kết quả).
   - Sử dụng `mode("overwrite")` hoặc lệnh `MERGE INTO` của Apache Iceberg.
4. **Xử Lý Null & Khóa Ngoại Lạc**:
   - Khóa ngoại bị `NULL` hoặc không tìm thấy trong Dimension tương ứng được gán Surrogate Key `-1` (`Unknown/Not Applicable`).

---

## 1.5. Quy Chuẩn Đặt Tên Mã Nguồn: Convention hiện trạng PascalCase

Theo yêu cầu chuẩn hóa mã nguồn dự án, **toàn bộ file code Python (`src/`) đều thống nhất sử dụng chuẩn `PascalCase`** (thay thế cho snake_case cũ của các file script xử lý):

- **Jobs Trích Xuất (Extract)**: `ExtractPosToRaw.py`, `ExtractPosIncremental.py`, `ExtractFintechSettlement.py`, `ExtractProcurementFiles.py`, `ExtractEcommerceEvents.py`, `ExtractExternalRates.py`.
- **Jobs Làm Sạch & Biến Đổi (Transform)**: `CleanseAndValidateData.py`.
- **Jobs Tải Kho Phân Tích (Load Gold)**: `BuildDimensions.py`, `BuildDimDate.py`, `BuildFactSales.py`, `BuildFactCashierShift.py`, `BuildFactPayment.py`, `BuildFactInventory.py`, `BuildCustomer360.py`, `BuildMarketDim.py`.
- **Jobs Kiểm Toán & Đối Soát (Audit)**: `AuditCashVariance.py`.
- **Thư Viện Dùng Chung (Shared Utilities)**: `UtilsCleaning.py`, `UtilsSpark.py`.
- **Airflow DAGs (Orchestration)**: `DagInitHistorical.py`, `DagDailyIncremental.py`.
- **Generators Dữ Liệu Giả Lập (Generator)**: `GenFintechSettlement.py`, `GenProcurementFiles.py`, `GenEcommerceEvents.py`, `FetchExternalRates.py`.

> *Lưu ý*: Các pipeline đa nguồn có thể có job ngoài danh sách DAG POS ở trên,
> nhưng chỉ được xem là current runtime khi file, dependency và test tương ứng
> tồn tại trong baseline.

## 1.6. Quy tắc áp dụng cho baseline hiện tại

- Documentation và folder dùng `snake_case`; SQL tuần tự dùng tiền tố số.
- Python hiện trạng dùng PascalCase; file mới tiếp tục dùng PascalCase cho đến
  khi có migration plan riêng, tránh rename làm hỏng import và DAG.
- Runtime DAG nằm tại `src/orchestration/dags/`, không phải
  `infra/airflow/dags/`.
- Bucket runtime đã xác minh là `tcmart-bronze`, `tcmart-silver`,
  `tcmart-quarantine`; taxonomy `bronze/silver/gold` trong tài liệu là logical
  path nếu chưa được map trong code.
- Quy tắc `idempotent`, explicit schema và unknown key `-1` là yêu cầu kỹ
  thuật; từng job phải có test hoặc bằng chứng code trước khi đánh dấu
  `IMPLEMENTED`.
