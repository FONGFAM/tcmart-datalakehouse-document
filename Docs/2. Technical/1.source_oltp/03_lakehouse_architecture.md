# 1. Kiến Trúc Kỹ Thuật Data Lakehouse (Medallion Architecture) — TC MART

> Status: PARTIAL
> Verified against: integration/lakehouse-baseline/6b14d52
> Last verified: 2026-11-03

> **Implementation status (2026-11-03):** Phần dưới đây giữ lại kiến trúc mục tiêu
> ban đầu. Trạng thái triển khai thực tế được xác định trong mục 5 ở cuối file;
> khi có khác biệt, mục 5 là ranh giới hiện hành để đánh giá source.

Tài liệu này xác định kiến trúc kỹ thuật chuẩn của hệ thống **TC MART Data Lakehouse**, các công nghệ triển khai, thiết kế các tầng lưu trữ theo mô hình Medallion và luồng xử lý dữ liệu từ nguồn đến tầng phục vụ báo cáo kinh doanh (BI).

---

## 1.1. Tổng Quan Kiến Trúc Đề Xuất

Hệ thống kết hợp sức mạnh lưu trữ phân tán linh hoạt của **Data Lake** với khả năng quản trị giao dịch ACID, schema enforcement của **Data Warehouse**, triển khai trên nền tảng **Container hóa (Docker)**.

```mermaid
flowchart TD
    subgraph S["Nguồn Dữ Liệu (OLTP Source)"]
        SQL["Microsoft SQL Server 2022<br/>(retail_pos_db — 16 Tables)"]
    end

    subgraph B["Bronze Layer (Raw Ingestion)"]
        MinIO_Bronze["MinIO logical path: bronze-lake<br/>Runtime bucket: tcmart-bronze"]
    end

    subgraph S_Layer["Silver Layer (Cleansed & Conformed)"]
        Iceberg_Silver["MinIO logical path: silver-lake<br/>Runtime bucket: tcmart-silver<br/>Apache Iceberg where configured"]
    end

    subgraph G["Gold Layer (Aggregated Marts)"]
        Iceberg_Gold["Logical Gold target<br/>Current serving: ClickHouse Gold"]
    end

    subgraph Serving["OLAP Serving & BI Layer"]
        CH["ClickHouse OLAP Database<br/>(Real-time Aggregation & Columnar Engine)"]
        BI["Apache Superset / PowerBI<br/>(Executive Dashboards & Drill-down)"]
    end

    SQL -->|"PySpark Batch Ingestion / JDBC"| MinIO_Bronze
    MinIO_Bronze -->|"PySpark Data Cleaning & DQ Rules"| Iceberg_Silver
    Iceberg_Silver -->|"PySpark Feature Eng & Aggregations"| Iceberg_Gold
    Iceberg_Gold -->|"ClickHouse S3/Iceberg Engine Sync"| CH
    CH -->|"Direct SQL Query"| BI

    subgraph Orch["Điều Phối & Giám Sát"]
        Airflow["Apache Airflow 2.8+<br/>(DAGs Orchestration & SLA Alerting)"]
    end
    Airflow -.->|"Trigger & Monitor"| SQL
    Airflow -.->|"Trigger & Monitor"| MinIO_Bronze
    Airflow -.->|"Trigger & Monitor"| Iceberg_Silver
    Airflow -.->|"Trigger & Monitor"| Iceberg_Gold
    Airflow -.->|"Trigger & Monitor"| CH
```

---

## 1.2. Lựa Chọn Công Nghệ & Vai Trò

| Thành phần | Công nghệ | Phiên bản | Vai trò & Lý do lựa chọn |
| :--- | :--- | :--- | :--- |
| **Source DB** | Microsoft SQL Server | 2022 Developer | Hệ quản trị CSDL quan hệ lưu trữ dữ liệu giao dịch POS nguồn. |
| **Object Storage** | MinIO | Latest (RELEASE) | Tương thích chuẩn AWS S3 API, đóng vai trò hạ tầng lưu trữ vật lý cho Data Lakehouse. |
| **Table Format** | Apache Iceberg | 1.4+ | Quản lý bảng dữ liệu mở hỗ trợ giao dịch ACID, Schema Evolution, Partition Evolution, Time-travel. |
| **Compute Engine** | Apache Spark (PySpark) | 3.5.x | Xử lý dữ liệu phân tán quy mô lớn, chuyển đổi Bronze -> Silver -> Gold. |
| **OLAP Engine** | ClickHouse | 23.8+ LTS | Cơ sở dữ liệu cột phân tán (Columnar OLAP), cung cấp tốc độ truy vấn phân tích hàng tỷ bản ghi dưới 1 giây. |
| **Orchestrator** | Apache Airflow | 2.8+ | Lập lịch, điều phối các DAGs dữ liệu, quản lý dependency và cảnh báo lỗi. |
| **Catalog** | Nessie / REST Catalog | Latest | Quản lý Iceberg metadata catalog (hỗ trợ version control cho data). |
| **BI / Analytics** | Apache Superset / PowerBI | Latest | Trực quan hóa dữ liệu, thiết kế Dashboard phân tích bán lẻ. |

---

## 1.3. Thiết Kế Chi Tiết Các Tầng Medallion Architecture

### 1.3.1. Bronze Layer (Raw Layer)
- **Mục tiêu**: Lưu trữ toàn bộ dữ liệu thô từ SQL Server chuyển sang mà không thay đổi cấu trúc hoặc làm sạch.
- **Quy tắc**:
  - Không sửa đổi dữ liệu gốc (Immutable).
  - Bổ sung 3 trường metadata giám sát:
    - `_ingested_at` (TIMESTAMP): Thời điểm trích xuất dữ liệu.
    - `_source_system` (STRING): Tên hệ thống nguồn (`retail_pos_db`).
    - `_batch_id` (STRING): Mã định danh đợt chạy pipeline Airflow.
  - Định dạng: Apache Parquet (nén Snappy) hoặc Iceberg Append-only.
  - Phân vùng: Phân vùng theo `ingestion_date=YYYY-MM-DD`.

### 1.3.2. Silver Layer (Cleansed & Conformed Layer)
- **Mục tiêu**: Làm sạch, loại bỏ trùng lặp, chuẩn hóa kiểu dữ liệu, xác thực chất lượng dữ liệu và tổ chức lại theo mô hình chiều chuẩn (**Star Schema / Dimensional Model**).
- **Quy tắc**:
  - Kiểm tra các ràng buộc nghiệp vụ theo `02_business_rules_common.md` (toàn vẹn toán học).
  - Xử lý các giá trị rác, Nullable, định dạng chữ thường.
  - Áp dụng kỹ thuật SCD (Slowly Changing Dimensions):
    - **SCD Type 1**: Ghi đè thông tin danh mục, quy cách đóng gói.
    - **SCD Type 2**: Quản lý lịch sử thay đổi thông tin khách hàng, chính sách giá theo chi nhánh (`effective_from`, `effective_to`, `is_current`).
  - Cấu trúc bảng đề xuất:
    - **Fact Tables**: `fact_pos_sales`, `fact_pos_payment`, `fact_inventory_snapshot`, `fact_loyalty_point_transactions`.
    - **Dimension Tables**: `dim_store`, `dim_product`, `dim_customer`, `dim_employee`, `dim_date`, `dim_time`, `dim_voucher`, `dim_payment_method`.

### 1.3.3. Gold Layer (Curated & Aggregated Marts)
- **Mục tiêu**: Bảng dữ liệu đã được tính toán sẵn, tổng hợp theo các góc nhìn nghiệp vụ cụ thể để người dùng nghiệp vụ và hệ thống BI truy vấn trực tiếp với hiệu năng cao nhất.
- **Các Data Marts trọng tâm**:
  1. `mart_daily_store_sales`: Tổng hợp doanh số, số đơn hàng, chiết khấu, khách hàng mới theo ngày và theo từng cửa hàng.
  2. `mart_product_performance`: Hiệu suất bán lẻ từng sản phẩm, nhóm ngành hàng, biên lợi nhuận gộp, vòng quay mặt hàng.
  3. `mart_customer_rfm_segmentation`: Bảng chấm điểm RFM (Recency, Frequency, Monetary) định kỳ theo tháng để xếp hạng tệp khách hàng VIP, Thường xuyên, Nguy cơ rời bỏ.
  4. `mart_inventory_health`: Chỉ số tồn kho, ngày hàng tồn kho (Days of Inventory On Hand - DOH), cảnh báo chạm ngưỡng `reorder_level`.
  5. `mart_cashier_shift_variance`: Báo cáo đối soát doanh thu và chênh lệch tiền mặt theo từng thu ngân và ca trực.

---

## 1.4. Tầng Phục Vụ (Serving Layer) & ClickHouse Integration

- Bảng từ Gold Layer sẽ được đồng bộ sang **ClickHouse** thông qua:
  - ClickHouse S3 Table Engine hoặc Iceberg Table Engine tích hợp sẵn.
  - Hoặc PySpark Job đẩy trực tiếp vào bảng MergeTree / AggregatingMergeTree của ClickHouse.
- Ưu điểm: Tận dụng cơ chế nén cột và vector hóa của ClickHouse giúp các biểu đồ Superset load tức thì dưới 100ms.

---

## 1.5. Current State và Target State đã xác minh

### 1.5.1. Current State — IMPLEMENTED/PARTIAL

- Source POS là SQL Server với 16 bảng được khởi tạo trong
  `infra/sources/init-scripts/sqlserver/01_tao_bang_ban_le_pos.sql`.
- Object storage runtime dùng các bucket `tcmart-bronze`, `tcmart-silver` và
  `tcmart-quarantine` theo `infra/lakehouse/docker-compose.yml` và shared
  utilities. Các tên `bronze-lake`, `silver-lake`, `gold-lake` ở phần trên là
  tên logic của thiết kế cũ, không phải bucket runtime đã xác minh.
- Bronze ingestion, cleansing/quarantine và Gold publication có code Python.
  Silver/Gold không được tuyên bố là đã đồng bộ qua Iceberg nếu source job
  không thực hiện thao tác đó.
- ClickHouse schema hiện tại gồm 7 dimensions và 5 facts trong
  `infra/lakehouse/clickhouse/01_tao_bang_kho_du_lieu_gold.sql`.
- Airflow hiện có hai DAG POS:
  `src/orchestration/dags/DagInitHistorical.py` và
  `src/orchestration/dags/DagDailyIncremental.py`.
- Data Steward Java đã có trên baseline tích hợp; các claim về FastAPI chỉ áp
  dụng cho các nhánh/phiên bản cũ hơn và không được xem là runtime mặc định.
- Phiên bản/container phải lấy từ ba Docker Compose thực tế; các số `Latest`,
  `1.4+`, `3.5.x`, `23.8+`, `2.8+` ở bảng công nghệ là target hoặc giới hạn
  thiết kế, không phải bằng chứng version runtime.

### 1.5.2. Target/Future — PLANNED/FUTURE

Nessie/REST Catalog, CDC/Kafka, Oracle, PostgreSQL, MongoDB, Prophet, các Gold
mart mở rộng và cơ chế Iceberg Gold sync chỉ là mục tiêu cho đến khi có source,
container và test runtime tương ứng. Mục tiêu truy vấn dưới 100ms cũng phải
được chứng minh bằng benchmark; không phải cam kết hiện tại.
