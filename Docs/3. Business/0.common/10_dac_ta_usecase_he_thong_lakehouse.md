# Đặc Tả Use Case & Chức Năng Hệ Thống — TC MART Data Lakehouse

> **Mã tài liệu**: `DOC-UC-10`
> **Trạng thái**: VERIFIED BASELINE + TARGET UPGRADE SPEC
> **Đối chiếu mã nguồn**: `tcmart_datalakehouse` `main` (`ccd1dbe` — **178/178 tests PASS**)
> **Ngày cập nhật**: 2026-12-09
> **Tài liệu liên kết**: [`09_phan_tich_nghiep_vu_chi_tiet_ban_le_da_kenh.md`](./09_phan_tich_nghiep_vu_chi_tiet_ban_le_da_kenh.md) | [`02_business_rules_common.md`](./02_business_rules_common.md)

---

## 0. Quy Ước, Tổng Quan Nhóm Chức Năng & Ma Trận Truy Vết

### 0.1. Quy ước mã hóa
- **Nhóm chức năng**: `GRP-TCM-01` (Thu thập & Làm sạch Bronze/Silver), `GRP-TCM-02` (Đối soát, Gold DWH & Phân tích mở rộng), `GRP-TCM-03` (Cổng Giao diện Quản trị & BI).
- **Chức năng (`FUNC`)**: `FUNC-TCM-001` .. `FUNC-TCM-007`.
- **Use Case (`UC`)**: `UC-001` .. `UC-017`.
- **Tính năng (`FEAT`)**: `FEAT-TCM-<FUNC>-<STT>`.
- **Màn hình (`MH`)**: `MH-TCM-<FUNC>-<STT>` (chỉ áp dụng cho nhóm chức năng UI `FUNC-TCM-006` và `FUNC-TCM-007`).
- **Quy tắc nghiệp vụ (`BR`)**: Tham chiếu trực tiếp từ Mục 3 của `09_phan_tich_nghiep_vu_chi_tiet_ban_le_da_kenh.md`.

### 0.2. Sơ đồ tổng quan nhóm chức năng hệ thống
```mermaid
flowchart LR
    subgraph GRP1 ["GRP-TCM-01: Thu thập & Làm sạch"]
        F1["FUNC-TCM-001: Trích xuất & Đóng dấu lô POS vào Bronze"]
        F2["FUNC-TCM-002: DQ Gate, Làm sạch & Cách ly lên Silver Iceberg"]
    end

    subgraph GRP2 ["GRP-TCM-02: Đối soát & Kho Gold"]
        F3["FUNC-TCM-003: Đối soát chéo POS vs Sao kê Fintech"]
        F4["FUNC-TCM-004: Xây dựng Gold Galaxy Schema & Kiểm toán Ca"]
        F5["FUNC-TCM-005: Hợp nhất C360 & Observability (TARGET_UPGRADE)"]
    end

    subgraph GRP3 ["GRP-TCM-03: Giao diện Quản trị & BI"]
        F6["FUNC-TCM-006: Cổng Data Steward Portal (:8000)"]
        F7["FUNC-TCM-007: Báo cáo Superset (:8088) & Giám sát Airflow (:8080)"]
    end

    F1 --> F2 --> F3
    F2 --> F4 --> F7
    F2 --> F6
    F3 --> F6
    F6 -. "Quyết định edit tái kiểm định" .-> F2
    F4 -. "Mở rộng U6" .-> F5 -.-> F7
```

### 0.3. Ma trận Truy vết Toàn hệ thống (`UC` ↔ `FUNC` ↔ `FEAT` ↔ `BR` ↔ `Trạng thái`)

| Mã UC | Tên Use Case | Chức năng (`FUNC`) | Tính năng (`FEAT`) | Quy tắc (`BR`) | Trạng thái |
|---|---|---|---|---|---|
| `UC-001` | Trích xuất toàn phần lịch sử 16 bảng POS vào Bronze | `FUNC-TCM-001` | `FEAT-TCM-001-01` | `BR-DQ-001`, `BR-GOLD-003` | `IMPLEMENTED` |
| `UC-002` | Trích xuất tăng trưởng hàng ngày & ghi `_BATCH_COMMITTED` | `FUNC-TCM-001` | `FEAT-TCM-001-02` | `BR-DQ-001`, `BR-POS-005`, `BR-GOLD-003` | `IMPLEMENTED` |
| `UC-003` | Làm sạch, kiểm định DQ Gate & hợp nhất Silver Iceberg | `FUNC-TCM-002` | `FEAT-TCM-002-01` | `BR-DQ-001..002`, `BR-POS-002..003`, `BR-INV-001`, `BR-LOY-002`, `BR-C360-001` | `IMPLEMENTED` |
| `UC-004` | Bảo trì vòng đời Quarantine (`EXPIRED` 30d / `OUTDATED`) | `FUNC-TCM-002` | `FEAT-TCM-002-02` | `BR-DQ-004` | `IMPLEMENTED` |
| `UC-005` | Nạp sao kê Fintech CSV & Đối soát chéo điện tử (loại `CASH`) | `FUNC-TCM-003` | `FEAT-TCM-003-01..02` | `BR-FIN-001..002`, `BR-FIN-004` | `IMPLEMENTED` (`U5`: MDR/T+1) |
| `UC-006` | Xây dựng 7 DIM SCD2 & 4 Fact (`SALES`, `PAYMENT`, `LOYALTY`, `INVENTORY`) | `FUNC-TCM-004` | `FEAT-TCM-004-01` | `BR-POS-001`, `BR-FIN-003`, `BR-LOY-001`, `BR-GOLD-002` | `IMPLEMENTED` |
| `UC-007` | Kiểm toán chênh lệch tiền mặt ca thu ngân (`FACT_CASHIER_SHIFT`) | `FUNC-TCM-004` | `FEAT-TCM-004-02` | `BR-SHIFT-001..004` | `IMPLEMENTED` |
| `UC-008` | Xuất bản nguyên tử Gold (Staging Table + `EXCHANGE TABLES`) | `FUNC-TCM-004` | `FEAT-TCM-004-03` | `BR-GOLD-001..003` | `IMPLEMENTED` |
| `UC-009` | Hợp nhất chân dung khách hàng đa kênh (`Customer 360`) | `FUNC-TCM-005` | `FEAT-TCM-005-01` | `BR-C360-001..002` | `TARGET_UPGRADE (U6)` |
| `UC-010` | Tổng hợp chỉ số Data Observability (5 trụ cột) | `FUNC-TCM-005` | `FEAT-TCM-005-02` | `BR-DQ-001..004` | `TARGET_UPGRADE (U6)` |
| `UC-011` | Truy cập Cổng Data Steward & Xem danh sách/KPI Quarantine phân trang | `FUNC-TCM-006` | `FEAT-TCM-006-01` | `BR-DQ-005` | `IMPLEMENTED` |
| `UC-012` | Sửa payload JSON bản ghi lỗi (`edit`) kèm lý do bắt buộc | `FUNC-TCM-006` | `FEAT-TCM-006-02` | `BR-DQ-003` | `IMPLEMENTED` |
| `UC-013` | Phê duyệt ngoại lệ kiểm toán (`ignore`) kèm lý do bắt buộc | `FUNC-TCM-006` | `FEAT-TCM-006-03` | `BR-DQ-003` | `IMPLEMENTED` |
| `UC-014` | Từ chối bản ghi rác (`reject`) & lưu nhật ký bất biến | `FUNC-TCM-006` | `FEAT-TCM-006-04` | `BR-DQ-003` | `IMPLEMENTED` |
| `UC-015` | Khai thác 4 Dashboard BI trên Apache Superset (21 Charts) | `FUNC-TCM-007` | `FEAT-TCM-007-01` | `BR-POS-004`, `BR-INV-002` | `IMPLEMENTED` |
| `UC-016` | Export & Auto-import Dashboard Superset khi dựng lại hạ tầng | `FUNC-TCM-007` | `FEAT-TCM-007-02` | `BR-GOLD-003` | `IMPLEMENTED` |
| `UC-017` | Giám sát, kích hoạt & theo dõi trạng thái DAG trên Airflow | `FUNC-TCM-007` | `FEAT-TCM-007-03` | `BR-GOLD-003` | `IMPLEMENTED` |

### 0.4. Ma trận Phân quyền Tổng thể theo Chức năng

| Chức năng | `ROLE-SYS` | `ROLE-DE` | `ROLE-DS` | `ROLE-DA` | `ROLE-MGR` |
|---|---|---|---|---|---|
| `FUNC-TCM-001` (Trích xuất Bronze) | Thực thi | Trigger / Cấu hình | Không | Không | Không |
| `FUNC-TCM-002` (DQ Gate & Silver) | Thực thi | Cấu hình YAML / Debug | Xem kết quả Quarantine | Không | Không |
| `FUNC-TCM-003` (Đối soát Fintech) | Thực thi | Cấu hình / Debug | Xử lý sai lệch | Xem báo cáo | Xem báo cáo |
| `FUNC-TCM-004` (Gold Galaxy & Ca thu ngân) | Thực thi | Quản trị DDL / Swap | Không | Chỉ đọc (`SELECT`) | Xem qua BI |
| `FUNC-TCM-005` (C360 & Observability — `U6`) | Thực thi | Quản trị | Xem Observability | Chỉ đọc | Xem Dashboard |
| `FUNC-TCM-006` (Data Steward Portal `:8000`) | Healthcheck `/health` | Quản trị cấu hình | **Toàn quyền thao tác** | Chỉ xem | Chỉ xem |
| `FUNC-TCM-007` (Superset `:8088` & Airflow `:8080`) | Auto-import BI | Toàn quyền Airflow + BI | Xem BI & trạng thái DAG | Tạo/Xem Chart BI | Xem 4 Dashboard BI |

---

## 1. `[FUNC-TCM-001]` Trích Xuất & Đóng Dấu Lô POS vào Bronze (`GRP-TCM-01`)

- **Loại**: Pipeline / Batch (`IMPLEMENTED`)
- **Use Case liên kết**: `UC-001` (Full Load), `UC-002` (Incremental Load)
- **Tính năng**: `FEAT-TCM-001-01` (`ExtractPosToRaw.py`), `FEAT-TCM-001-02` (`ExtractPosIncremental.py`)
- **Tác nhân**: `ROLE-SYS` (Airflow), `ROLE-DE`
- **Tiền điều kiện**: `tcmart-mssql` và `tcmart-minio` đạt `healthy`; `01_init_sources.py` xác nhận đủ 16 bảng CamelCase (gồm `dbo.ProductBarcode`); khóa `/tmp/tcmart_pos_pipeline.lock` đang rảnh.

### 1.1. Luồng xử lý (Main / ALT / EXC)
- **Luồng chính**:
  1. `RunPosPipeline.py` chiếm khóa tệp độc quyền `/tmp/tcmart_pos_pipeline.lock`.
  2. Khởi tạo PySpark `local[2]` (`driver/executor = 512m`, `shuffle.partitions = 4`, nạp 6 JAR offline từ `/opt/spark-jars`).
  3. Đọc tuần tự 16 bảng từ `retail_pos_db` qua JDBC (chế độ `full` đọc toàn bộ; chế độ `incremental` lọc theo `--run-date`).
  4. Ghi tệp Parquet bất biến vào `s3a://tcmart-bronze/<TableName>/ingest_date=<YYYY-MM-DD>/batch_id=<uuid>/`.
  5. Khi và chỉ khi cả 16/16 bảng ghi thành công, ghi tệp đánh dấu commit `s3a://tcmart-bronze/_commits/ingest_date=<YYYY-MM-DD>/batch_id=<uuid>/_BATCH_COMMITTED`.
- **Luồng thay thế (`ALT-01`)**: Bảng giao dịch không có bản ghi mới trong ngày `run_date` vẫn ghi phân vùng rỗng hợp lệ và tiếp tục đóng dấu `_BATCH_COMMITTED`.
- **Luồng ngoại lệ (`EXC-01`)**: Nếu bất kỳ bảng nào lỗi đọc JDBC hoặc lỗi ghi S3, tiến trình tổng hợp lỗi, **KHÔNG ghi `_BATCH_COMMITTED`**, ném ngoại lệ dừng pipeline (`exit code != 0`) để tầng Silver không đọc lô dở dang.

### 1.2. Hợp đồng Dữ liệu (Input / Output Contract)
- **Tham số CLI**: `python src/orchestration/RunPosPipeline.py --mode {full|incremental} [--run-date YYYY-MM-DD]`
- **Input**: 16 bảng SQL Server (`Store`, `Employees`, `CashierShift`, `Category`, `Supplier`, `Product`, `ProductBarcode`, `PriceBook`, `Inventory`, `Customers`, `LoyaltyPointHistory`, `Voucher`, `Orders`, `OrderDetail`, `PaymentMethod`, `OrderPayment`).
- **Output**: 16 thư mục Parquet + 1 tệp `_BATCH_COMMITTED` trong `tcmart-bronze`.
- **Lũy đẳng & Checkpoint**: Mỗi lần chạy tạo `batch_id` duy nhất (append-only, không ghi đè dữ liệu thô cũ); Silver chọn bản ghi mới nhất theo khóa nghiệp vụ.
- **Tiêu chí chấp nhận**:
  - *Khi* chạy đủ 16 bảng thành công *thì* hệ thống phải ghi tệp `_BATCH_COMMITTED` và thoát mã `0`.
  - *Khi* một bảng nguồn lỗi JDBC *thì* hệ thống phải dừng ngay và không tạo `_BATCH_COMMITTED`.

---

## 2. `[FUNC-TCM-002]` Kiểm Định DQ Gate, Làm Sạch & Cách Ly Lên Silver Iceberg (`GRP-TCM-01`)

- **Loại**: Pipeline / Batch (`IMPLEMENTED`)
- **Use Case liên kết**: `UC-003` (Cleanse & Validate), `UC-004` (Quarantine Lifecycle)
- **Tính năng**: `FEAT-TCM-002-01` (`CleanseAndValidateData.py`), `FEAT-TCM-002-02` (`MaintainQuarantineLifecycle.py`)

### 2.1. Luồng xử lý (Main / ALT / EXC)
- **Luồng chính**:
  1. Chỉ quét các lô Bronze đã có `_BATCH_COMMITTED` (`BR-DQ-001`).
  2. Áp dụng hàm làm sạch chuẩn (`clean_entity_name` giữ nguyên số quận như `TC Mart Quận 1`; chuẩn hóa SĐT VN 10 số; khử trùng lặp theo khóa chính).
  3. Đọc quyết định `edit` mới nhất từ `tcmart-quarantine/steward_decisions/<sha256>/` để tái kiểm định cùng dữ liệu đầu vào.
  4. Chạy bộ quy tắc DQ (`config_data_quality.yml`, gồm `DQ_CUST_02`, `DQ_OD_06`, `DQ_SHIFT_01/02`, `DQ_LPH_01/02`, `DQ_INV_01/02`) và đối soát liên bảng `ORDERS_RECONCILIATION`.
  5. Bản ghi đạt chuẩn → `MERGE INTO` bảng Apache Iceberg tại `tcmart_catalog.default.<TABLE>` (`tcmart-silver`); bản ghi vi phạm → `QuarantineStore.upsert_quarantine` (`OPEN`) + xuất tệp `quarantine_records/<TABLE>.jsonl` nguyên tử.
  6. Cuối DAG `tcmart_daily_incremental`, `MaintainQuarantineLifecycle.py` quét `quarantine_records`: chuyển `OPEN` > 30 ngày → `EXPIRED`, bản có phiên bản hợp lệ mới trong Silver → `OUTDATED`, rồi xuất lại JSONL chỉ gồm bản ghi `OPEN`.
- **Luồng ngoại lệ (`EXC-01`)**: Lỗi ghi Iceberg hoặc MinIO không bị nuốt mà ném ngoại lệ dừng DAG, bảo toàn snapshot Iceberg trước đó.

### 2.2. Hợp đồng Dữ liệu & Tiêu chí chấp nhận
- **Tham số CLI**: `CleanseAndValidateData.py` (gọi qua `RunPosPipeline.py`), `MaintainQuarantineLifecycle.py --max-expiry-days 30`.
- **Output**: 16 bảng Apache Iceberg tại `tcmart-silver` + bảng `quarantine_records` + tệp `quarantine_records/<TABLE>.jsonl`.
- **Tiêu chí chấp nhận**:
  - *Khi* tên cửa hàng là `"TC Mart Quận 1"` *thì* sau làm sạch phải giữ nguyên `"TC Mart Quận 1"` (không bị xóa chữ số `1`).
  - *Khi* khách hàng có `loyalty_point_balance > 100.000` *thì* phải bị cách ly `DQ_CUST_02` với `status = 'OPEN'` (không tự cắt ngầm về `100.000`).
  - *Khi* bản ghi `OPEN` tồn tại ≥ 30 ngày hoặc đã có bản hợp lệ mới trong Silver *thì* `MaintainQuarantineLifecycle` phải chuyển sang `EXPIRED`/`OUTDATED` và loại khỏi JSONL `OPEN`.

---

## 3. `[FUNC-TCM-003]` Đối Soát Chéo Thanh Toán Điện Tử POS vs Sao Kê Fintech (`GRP-TCM-02`)

- **Loại**: Pipeline / Batch (`IMPLEMENTED`; nâng cấp MDR & `TIMING_CUTOFF_LAG` thuộc `TARGET_UPGRADE U1.3, U5`)
- **Use Case liên kết**: `UC-005`
- **Tính năng**: `FEAT-TCM-003-01` (`ExtractFintechSettlement.py`), `FEAT-TCM-003-02` (`ReconcileFintechPayments.py`)

### 3.1. Luồng xử lý (Main / ALT / EXC)
- **Luồng chính**:
  1. `ExtractFintechSettlement.py` quét `data/fintech_settlement/drop/settlement_YYYYMMDD_*.csv`, kiểm tra đủ 11 cột header và MD5 checksum từng dòng (`BR-FIN-002`).
  2. Upload file hợp lệ lên `s3a://tcmart-bronze/fintech_settlement/year=YYYY/month=MM/day=DD/` và chuyển file sang thư mục `archive/` để đảm bảo lũy đẳng.
  3. `ReconcileFintechPayments.py --date <RUN_DATE>` đọc `ORDER_PAYMENT` JOIN `PAYMENT_METHOD` từ Silver, **lọc bỏ 100% giao dịch `CASH`** (`BR-FIN-001`), rồi Full Outer Join với file sao kê CSV trong Bronze.
  4. Giao dịch khớp (`MATCHED_CLEAN`) → `MERGE INTO tcmart_catalog.default.payment_reconciliation`; giao dịch sai lệch (`AMOUNT_MISMATCH`, `MISSING_IN_GATEWAY`, `MISSING_IN_POS`, `STATUS_CONFLICT`) → `QuarantineStore.upsert_quarantine` (`FINTECH_RECONCILIATION.jsonl`).
- **Luồng thay thế (`ALT-01`)**: Khi chạy lại lần 2 cùng ngày, thư mục `drop/` trống (file đã ở `archive/`), `ExtractFintechSettlement` ghi log info và thoát `0`; `ReconcileFintechPayments` đọc lại file đã có trên Bronze và ghi đè lũy đẳng.
- **Luồng ngoại lệ (`EXC-01`)**: Nếu thiếu cột `method_code` (không thể lọc `CASH`), `filter_electronic_pos_payments` ném `ValueError` dừng ngay.

### 3.2. Tiêu chí chấp nhận
- *Khi* chạy `ReconcileFintechPayments` trên tập dữ liệu có giao dịch tiền mặt *thì* số dòng `CASH` trong `FINTECH_RECONCILIATION.jsonl` phải bằng **`0`**.
- *Khi* file CSV bị sửa làm sai MD5 checksum *thì* `ExtractFintechSettlement` phải từ chối nạp file đó.

---

## 4. `[FUNC-TCM-004]` Xây Dựng Kho Dữ Liệu Gold Galaxy Schema & Kiểm Toán Ca Thu Ngân (`GRP-TCM-02`)

- **Loại**: Pipeline / Batch (`IMPLEMENTED`)
- **Use Case liên kết**: `UC-006` (7 DIM + 4 Fact), `UC-007` (Cashier Shift Audit), `UC-008` (Atomic Staging Swap)
- **Tính năng**: `FEAT-TCM-004-01` (`BuildDimensions.py`, `BuildDimDate.py`, `BuildFactSales/Payment/Loyalty/Inventory.py`), `FEAT-TCM-004-02` (`BuildFactCashierShift.py`), `FEAT-TCM-004-03` (`GoldPublish.py`)

### 4.1. Luồng xử lý (Main / ALT / EXC)
- **Luồng chính**:
  1. `BuildDimensions.py` cập nhật 6 bảng DIM SCD Type 2 (khởi tạo sẵn `Unknown Member = 0`, đóng phiên bản cũ khi `row_hash` đổi); `BuildDimDate.py` sinh 4.018 ngày (2020–2030, gồm 60 ngày lễ dương lịch & âm lịch VN).
  2. Các job Fact đọc Silver Iceberg và tra cứu khóa thay thế bằng `UtilsSpark.lookup_dim_key` theo khoảng `[effective_from, effective_to)` (`BR-GOLD-002`):
     - `BuildFactSales`: lọc đơn `COMPLETED` + thanh toán `SUCCESS`, kiểm tra toán học dòng hàng.
     - `BuildFactPayment`: luôn đọc từ `tcmart_catalog.default.ORDER_PAYMENT` (`BR-FIN-003`).
     - `BuildFactLoyalty`: tính `points_balance` lũy kế theo `(customer_id, created_at, loyalty_history_id)`.
     - `BuildFactCashierShift`: tính `cash_sales_gross`, `expected_cash`, `variance_amount`, phân loại `audit_status` (`RISK_HIGH_SHORTAGE`, `SHORTAGE`, `BALANCED`, `SURPLUS`) đủ 13 cột.
     - `BuildFactInventory`: nạp snapshot tồn kho theo `(date_key, store_key, product_key)`.
  3. `GoldPublish.publish_dataframe` tạo bảng tạm `gold.<table>__stage_<uuid>`, nạp dữ liệu qua ClickHouse JDBC, kiểm tra tính duy nhất khóa chính (`uniqExact == count`) và không NULL, sau đó thực thi `EXCHANGE TABLES gold.<table> AND gold.<table>__stage_<uuid>` rồi xóa bảng tạm (`BR-GOLD-001`).
- **Luồng thay thế (`ALT-01`)**: Nếu `customer_id` đang ở trạng thái `OPEN` trong Quarantine `CUSTOMERS`, `lookup_dim_key` ánh xạ có kiểm soát sang `customer_key = 0` kèm log cảnh báo.
- **Luồng ngoại lệ (`EXC-01`)**: Nếu bảng Staging lỗi ràng buộc / trùng khóa / mất kết nối, `GoldPublish` hủy swap và xóa bảng tạm, **bảng Gold live giữ nguyên 100%** (đã kiểm chứng bởi `TestGoldLive.py` 5/5 PASS).

### 4.2. Tiêu chí chấp nhận
- *Khi* chạy 2 lần liên tiếp `tcmart_daily_incremental` cùng `run_date` *thì* toàn bộ 12/12 bảng `gold.*` phải có `total_rows == unique_keys` và sai lệch số dòng & tổng tiền bằng **`0`**.
- *Khi* `payment_reconciliation` tồn tại và rỗng *thì* `BuildFactPayment` vẫn phải đọc `ORDER_PAYMENT` và nạp đủ `42,290` dòng.

---

## 5. `[FUNC-TCM-005]` Hợp Nhất Customer 360 & Data Observability (`GRP-TCM-02`) — `TARGET_UPGRADE (U6)`

> **Trạng thái hiện tại**: **`TARGET_UPGRADE (U6)`** — `BuildCustomer360.py` đã có mã nguồn và unit test nền tảng (trỏ về `FACT_SALES_ONLINE`), **chưa nối vào DAG Airflow định kỳ**; bảng tổng hợp `Data Observability Mart` là mục tiêu nâng cấp `U6`.

- **Use Case liên kết**: `UC-009` (Omnichannel Customer 360), `UC-010` (Data Observability 5 trụ cột)
- **Tính năng**: `FEAT-TCM-005-01` (`BuildCustomer360.py`), `FEAT-TCM-005-02` (Observability Mart — `U6`)
- **Hợp đồng mục tiêu**:
  - **Input**: `gold.DIM_CUSTOMER`, `gold.FACT_SALES`, `gold.FACT_SALES_ONLINE`, log chạy Airflow & Iceberg snapshots/quarantine.
  - **Output**: Bảng `Customer 360` (`is_omnichannel_customer`, `total_offline_spend`, `total_online_spend`, `total_clv` hồi cứu) và `Observability Mart` (Freshness, Volume, Schema, Distribution, Lineage — mục tiêu DQ Pass Rate > 98%, SLA > 95%).
- **Tiêu chí chấp nhận mục tiêu (`U6`)**:
  - *Khi* khách hàng có giao dịch cả POS và Online cùng SĐT chuẩn hóa `0xxxxxxxxx` *thì* phải hợp nhất thành 1 hồ sơ với `is_omnichannel_customer = 1` và `0%` dương tính giả.

---

## 6. `[FUNC-TCM-006]` Cổng Quản Trị & Xử Lý Dữ Liệu Cách Ly — Data Steward Portal (`GRP-TCM-03`)

- **Loại**: Giao diện Web UI — **Java 17 Spring Boot (`http://localhost:8000`)** (`IMPLEMENTED`)
- **Use Case liên kết**: `UC-011`, `UC-012`, `UC-013`, `UC-014`
- **Tính năng**: `FEAT-TCM-006-01` (Xem KPI & Danh sách phân trang server-side), `FEAT-TCM-006-02` (Sửa JSON), `FEAT-TCM-006-03` (Phê duyệt ngoại lệ), `FEAT-TCM-006-04` (Từ chối)
- **Tác nhân**: `ROLE-DS` (chính), `ROLE-DE`

### 6.1. Danh sách màn hình & Luồng màn hình
| Mã màn hình | Tên màn hình / Hộp thoại | Đường dẫn / Thành phần |
|---|---|---|
| `MH-TCM-006-01` | Màn hình chính Danh sách & KPI Quarantine (phân trang server-side) | `GET /?page=1&size=20&table=...&status=...&q=...` (`index.html`) |
| `MH-TCM-006-02` | Hộp thoại Sửa dữ liệu bản ghi lỗi | Modal `#editModal` trên `index.html` → `POST /api/edit` |
| `MH-TCM-006-03` | Hộp thoại Xác nhận Phê duyệt ngoại lệ / Từ chối | Modal `#decisionModal` trên `index.html` → `POST /api/approve` hoặc `POST /api/reject` |

```mermaid
flowchart LR
    A["Trình duyệt truy cập http://localhost:8000/"] --> B["Định danh X-Steward-User & Tải Snapshot Cache 30s"]
    B -- "Chưa xác thực" --> C["HTTP 401 Unauthorized"]
    B -- "Hợp lệ" --> D["MH-TCM-006-01: 4 KPI + Chip bảng + 20 dòng/trang"]
    D -- "Bấm Sửa dữ liệu" --> E["MH-TCM-006-02 (#editModal) → POST /api/edit"]
    D -- "Bấm Phê duyệt ngoại lệ / Từ chối" --> F["MH-TCM-006-03 (#decisionModal) → POST /api/approve | /api/reject"]
    E & F -- "Lưu thành công + invalidateCache" --> D
```

### 6.2. Ảnh giao diện thực tế đã nghiệm thu
![MH-TCM-006-01 — Màn hình chính 4 KPI & danh sách phân trang server-side](../../6.%20Test/0.common/audit_20261209_images/steward_main_kpi_clean.png)
![MH-TCM-006-01 — Chân bảng phân trang Trang 1 / 2,545](../../6.%20Test/0.common/audit_20261209_images/steward_pagination_clean.png)
![MH-TCM-006-03 — Modal Phê duyệt ngoại lệ bắt buộc lý do](../../6.%20Test/0.common/audit_20261209_images/steward_modal_reason.png)

### 6.3. Bảng mô tả thành phần giao diện (khớp 100% `index.html` & `QuarantineController.java`)

| Màn hình | Thành phần (`ID / Control`) | Kiểu | Bắt buộc | Nguồn dữ liệu / Ràng buộc |
|---|---|---|---|---|
| `MH-TCM-006-01` | `#statTotal`, `#statRecon`, `#statPending`, `#statTables` | 4 Thẻ KPI | — | Tính server-side trên toàn tập (VD: `50,896`, `40,174`, `0`, `7`), định dạng dấu phẩy |
| `MH-TCM-006-01` | `#actorInput` | Text Input | Có (mặc định `data-steward`) | Tối đa 60 ký tự, lưu `localStorage`, gửi kèm header `X-Steward-User` |
| `MH-TCM-006-01` | `#searchInput`, `#clearSearchBtn` | Search Input | Không | Nhấn `Enter` để lọc server-side theo `q` (bảng, ID, mã quy tắc, mô tả, JSON) |
| `MH-TCM-006-01` | `#statusFilter` | Select (`all`/`open`/`pending`) | Không | Thay đổi giá trị → điều hướng `/?status=...&page=1` |
| `MH-TCM-006-01` | `#tableFilterBar` (`.filter-chip`) | Nhóm nút lọc bảng | — | Render từ `tableCounts` server-side (`Tất cả bảng`, `CUSTOMERS`, `FINTECH_RECONCILIATION`, ...) |
| `MH-TCM-006-01` | `#recordsTbody` (`tr.data-row`) | Bảng dữ liệu | — | Tối đa `size` dòng/trang (mặc định 20, kẹp `[1, 100]`); mỗi dòng có 3 nút `Sửa dữ liệu`, `Phê duyệt ngoại lệ`, `Từ chối` |
| `MH-TCM-006-01` | `#paginationBar`, `#prevPageBtn`, `#pageInfo`, `#nextPageBtn` | Thanh phân trang | — | Hiển thị khi `totalPages > 1`; chuyển trang qua `/?page=N` |
| `MH-TCM-006-02` | `#editJsonData`, `#jsonStatusBadge` | Textarea JSON | **Bắt buộc** | Phải là JSON Object hợp lệ (kiểm tra live trên UI & server `parseObject`) |
| `MH-TCM-006-02` | `#editReason`, `#btnSubmitEdit` | Text Input + Button | **Bắt buộc** | Tối đa 300 ký tự, không được rỗng/toàn khoảng trắng |
| `MH-TCM-006-03` | `#decisionReason`, `#decisionQuickReasons`, `#btnSubmitDecision` | Text Input + Quick Chips + Button | **Bắt buộc** | Tối đa 300 ký tự; cung cấp 3 chip lý do mẫu theo loại `approve`/`reject` |

### 6.4. Bảng xử lý sự kiện & Thông báo (`SUC` / `ERR` / `HTTP`)

| Sự kiện / Endpoint | Xử lý phía Client (`main.js`) & Server (`QuarantineController.java`) | Mã phản hồi / Thông báo |
|---|---|---|
| `GET /health` | Endpoint công khai phục vụ Docker healthcheck | `HTTP 200` `{"status":"UP"}` |
| `GET /` (chưa xác thực) | Spring Security chặn truy cập ẩn danh | `HTTP 401 Unauthorized` |
| `GET /?page=N&table=T&q=Q&refresh=B` | Đọc `MinioService.getQuarantineData(refresh)` (cache 30s cho tập ≥ 100 dòng), tính 4 KPI & cắt 1 trang | `HTTP 200` HTML (~110 KB, `< 0,9s` khi hit cache) |
| `POST /api/edit` | Validate `reason` không rỗng + `newRawValue` là JSON Object; ghi `steward_decisions/<sha256>/<epoch_ms>.json`; `invalidateCache()` | `SUC-01` (`200`): *"Đã lưu bản sửa, chờ pipeline kiểm tra lại trước khi vào Silver."* |
| `POST /api/approve` | Validate `reason` không rỗng; ghi `action="ignore"`; `invalidateCache()` | `SUC-02` (`200`): *"Đã lưu quyết định phê duyệt ngoại lệ. Bản ghi không tự động nạp vào Silver."* |
| `POST /api/reject` | Validate `reason` không rỗng; ghi `action="reject"`; `invalidateCache()` | `SUC-03` (`200`): *"Đã lưu quyết định từ chối bản ghi."* |
| Thiếu `reason` hoặc JSON sai | Server từ chối lưu | `ERR-01` (`400`): *"Lý do quyết định (reason) là bắt buộc và không được để trống."* / *"Dữ liệu sửa phải là một JSON object hợp lệ."* |
| MinIO không sẵn sàng | Server bắt `IllegalStateException`, không tạo dữ liệu giả | `ERR-02` (`503`): *"MinIO chưa sẵn sàng. Quyết định chưa được lưu; hãy thử lại."* |

### 6.5. Tiêu chí chấp nhận (`FUNC-TCM-006`)
- *Khi* truy cập `GET /` không có thông tin đăng nhập *thì* hệ thống phải trả mã **`401 Unauthorized`**.
- *Khi* có 50.000+ bản ghi trong MinIO và người dùng mở `GET /` *thì* hệ thống phải hiển thị đúng 4 KPI tổng trên toàn tập, chỉ render 20 dòng/trang (`size < 150 KB`) và chuyển trang trong `< 1s` khi hit cache.
- *Khi* bấm xác nhận `Phê duyệt ngoại lệ` / `Từ chối` / `Lưu bản sửa` với `reason` trống *thì* hệ thống phải từ chối lưu (`HTTP 400`) và không ghi tệp quyết định lên MinIO.

---

## 7. `[FUNC-TCM-007]` Khai Thác Báo Cáo BI & Giám Sát Vận Hành Pipeline (`GRP-TCM-03`)

- **Loại**: Giao diện Web UI — **Apache Superset 3.1.0 (`:8088`)** & **Apache Airflow 2.9.3 (`:8080`)** (`IMPLEMENTED`)
- **Use Case liên kết**: `UC-015`, `UC-016`, `UC-017`
- **Tính năng**: `FEAT-TCM-007-01` (4 Dashboard, 21 Charts Superset), `FEAT-TCM-007-02` (Export & Auto-import `tcmart_dashboards.zip`), `FEAT-TCM-007-03` (Giám sát & Trigger DAG Airflow)

### 7.1. Danh sách màn hình & Luồng sử dụng
| Mã màn hình | Tên màn hình | URL thực tế | Đối tượng chính |
|---|---|---|---|
| `MH-TCM-007-01` | Dashboard 1 — `TC-MART-DASHBOARD` (4 charts) | `http://localhost:8088/superset/dashboard/1/` | `ROLE-MGR`, `ROLE-DA` |
| `MH-TCM-007-02` | Dashboard 2 — `Báo cáo doanh thu` (6 charts) | `http://localhost:8088/superset/dashboard/2/` | `ROLE-MGR`, `ROLE-DA` |
| `MH-TCM-007-03` | Dashboard 3 — `Phân Tích Sản Phẩm` (4 charts) | `http://localhost:8088/superset/dashboard/3/` | `ROLE-MGR`, `ROLE-DA` |
| `MH-TCM-007-04` | Dashboard 4 — `Đối Soát & Kiểm Toán Nghiệp Vụ` (6 charts) | `http://localhost:8088/superset/dashboard/4/` | `ROLE-MGR`, `ROLE-DS` |
| `MH-TCM-007-05` | Airflow Web UI — Home / Grid / Graph (`tcmart_daily_incremental`, `tcmart_init_historical_load`) | `http://localhost:8080/home` | `ROLE-DE` |

```mermaid
flowchart LR
    A["ROLE-DE khởi động Pha 3: make up-bi"] --> B["superset-init.sh tự import tcmart_dashboards.zip & áp CLICKHOUSE_URI"]
    B --> C["Người dùng đăng nhập Superset (:8088)"]
    C --> D["MH-TCM-007-01..04: Xem 4 Dashboard / 21 Charts truy vấn trực tiếp ClickHouse gold.*"]
    E["ROLE-DE mở Airflow (:8080)"] --> F["MH-TCM-007-05: Theo dõi Grid/Graph 4 task, Pause/Unpause/Trigger DAG"]
```

### 7.2. Ảnh giao diện thực tế đã nghiệm thu
![MH-TCM-007-01 — Superset TC-MART-DASHBOARD](../../6.%20Test/0.common/audit_20261209_images/superset_dash1_tcmart.png)
![MH-TCM-007-02 — Superset Báo cáo doanh thu](../../6.%20Test/0.common/audit_20261209_images/superset_dash2_doanhthu.png)
![MH-TCM-007-03 — Superset Phân Tích Sản Phẩm](../../6.%20Test/0.common/audit_20261209_images/superset_dash3_sanpham.png)
![MH-TCM-007-04 — Superset Đối Soát & Kiểm Toán Nghiệp Vụ](../../6.%20Test/0.common/audit_20261209_images/superset_dash4_doisoat.png)
![MH-TCM-007-05 — Airflow Home & Incremental Grid/Graph](../../6.%20Test/0.common/audit_20261209_images/airflow_home_zero_running.png)
![MH-TCM-007-05 — Airflow Incremental Grid](../../6.%20Test/0.common/audit_20261209_images/airflow_incremental_grid.png)
![MH-TCM-007-05 — Airflow Incremental Graph](../../6.%20Test/0.common/audit_20261209_images/airflow_incremental_graph.png)

### 7.3. Tiêu chí chấp nhận (`FUNC-TCM-007`)
- *Khi* truy vấn API `/api/v1/chart/{id}/data/` cho toàn bộ 21 chart trên 4 dashboard *thì* 21/21 chart phải trả `status = success`, `rowcount > 0`, không có `"No results"` và 10/10 KPI khớp ClickHouse sai lệch **`0`**.
- *Khi* dựng mới container `tcmart-superset` từ đầu *thì* `superset-init.sh` phải tự động import đủ 4 dashboard từ `infra/bi/dashboards/tcmart_dashboards.zip` (không lặp `ROW-N-*`, đủ `meta.uuid`) và áp lại `CLICKHOUSE_URI` thật mà không lỗi.
- *Khi* mở Airflow `/home` ở trạng thái nghỉ *thì* số DAG run `running` phải bằng **`0`** và không phát sinh lỗi `Callbacks.py`.

---

## 8. Lịch Sử Thay Đổi

| Phiên bản | Ngày | Người thực hiện | Nội dung thay đổi |
|---|---|---|---|
| `1.0` | 2026-12-09 | Nhóm phát triển TC MART | Khởi tạo tài liệu Đặc tả Use Case & Chức năng Hệ thống (7 `FUNC`, 17 `UC`, ma trận truy vết & phân quyền, hợp đồng dữ liệu pipeline, đặc tả UI khớp 100% code thật & 10 ảnh bằng chứng nghiệm thu) |
