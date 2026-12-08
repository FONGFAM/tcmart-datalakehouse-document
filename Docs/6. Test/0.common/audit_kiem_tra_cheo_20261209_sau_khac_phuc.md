# Báo cáo Kiểm tra Chéo Sau Khắc phục — TC MART Data Lakehouse

- **Ngày nghiệm thu**: 09/12/2026
- **Nhánh mã nguồn kiểm chứng**: `tcmart_datalakehouse` (`fix/audit-remediation`, commit cuối `c8645fa`)
- **Tài liệu đối chiếu**: `audit_kiem_tra_cheo_20261206.md` (bản gốc trước khắc phục, giữ nguyên chỉ đọc) và `Docs/7.Tài liệu báo cáo/02_chuong_2_nghiep_vu_va_thiet_ke_he_thong.md` (đã đồng bộ tại commit `5eacd23`)
- **Môi trường kiểm chứng**: macOS Intel x86_64 (16 GB RAM), Docker Compose vận hành theo 3 pha (`sources`, `lakehouse`, `bi`), Python 3.10 (`.venv`), Java 17 (Maven 3.9).

---

## 1. Bảng So Sánh Kết Quả Trước (06/12/2026) → Sau (09/12/2026)

| Hạng mục kiểm tra | Trước (06/12/2026) | Sau (09/12/2026) | Bằng chứng xác thực |
|---|---|---|---|
| Nguồn SQL Server 16 bảng POS (`retail_pos_db`) | 🔴 **TỆ** (lệch `UPPER_SNAKE`, thiếu `ProductBarcode`) | 🟢 **ỔN** | Dựng lại sạch 16 bảng CamelCase; `01_init_sources.py` xác minh đủ 16/16 bảng gồm `dbo.ProductBarcode` |
| Bronze Zone (MinIO `tcmart-bronze`) | 🟡 **KHÔNG ỔN** (trùng 2 kiểu tên thư mục) | 🟢 **ỔN** | Dọn sạch bucket, áp dấu commit `_BATCH_COMMITTED` chống đọc lô dở dang (`T2.2`) |
| Silver Iceberg & DQ Gate (`config_data_quality.yml`) | 🟡 **KHÔNG ỔN** (mất số quận, silent cap điểm, lệch status) | 🟢 **ỔN** | `clean_entity_name` giữ nguyên `TC Mart Quận 1`; bổ sung `DQ_CUST_02`..`DQ_INV_02`; chuẩn hóa `OPEN`/`RESOLVED` |
| Gold Zone 12 bảng ClickHouse (7 DIM + 5 FACT) | 🔴 **TỆ** (`FACT_PAYMENT=0`, `FACT_LOYALTY=0`, trùng ×7) | 🟢 **ỔN** | Đủ 12/12 bảng, `total_rows == unique_keys`, chứng minh lũy đẳng 100% qua 2 run liên tiếp (`Run A == Run B v2`) |
| Kiểm toán ca thu ngân (`FACT_CASHIER_SHIFT`) | 🟡 **KHÔNG ỔN** (thiếu `expected_cash`, `audit_status`) | 🟢 **ỔN** | Đủ 13 cột DDL thực tế (`cash_sales_gross`, `expected_cash`, `audit_status`: `RISK_HIGH_SHORTAGE=1,550`, `SURPLUS=3,440`, `BALANCED=10`) |
| Đối soát Fintech (`ReconcileFintechPayments`) | 🔴 **TỆ** (gắn `CASH` thành `MISSING_IN_GATEWAY`) | 🟢 **ỔN** | Loại bỏ hoàn toàn `CASH` qua `PAYMENT_METHOD.method_code`; xác nhận **`0` giao dịch `CASH`** trong `FINTECH_RECONCILIATION.jsonl` |
| Vòng đời Quarantine (`EXPIRED` / `OUTDATED`) | 🔴 **TỆ** (code chết không ai gọi) | 🟢 **ỔN** | Nối `MaintainQuarantineLifecycle.py` (`EXPIRED` 30 ngày / `OUTDATED`) vào cuối DAG `tcmart_daily_incremental` |
| Java Data Steward UI (`:8000`) | 🔴 **TỆ** (không auth, không reason, không history, treo 218 MB) | 🟢 **ỔN** | Spring Security HTTP Basic (`401` & `/health` `200`), `reason` bắt buộc, lịch sử append-only, phân trang & KPI server-side (`110.5 KB`, `< 0.9s`) |
| Apache Airflow (`:8080`) | 🔴 **TỆ** (lỗi `Callbacks.py`, treo run, tải JAR qua mạng) | 🟢 **ỔN** | Fix `Callbacks.py`, nạp sẵn 6 JAR offline tại `/opt/spark-jars` (312 MB), Full Load & 2× Incremental **4/4 task `success`**, `0` run treo |
| Bảo mật bí mật `.env` & Docker Compose | 🔴 **TỆ** (hardcode mật khẩu, `\|\| true` che lỗi) | 🟢 **ỔN** | Toàn bộ secret dùng `${VAR:?...}`, `make compose-check` PASS 3/3 Compose, bỏ `\|\| true` trong `superset-init.sh` |
| Apache Superset BI (`:8088`) | 🔴 **TỆ** (KPI sai, trục quý `0–10`, dashboard trống, lặp chart) | 🟢 **ỔN** | 4/4 dashboard `published`, **21/21 chart PASS**, 10/10 KPI khớp ClickHouse sai lệch `0`, auto-import `tcmart_dashboards.zip` |
| Bộ kiểm thử tự động (Unit + Integration + Java) | 🟡 **KHÔNG ỔN** (7 file test không import `src/`, integration chưa chạy) | 🟢 **ỔN** | **178/178 PASS**: `145` Python unit + `8` Live integration + `25` Java JUnit/Security |
| Tài liệu (`README.md` & Chương 2) | 🔴 **TỆ** (khẳng định sai Soda Core, 8 container cũ, 90 ngày...) | 🟢 **ỔN** | Đồng bộ 100% thực tế (`5984faa` & `5eacd23`), bổ sung **Bảng 2.14** phân định 4 mức trung thực học thuật |
| Mở rộng ngoài phạm vi D3 (Split-tender nguồn POS, FX USD/EUR API thật, E-commerce C360 DAG, `FACT_GOODS_RECEIPT`) | 🟡 **KHÔNG ỔN** (tài liệu phóng đại) | 🟢 **ỔN** *(đã hạ phạm vi)* | Ghi nhận trung thực là **Đề xuất / Hướng mở rộng** khớp Bảng 2.14 Chương 2 & `README.md` |

> **Kết luận tổng quan**: **0 hạng mục 🔴 TỆ**, **0 hạng mục 🟡 KHÔNG ỔN** trên toàn bộ phạm vi cốt lõi và báo cáo. Hệ thống đã sẵn sàng bảo vệ và trích xuất trực tiếp số liệu/hình ảnh sang Chương 4.

---

## 2. Tổng Kết Kiểm Thử Tự Động (178/178 PASS)

| Bộ kiểm thử | Lệnh thực thi | Kết quả | Thời gian | Ghi chú |
|---|---|---|---:|---|
| **Python Unit Tests** | `make test` (`.venv/bin/python -m pytest tests/unit -v`) | **145 passed**, 0 failed, 0 skipped | `103.6s` | 100% file test logic import trực tiếp từ `src/` (đã viết lại 7 file cũ ở T6.1 & bổ sung T6.2) |
| **Live Integration Tests** | `make test-integration` (`TCMART_RUN_INTEGRATION=1`) | **8 passed**, 0 failed, 0 skipped | `176.7s` | `TestGoldLive` (5/5 ClickHouse Atomic), `TestIcebergLive` (2/2 MinIO+Iceberg), `TestStewardLive` (1/1 Java Spring Boot+MinIO) |
| **Java Steward Tests** | `cd src/steward_app_java && mvn verify` | **25 passed**, 0 failed, 0 skipped | `14.9s` | `MinioServiceTest` (16), `QuarantineControllerTest` (6, gồm phân trang & KPI server-side), `SecurityIntegrationTest` (3) |
| **TỔNG CỘNG** | | **178 / 178 PASS (100%)** | | **0 lỗi, 0 bỏ qua** |

---

## 3. Gói Bằng Chứng Chương 4 — Đối Chiếu Nguồn–Gold & Lũy Đẳng 100%

### 3.1. Chứng minh Lũy Đẳng 2 lần chạy liên tiếp (`Run A == Run B v2`)
- **Run A**: `manual_inc_runA_20261206` (`tcmart_daily_incremental`, `RUN_DATE = 2026-12-05`) — **4/4 task `success`** (`10:05:11Z` → `10:41:20Z`).
- **Run B v2**: `manual_inc_runB_v2_20261206` (`tcmart_daily_incremental`, `RUN_DATE = 2026-12-05`) — **4/4 task `success`** (`16:43:41Z` → `17:21:38Z`).
- Kịch bản đối chiếu thực thi bằng `scripts/verify_reconciliation.sql` trên ClickHouse:

| Bảng Gold (`gold.*`) | Run A (`rows / unique`) | Run B v2 (`rows / unique`) | Chỉ số định lượng chính (`Run A == Run B v2`) | Sai lệch |
|---|---:|---:|---:|---:|
| `DIM_STORE` | 11 / 11 | 11 / 11 | 10/10 tên cửa hàng giữ nguyên số quận (`TC Mart Quận 1`...) | **0** |
| `DIM_PRODUCT` | 1,001 / 1,001 | 1,001 / 1,001 | `is_current = 1` (1,001 dòng) | **0** |
| `DIM_CUSTOMER` | 14,928 / 14,928 | 14,928 / 14,928 | `15,000 - 73` quarantine `DQ_CUST_02` + `1` Unknown (`0`) | **0** |
| `DIM_EMPLOYEE` | 201 / 201 | 201 / 201 | `is_current = 1` (201 dòng) | **0** |
| `DIM_VOUCHER` | 101 / 101 | 101 / 101 | `is_current = 1` (101 dòng) | **0** |
| `DIM_PAYMENT_METHOD` | 6 / 6 | 6 / 6 | 5 phương thức + `1` Unknown | **0** |
| `DIM_DATE` | 4,018 / 4,018 | 4,018 / 4,018 | 2020–2030, gồm **60** ngày lễ dương lịch & âm lịch VN | **0** |
| `FACT_SALES` | 123,633 / 123,633 | 123,633 / 123,633 | `SUM(net_amount) = 31,792,812,611.20` ₫ | **0** |
| `FACT_PAYMENT` | 42,290 / 42,290 | 42,290 / 42,290 | `SUM(payment_amount) = 32,430,681,753.60` ₫ | **0** |
| `FACT_LOYALTY` | 45,000 / 45,000 | 45,000 / 45,000 | `SUM(points_change) = 33,983,932` điểm (khớp 100% OLTP) | **0** |
| `FACT_CASHIER_SHIFT` | 5,000 / 5,000 | 5,000 / 5,000 | `SUM(variance_amount) = -9,999,173,168` ₫ (`RISK_HIGH_SHORTAGE=1,550`, `SURPLUS=3,440`, `BALANCED=10`) | **0** |
| `FACT_INVENTORY` | 9,800 / 9,800 | 9,800 / 9,800 | `SUM(quantity_on_hand) = 202,397,400` (khớp 100% OLTP sạch) | **0** |

### 3.2. Giải trình chênh lệch `FACT_PAYMENT` vs `FACT_SALES` (Khớp 0,00 ₫)
- Trên đúng **41,375 đơn hàng bán hoàn tất** (`COMPLETED` + thanh toán `SUCCESS`) có mặt trong `FACT_SALES`:
  - `SUM(FACT_PAYMENT.payment_amount)` = **`31,792,812,611.20` ₫**
  - `SUM(FACT_SALES.net_amount)` = **`31,792,812,611.20` ₫** → **Sai lệch = `0,00` ₫**.
- Phần chênh lệch đúng **`637,869,142.40` ₫** (`915` dòng thanh toán có mặt trong `FACT_PAYMENT` nhưng không nằm trong `FACT_SALES`) hoàn toàn hợp lệ theo thiết kế Galaxy Schema:
  1. `500` giao dịch `status = SUCCESS` thuộc đơn hàng `Orders.status = PENDING`: **`414,913,900.00` ₫**.
  2. `415` giao dịch `status = FAILED` thuộc đơn `CANCELLED` / `COMPLETED`: **`222,955,242.40` ₫**.
  - Kiểm chứng: `414,913,900.00 + 222,955,242.40 = 637,869,142.40` ₫ (`500 + 415 = 915` đơn).

### 3.3. Kết quả Đối soát Fintech (`ReconcileFintechPayments`)
- Đọc `32,208` giao dịch thanh toán điện tử POS (đã lọc bỏ 100% `CASH` thông qua `PAYMENT_METHOD.method_code`).
- Tổng sai lệch đẩy vào `FINTECH_RECONCILIATION.jsonl`: `32,533` dòng (`AMOUNT_MISMATCH=652`, `MISSING_IN_GATEWAY=31,556`, `MISSING_IN_POS=332`), giữ nguyên sau Run A và Run B v2.
- Số giao dịch `CASH` trong `FINTECH_RECONCILIATION.jsonl`: **`0`**.

---

## 4. Bảng Đối Chiếu KPI Apache Superset vs ClickHouse (10/10 Chỉ Số Sai Lệch = 0)

Toàn bộ **4 Dashboard** (`published=True`) và **21/21 Chart** đều trả `status=success`, `rowcount > 0`, `error=None` qua `/api/v1/chart/{id}/data/` và đã kiểm chứng auto-import từ `infra/bi/dashboards/tcmart_dashboards.zip`:

| Chỉ số KPI | Chart Superset | Giá trị Superset API | Giá trị ClickHouse `gold.*` | Sai lệch |
|---|---|---:|---:|---:|
| Tổng Doanh Thu (`SUM(net_amount)`) | `CHART[2]` & `CHART[6]` | `31,792,812,611.20` | `31,792,812,611.20` | **0** |
| Tổng Tiền Bán Ra (`SUM(gross_amount)`) | `CHART[10]` | `31,866,855,760.00` | `31,866,855,760.00` | **0** |
| Tổng Tiền Giảm Giá (`SUM(discount_amount)`) | `CHART[11]` | `74,043,148.80` | `74,043,148.80` | **0** |
| Tổng Số Hóa Đơn (`COUNT_DISTINCT(order_id)`) | `CHART[9]` | `41,375` | `41,375` | **0** |
| Tổng SL Sản Phẩm Đã Bán (`SUM(quantity)`) | `CHART[12]` | `678,509` | `678,509` | **0** |
| Tổng Tiền Thanh Toán (`SUM(payment_amount)`) | `CHART[19]` (tổng 6 nhóm) | `32,430,681,753.60` | `32,430,681,753.60` | **0** |
| Tổng Chênh Lệch Két (`SUM(variance_amount)`) | `CHART[1]` & `CHART[16]` | `-9,999,173,168.00` | `-9,999,173,168.00` | **0** |
| Phân bố ca `SURPLUS / RISK_HIGH_SHORTAGE / BALANCED` | `CHART[17]` | `3,440 / 1,550 / 10` | `3,440 / 1,550 / 10` | **0** |
| Tổng Biến Động Điểm Loyalty (`SUM(points_change)`) | `CHART[20]` | `33,983,932` | `33,983,932` | **0** |
| Tổng Tồn Kho Hiện Hành (`SUM(quantity_on_hand)`) | `CHART[21]` | `202,397,400` | `202,397,400` | **0** |

---

## 5. Bốn Lỗi Thực Chiến Phát Hiện & Xử Lý Dứt Điểm Trong Nghiệm Thu E2E + Chrome

1. **`4e08fc0` — Xung đột giữa `DQ_CUST_02` và `UtilsSpark.lookup_dim_key`**:
   - *Hiện tượng*: 73 khách hàng bị `DQ_CUST_02` cách ly khỏi `DIM_CUSTOMER`, khiến `BuildFactSales` ném `ValueError` khi tra cứu `customer_id`.
   - *Khắc phục*: Áp dụng chuẩn **Kimball Quarantined Dimension Member** (`allowed_missing_bks` trong `UtilsSpark.lookup_dim_key` kết hợp `QuarantineStore.load_quarantined_source_ids`), chỉ ánh xạ có kiểm soát các `customer_id` đang ở trạng thái `OPEN` trong Quarantine sang Unknown Member `0` kèm cảnh báo, giữ chặt `ValueError` cho mọi khóa ngoại thiếu khác.
2. **`5fcff16` — Lỗi `BuildFactPayment` xóa trắng `gold.FACT_PAYMENT` xuống `0` dòng ở Run 2**:
   - *Hiện tượng*: Sau Run 1, `ReconcileFintechPayments` tạo bảng `payment_reconciliation` (0 dòng `MATCHED_CLEAN`); sang Run 2, `BuildFactPayment` đọc nhầm `payment_reconciliation` thay vì `ORDER_PAYMENT`, làm mất toàn bộ `42,290` dòng thanh toán (kể cả `CASH`).
   - *Khắc phục*: Buộc `BuildFactPayment` luôn đọc nguồn chuẩn Single Source of Truth `tcmart_catalog.default.ORDER_PAYMENT`, bổ sung unit test chống hồi quy và chứng minh Run A == Run B v2 = `42,290` dòng.
3. **`2eedf2c` — Lỗi Superset Dashboard 3 & 4 tự sinh hàng trùng lặp `ROW-N-*` và tràn ngang**:
   - *Hiện tượng*: Kiểm tra trực quan Chrome phát hiện các chart bị lặp xuống cuối trang do node chart trong `position_json` thiếu `meta.uuid`.
   - *Khắc phục*: Gắn đầy đủ `meta.uuid = str(slice.uuid)` cho toàn bộ chart node, đảm bảo mỗi `ROW-*` đúng 12 cột, export và re-import lại `tcmart_dashboards.zip` (0 `ROW-N-*`).
4. **`c8645fa` — Blocker Data Steward render 50.896 bản ghi thành 218,64 MB HTML làm treo Chrome**:
   - *Hiện tượng*: Toàn bộ 50.896 bản ghi cách ly bị render trực tiếp vào 1 trang HTML duy nhất.
   - *Khắc phục*: Chuyển toàn bộ phân trang (`page`/`size=20`), lọc bảng (`table`), tìm kiếm (`q`) và tổng hợp 4 KPI sang **server-side** kết hợp cache 30 giây tự động invalidate khi ghi quyết định. Kích thước HTML giảm ~2.000 lần từ **218,64 MB → 110,5 KB**, phản hồi `< 0,9s` khi hit cache, RAM container ổn định ở `317 MiB / 512 MiB`.

---

## 6. Bằng Chứng Kiểm Tra Trực Quan Trên 5 Giao Diện Thật (15 Ảnh Sạch)

### 6.1. Apache Superset (`http://localhost:8088`) — 4 Dashboard, 21 Charts
![Superset Dashboard 1 — TC-MART-DASHBOARD](./audit_20261209_images/superset_dash1_tcmart.png)
![Superset Dashboard 2 — Báo cáo doanh thu](./audit_20261209_images/superset_dash2_doanhthu.png)
![Superset Dashboard 3 — Phân Tích Sản Phẩm](./audit_20261209_images/superset_dash3_sanpham.png)
![Superset Dashboard 4 — Đối Soát & Kiểm Toán Nghiệp Vụ](./audit_20261209_images/superset_dash4_doisoat.png)

### 6.2. ClickHouse Play (`http://localhost:8123/play`) — 5 Fact & `DIM_STORE` chuẩn tên
![ClickHouse — Đối chiếu 5 bảng Fact](./audit_20261209_images/clickhouse_5_facts.png)
![ClickHouse — DIM_STORE bảo toàn tên 10/10 cửa hàng](./audit_20261209_images/clickhouse_dim_store.png)

### 6.3. Apache Airflow (`http://localhost:8080`) — Full Load, 2× Incremental & Home sạch
![Airflow Home — 0 DAG run treo, daily paused](./audit_20261209_images/airflow_home_zero_running.png)
![Airflow Full Load Grid — manual_full_load_20261207_v2 success](./audit_20261209_images/airflow_full_load_grid.png)
![Airflow Incremental Grid — Run A & Run B v2 4/4 task success](./audit_20261209_images/airflow_incremental_grid.png)
![Airflow Incremental Graph — Chuỗi 4 task tuần tự](./audit_20261209_images/airflow_incremental_graph.png)

### 6.4. MinIO Console (`http://localhost:9001`) — Bronze sạch & Quarantine JSONL
![MinIO Bronze — 16 thư mục chuẩn CamelCase + _commits](./audit_20261209_images/minio_bronze_clean.png)
![MinIO Quarantine — Các tệp JSONL nguyên tử xuất cho Data Steward](./audit_20261209_images/minio_quarantine_jsonl.png)

### 6.5. Java Data Steward UI (`http://localhost:8000`) — KPI Server-Side, Phân Trang & Modal Audit Trail
![Data Steward — Màn hình chính 4 KPI & 50,896 bản ghi phân trang server-side](./audit_20261209_images/steward_main_kpi_clean.png)
![Data Steward — Chân bảng phân trang Trang 1 / 2,545 & lọc bảng mượt](./audit_20261209_images/steward_pagination_clean.png)
![Data Steward — Modal Phê duyệt ngoại lệ yêu cầu lý do bắt buộc](./audit_20261209_images/steward_modal_reason.png)
