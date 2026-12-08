# Tham Chiếu Chuẩn Ngành Bán Lẻ Đa Kênh & Kiến Trúc Data Lakehouse

> **Status**: REFERENCE + GAP ANALYSIS
> **Verified against**: `tcmart_datalakehouse` `main` (`ccd1dbe` — 178/178 tests PASS)
> **Last verified**: 2026-12-09
> **Phân định trạng thái**: Tài liệu này tách bạch rõ 3 nhãn:
> - **`IMPLEMENTED`**: Đã triển khai, chạy kiểm chứng E2E trên nhánh `main` (`ccd1dbe`).
> - **`TARGET_UPGRADE (U1–U6)`**: Mục tiêu nâng cấp nghiệp vụ & kỹ thuật đã định vị rõ từ phân tích khoảng cách (Gap Analysis).
> - **`INDUSTRY_BENCHMARK / FUTURE`**: Chuẩn tham chiếu toàn ngành bán lẻ và định hướng mở rộng môi trường Production.

---

## Mục Lục
1. [Tổng hợp 8 kiến trúc & dự án Data Lakehouse bán lẻ thực tế & 6 mẫu hình hội tụ](#1-tổng-hợp-8-kiến-trúc--dự-án-data-lakehouse-bán-lẻ-thực-tế--6-mẫu-hình-hội-tụ)
2. [Chuẩn mô hình hóa Kimball & Bộ KPI bán lẻ siêu thị thực tế](#2-chuẩn-mô-hình-hóa-kimball--bộ-kpi-bán-lẻ-siêu-thị-thực-tế)
3. [Kiểm soát két thu ngân, Đối soát Fintech & Bối cảnh Bán lẻ Việt Nam (2024–2025)](#3-kiểm-soát-két-thu-ngân-đối-soát-fintech--bối-cảnh-bán-lẻ-việt-nam-20242025)
4. [Quản trị Chất lượng Dữ liệu, Quarantine Closed-Loop, Customer 360, SCD2 vs Iceberg Time-Travel & Data Observability](#4-quản-trị-chất-lượng-dữ-liệu-quarantine-closed-loop-customer-360-scd2-vs-iceberg-time-travel--data-observability)
5. [Phân tích Khoảng cách Nghiệp vụ TC MART hiện tại (`main/ccd1dbe`) vs Chuẩn ngành (Gap Analysis B1–B6 → Lộ trình `U1–U6`)](#5-phân-tích-khoảng-cách-nghiệp-vụ-tc-mart-hiện-tại-mainccd1dbe-vs-chuẩn-ngành-gap-analysis-b1b6--lộ-trình-u1u6)

---

## 1. Tổng hợp 8 kiến trúc & dự án Data Lakehouse bán lẻ thực tế & 6 mẫu hình hội tụ

### 1.1. Tám hệ thống & dự án tham chiếu (`INDUSTRY_BENCHMARK`)

| # | Doanh nghiệp / Dự án | Stack lõi | Quy mô & Kết quả đo lường | Nguồn tham chiếu |
|---|---|---|---|---|
| 1 | **Walmart Global Tech** | Apache Hudi, Kafka, Spark, Trino/BigQuery, Delta Sharing | 600k+ cores, 255M khách, 10.750+ cửa hàng; tiết kiệm **$5,6M/năm**, giảm **90%** thời gian ra insight, chia sẻ dữ liệu với **300+ NCC** | [Walmart Global Tech](https://medium.com/walmartglobaltech/lakehouse-at-fortune-1-scale-480bcb10391b) |
| 2 | **Target Tech ("The Ledger")** | Hybrid Kafka + RocksDB stateful streaming | **360.000** giao dịch tồn kho/giây lúc cao điểm; **~250M** dự báo availability/ngày | [Target Tech Blog](https://tech.target.com/blog/solving-product-availability-with-ai) |
| 3 | **Kroger / 84.51°** | Databricks, Delta Lake, Unity Catalog, BigQuery | **62M** hộ gia đình Mỹ, ~40 bảng chiều lõi; giảm **85%** thời gian chạy, tăng **100×** luồng tự động | [Databricks — 84.51°](https://www.databricks.com/resources/customer-success-stories/8451) |
| 4 | **Decathlon** | Databricks Unity Catalog, Spark / Polars / DuckDB interoperability | ~**1.700** cửa hàng tại 60–70 quốc gia; thống nhất quản trị cho bài toán CLV & demand forecasting | [Databricks Data+AI Summit](https://www.databricks.com/dataaisummit/session/decathlons-race-to-unified-governance-securing-interoperability-at-scale) |
| 5 | **Carrefour** | Google Cloud BigQuery + Gemini RAG | ~**11M** giao dịch/ngày; giảm **40%–45%** chi phí vận hành; Gemini RAG rút thời gian hỗ trợ SQL từ nhiều giờ xuống **< 2 phút** | [Google Cloud — Carrefour](https://cloud.google.com/customers/carrefour) |
| 6 | **Instacart & Shopee (ClickHouse)** | Kafka + ClickHouse `MergeTree` | Phát hiện gian lận thời gian thực (Yoda), dashboard vận hành & distributed tracing độ trễ **dưới 1 giây** | [Instacart Tech](https://medium.com/tech-at-instacart/real-time-fraud-detection-with-yoda-and-clickhouse-72f10b8cf8a7), [ClickHouse — Shopee](https://clickhouse.com/blog/shopees-journey-to-distributed-tracing-with-clickhouse) |
| 7 | **Databricks Lakehouse for Retail & ORDM** | Medallion Delta/Iceberg + Open Retail Data Model | Chuẩn hóa thực thể POS, tồn kho, khuyến mãi, chuỗi cung ứng cho chuỗi bán lẻ đa kênh | [Databricks Retail](https://www.databricks.com/solutions/industries/retail), [Open Retail Data Model](https://github.com/databricks-industry-solutions/open-retail-data-model) |
| 8 | **Iceberg + ClickHouse & Dự án OSS bán lẻ** | Apache Iceberg + ClickHouse + Spark/Airflow/Superset | Kiến trúc Lakehouse mã nguồn mở chạy được từ máy trạm đến production | [ClickHouse + Iceberg](https://clickhouse.com/blog/climbing-the-iceberg-with-clickhouse), [lakehouse-at-home](https://github.com/lisancao/lakehouse-at-home), [retail_lakehouse](https://github.com/PiyushSinghKumar/retail_lakehouse), [StreamCommerce-Lakehouse-360](https://github.com/analyticsdurgesh/StreamCommerce-Lakehouse-360) |

### 1.2. Đối chiếu 6 mẫu hình hội tụ với stack thực tế của TC MART

| # | Mẫu hình hội tụ toàn ngành | Triển khai thực tế tại TC MART (`main/ccd1dbe`) | Trạng thái |
|---|---|---|---|
| 1 | **Open Table Format (Iceberg/Delta/Hudi)** hỗ trợ ACID `MERGE INTO` & Time-Travel | Apache Iceberg 1.5.2 trên MinIO (`tcmart-silver`) hỗ trợ `MERGE INTO` lũy đẳng | `IMPLEMENTED` (Time-Travel demo: `TARGET_UPGRADE U3`) |
| 2 | **Medallion 3 tầng (Bronze–Silver–Gold)** bảo toàn raw bất biến | `tcmart-bronze` (kèm `_BATCH_COMMITTED`) → `tcmart-silver` (Iceberg) → `gold.*` (ClickHouse) | `IMPLEMENTED` |
| 3 | **Kimball Star / Galaxy Schema** với Conformed Dimensions & SCD Type 2 | 7 Dimensions (SCD2 + `DIM_DATE` 60 ngày lễ VN) + 5 Facts lõi trên ClickHouse | `IMPLEMENTED` (chứng minh sống SCD2 2 phiên bản: `TARGET_UPGRADE U3`) |
| 4 | **Hot/Cold Serving (ClickHouse `MergeTree`)** với Atomic Swap | ClickHouse 24.3 Atomic Staging `gold.<table>__stage_<uuid>` + `EXCHANGE TABLES`, phục vụ Apache Superset (4 dashboards, 21 charts) | `IMPLEMENTED` |
| 5 | **Unified Batch/Incremental Ingestion** điều phối tuần tự, lũy đẳng | Apache Airflow 2.9.3 + PySpark `local[2]` offline JAR `/opt/spark-jars` + `pipeline_lock` | `IMPLEMENTED` (tối ưu Incremental ≤ 6–8 phút: `TARGET_UPGRADE U4`) |
| 6 | **Governance, Data Quality Gate & Data Steward** | `config_data_quality.yml` + Iceberg `quarantine_records` + Java 17 Spring Boot Steward UI (HTTP Basic, append-only audit trail, phân trang server-side) | `IMPLEMENTED` (Closed-Loop tái kiểm định sống & Observability Mart: `TARGET_UPGRADE U2, U6`) |

---

## 2. Chuẩn mô hình hóa Kimball & Bộ KPI bán lẻ siêu thị thực tế

### 2.1. Các nguyên tắc Kimball áp dụng trực tiếp ([Kimball Group](https://www.kimballgroup.com))
- **Tip #95 & #133 (`FACT_SALES` grain dòng hàng & phân bổ voucher đầu đơn)**: Flatten thuộc tính đầu đơn lên từng dòng sản phẩm; voucher áp toàn đơn phải phân bổ tỷ lệ theo công thức $\text{voucher\_amt} \times \frac{\text{line\_gross}}{\sum \text{order\_gross}}$ và xử lý sai số làm tròn bằng **Largest Remainder Method** để tổng chiết khấu dòng khớp tuyệt đối chiết khấu đầu đơn.
- **Tip #135 & #142 (`FACT_PAYMENT` Split-Tender & Cấm Fan-Trap)**: `FACT_PAYMENT` mang grain *1 lần thanh toán của đơn hàng*. **Tuyệt đối không JOIN trực tiếp `FACT_SALES × FACT_PAYMENT`** vì sẽ tạo tích Đề-các (**Fan-Trap**) làm nhân đôi doanh thu và số tiền thanh toán; báo cáo liên bảng phải dùng kỹ thuật **Drill Across** qua các Conformed Dimensions (`DIM_DATE`, `DIM_STORE`, `DIM_CUSTOMER`).
- **Tip #156 (`FACT_RETURNS` & POS Voids)**: Giao dịch hủy (`VOIDED`) và trả hàng (`RETURNED`) phải tách bạch khỏi doanh thu thuần (`FACT_SALES`) để không làm méo tỷ lệ khuyến mãi và giá trị giỏ hàng trung bình (AOV).
- **Tip #166 (`FACT_INVENTORY` Semi-Additive Periodic Snapshot)**: Tồn kho cuối ngày là số đo **bán cộng (semi-additive)** — chỉ được cộng theo `DIM_STORE` và `DIM_PRODUCT`, **tuyệt đối không cộng dồn theo `DIM_DATE`** (phải dùng giá trị ngày mới nhất hoặc trung bình `AVG`).
- **Tip #167 (`FACT_LOYALTY` & Chuẩn kế toán [ASC 606 / IFRS 15 — PwC Viewpoint](https://viewpoint.pwc.com))**: Điểm thưởng tích lũy chưa đổi là **nghĩa vụ doanh thu chưa thực hiện (contract liability)** trên bảng cân đối kế toán; hệ thống cần ghi nhận đầy đủ cả `EARN` (chỉ trên đơn hoàn tất), `REDEEM`, `ADJUSTMENT` và theo dõi tỷ lệ không đổi điểm (*breakage*).

### 2.2. Bộ ngưỡng KPI tham chiếu ngành siêu thị (`INDUSTRY_BENCHMARK`)

| Nhóm chỉ số | Chỉ số KPI | Ngưỡng chuẩn ngành siêu thị | Nguồn |
|---|---|---|---|
| **Biên lợi nhuận** | Biên lợi nhuận gộp (Gross Margin) | **25%–30%** (hàng khô 15%–20%, tươi sống 35%–45%+) | [FMI](https://www.fmi.org) |
| | Biên lợi nhuận ròng (Net Profit Margin) | **1,6%–2,1%** *(chỉ cần thất thoát 1%–2% sẽ xóa sổ toàn bộ lãi ròng)* | [FMI](https://www.fmi.org) |
| **Tồn kho & Cung ứng** | Vòng quay tồn kho (Inventory Turnover) | **12–16+ vòng/năm** | [FMI](https://www.fmi.org) |
| | GMROI | **3,2 – 4,5+** | [FMI](https://www.fmi.org) |
| | Tỷ lệ hết hàng (Stock-Out Rate) | Trung bình **~5,8%**; xuất sắc **< 3%** | [FMI](https://www.fmi.org) |
| **Thất thoát (Shrinkage)** | Tỷ lệ thất thoát siêu thị / toàn ngành bán lẻ | **1,5%–3,9%** ở siêu thị; **1,6%** ($112,1B) toàn ngành bán lẻ Mỹ *(36% trộm ngoài, 29% nội bộ, 27% lỗi quy trình/quản trị, 8% không rõ)* | [NRF Retail Security](https://nrf.com/resources/retail-safety-and-security-resources) |
| **Khách hàng & Loyalty** | Độ phủ chương trình thành viên | **93%–97%** doanh thu qua thẻ thành viên; **30%–50%** thành viên đổi điểm tích cực; **60%–90%** tỷ lệ điểm được đổi; nhóm đổi điểm chi tiêu gấp **~3,1×** | [FMI](https://www.fmi.org) |

---

## 3. Kiểm soát két thu ngân, Đối soát Fintech & Bối cảnh Bán lẻ Việt Nam (2024–2025)

### 3.1. Đặc thù thị trường bán lẻ & thanh toán Việt Nam (`INDUSTRY_BENCHMARK`)
- **Tăng trưởng thanh toán số (SBV / NAPAS)**: Giao dịch không tiền mặt năm 2024 tăng **+56% YoY**, tổng giá trị cuối 2025 ước đạt **~28× GDP**; riêng thanh toán qua mã QR tăng **+124,1% giá trị YoY (2025)** trong khi rút tiền mặt ATM giảm **16%–29%**.
- **Quy mô chuỗi siêu thị thực tế**: WinCommerce vượt **39 nghìn tỷ VND** (2025), Bách Hóa Xanh vượt **41 nghìn tỷ VND** (2024); tuy nhiên **70%–80%** điểm mở mới tại tỉnh/nông thôn vẫn có tỷ trọng tiền mặt lớn → tạo **áp lực kép** cho Data Lakehouse: vừa kiểm soát chặt thất thoát két tiền mặt tại quầy, vừa đối soát đa cổng QR/Ví/Thẻ.

### 3.2. Biểu phí MDR thực tế tại Việt Nam & Chu kỳ quyết toán T+1
*(Lưu ý: Ngân hàng Nhà nước nghiêm cấm đơn vị chấp nhận thẻ thu phụ phí MDR từ người tiêu dùng)*

| Kênh thanh toán | Phí MDR tham chiếu tại Việt Nam | Chu kỳ quyết toán |
|---|---|---|
| **VietQR / NAPAS** | **0,5% – 1,1%** | T+1 (hoặc NAPAS 247 tức thời) |
| **Ví điện tử (MoMo, VNPay-QR, ZaloPay)** | **1,5% – 2,5%** | T+1 |
| **Thẻ Visa / MasterCard nội địa** | **1,5% – 2,0%** (Debit) / **2,0% – 2,6%** (Credit) | T+1 |
| **Thẻ quốc tế** | **2,5% – 3,9%** | T+1 / T+2 |
| **BNPL / Trả góp** | **3,0% – 6,0%** | Theo kỳ đối soát đối tác |

### 3.3. Chuẩn đối soát cổng thanh toán & Kiểm soát ca thu ngân
- **Tỷ lệ khớp tự động (STP Match Rate — Stripe / Modern Treasury / Adyen / ReconArt)**:
  - Đẳng cấp cao: **95% – 99%**; mức phổ thông: **85% – 94%**; tỷ lệ ngoại lệ cần xử lý thủ công chỉ nên chiếm **1% – 5%**.
- **6 mã ngoại lệ đối soát chuẩn**:
  1. `AMOUNT_MISMATCH`: Khớp mã đơn nhưng lệch số tiền POS vs sao kê cổng.
  2. `MISSING_IN_GATEWAY`: Có giao dịch điện tử `SUCCESS` trên POS nhưng thiếu trên sao kê cổng.
  3. `MISSING_IN_POS`: Cổng thanh toán đã trừ tiền khách nhưng POS không ghi nhận (rớt mạng / lỗi in bill).
  4. `FEE_MDR_VARIANCE`: Phí cổng bị khấu trừ lệch khỏi biểu phí hợp đồng MDR.
  5. `CHARGEBACK_DISPUTE` / `STATUS_CONFLICT`: Giao dịch bị tra soát, hoàn tiền hoặc lệch trạng thái giữa 2 hệ thống.
  6. `TIMING_CUTOFF_LAG`: Giao dịch phát sinh sát giờ cut-off cuối ngày, treo ở trạng thái `PENDING_SETTLEMENT` trong cửa sổ **T+0..T+3** trước khi kết luận thiếu hụt.
- **Kiểm soát ca thu ngân & Gian lận két cân bằng (Balanced-Drawer Fraud)**:
  - Chuẩn vận hành: **`Opening Float` cố định**, **Blind Close** (thu ngân không thấy số tiền lý thuyết trước khi nhập số kiểm đếm), nguyên tắc **1 thu ngân = 1 két**.
  - Thang rủi ro lệch két quy đổi cho bán lẻ Việt Nam: `BALANCED` (`= 0`), `MINOR` (`20k – 200k` VND), `MODERATE` (`200k – 500k` VND + theo dõi cộng dồn 30 ngày), `RISK_HIGH_SHORTAGE` (`< -500.000` VND).
  - **Cảnh báo gian lận két cân bằng (*Balanced-Drawer Fraud*)**: Hơn **60%** gian lận nội bộ tại quầy xảy ra ngay cả khi két tiền mặt cân bằng (`variance = 0`) thông qua hủy đơn sau khi thu tiền (*post-void*), giảm giá trái phép hoặc mở két không bán hàng (*No-Sale*).

---

## 4. Quản trị Chất lượng Dữ liệu, Quarantine Closed-Loop, Customer 360, SCD2 vs Iceberg Time-Travel & Data Observability

1. **Quarantine Closed-Loop 4 giai đoạn** *(Databricks DLT / Great Expectations / dbt `--store-failures`)*:
   - **GĐ 1 — Phát hiện & Cách ly**: Chặn bản ghi vi phạm tại DQ Gate, ghi sổ cái Iceberg `quarantine_records` (`OPEN`) và cảnh báo.
   - **GĐ 2 — Data Steward RCA**: Chuyên viên phân tích nguyên nhân gốc qua giao diện được bảo vệ (HTTP Basic) và chọn hành động kèm `reason` bắt buộc.
   - **GĐ 3 — Khắc phục có kiểm soát**: Lưu quyết định bất biến `steward_decisions/<sha256>/<epoch_ms>.json` (bản `edit` chuyển chờ tái kiểm định `EDITED_PENDING_RECHECK`, không đẩy thẳng vào Silver).
   - **GĐ 4 — Nạp bù lũy đẳng**: Pipeline tái kiểm định bản `edit`, đạt chuẩn mới `MERGE INTO` vào Silver & chuyển trạng thái `RESOLVED`; bản quá hạn 30 ngày → `EXPIRED`, bản có phiên bản nguồn mới hợp lệ → `OUTDATED`.
2. **Customer 360 Identity Resolution** *(Amperity / Databricks / CDP)*:
   - Trên thực tế, **30%–50%+** giao dịch POS là khách vãng lai chưa định danh.
   - Khớp xác định (**Deterministic** theo SĐT chuẩn hóa 10 số VN / Email / Loyalty ID) đạt tỷ lệ khớp **30%–50%** với **0% dương tính giả** (`IMPLEMENTED` trong `BuildCustomer360.py`).
   - Khớp lai (**Hybrid** xác suất >85% + luật Survivorship) đạt **70%–85%+** (`FUTURE`).
3. **Phân biệt SCD Type 2 và Apache Iceberg Time-Travel**:
   - **KHÔNG dùng SCD Type 2 trên `DIM_PRODUCT` cho biến động giá bán hàng ngày** (gây phình kích thước bảng chiều); giá giao dịch thực tế (`unit_price`, `discount_amount`, `net_amount`) lưu trên `FACT_SALES`, còn SCD2 chỉ theo dõi thuộc tính cấu trúc (danh mục, nhà cung cấp, trạng thái).
   - **Iceberg Time-Travel** là snapshot lưu trữ vật lý phục vụ debug/rollback ngắn hạn và sẽ hết hạn theo chính sách `expire_snapshots` — **tuyệt đối không thay thế SCD Type 2** cho truy vấn lịch sử nghiệp vụ dài hạn.
4. **5 trụ cột Data Observability** *(Monte Carlo / Soda)*:
   - **Freshness** (độ trễ cập nhật), **Volume** (bất thường sản lượng dòng), **Schema** (biến đổi cột/kiểu), **Distribution** (phân bố ngoại lệ/tỷ lệ NULL), **Lineage** (truy vết nguồn → đích).
   - Mục tiêu chuẩn Gold Tier-1: **DQ Pass Rate > 98%–99%**, **SLA Compliance > 95%**, rút ngắn thời gian khôi phục sự cố (TTR) từ ~15 giờ xuống vài phút (`TARGET_UPGRADE U6`).

---

## 5. Phân tích Khoảng cách Nghiệp vụ TC MART hiện tại (`main/ccd1dbe`) vs Chuẩn ngành (Gap Analysis B1–B6 → Lộ trình `U1–U6`)

Hệ thống hiện tại (`main/ccd1dbe`) đã đạt **100% đúng kỹ thuật** (`178/178 tests PASS`, lũy đẳng 12/12 bảng Gold, 21/21 chart Superset khớp 0 sai lệch). Tuy nhiên, khi đối chiếu dữ liệu thực nghiệm với chuẩn ngành bán lẻ ở Mục 1–4, phát hiện **6 bất hợp lý nghiệp vụ ở tập dữ liệu giả lập (B1–B6)** và **4 năng lực Lakehouse cần chứng minh sống**:

| Mã Gap | Hiện trạng đo được trên `main/ccd1dbe` | Chuẩn ngành bán lẻ | Lộ trình nâng cấp (`TARGET_UPGRADE`) |
|---|---|---|---|
| **B1 — Ca thu ngân** | Tổng lệch két `-9,999,173,168` ₫ (`1,550` ca thiếu nặng, `3,440` ca thừa) do `Orders.shift_id` sinh ngẫu nhiên lệch `store_id` & khung giờ ca | Lệch két thường tập trung quanh `0`, chỉ ~2%–5% ca có sai lệch đáng kể; `Orders.shift_id` phải thuộc đúng cửa hàng & khung giờ `[opened_at, closed_at]` | **`U1.1`**: Chuẩn hóa generator `CashierShift` ↔ `Orders`, bổ sung rule kiểm tra chéo `shift_id` |
| **B2 — Đối soát Fintech** | Tỷ lệ khớp `MATCHED_CLEAN = 0%` (`32,533` dòng vào Quarantine) do `GenFintechSettlement.py` sinh số tiền/mã đơn ngẫu nhiên không bám `OrderPayment` thật | STP Match Rate **95%–99%** (ngoại lệ chỉ **1%–5%**), có phân bổ phí MDR VN & `TIMING_CUTOFF_LAG` | **`U1.3` + `U5`**: Đồng bộ `GenFintechSettlement` theo `OrderPayment` thật (95% khớp, 5% cấy lỗi 6 mã chuẩn) |
| **B3 — Ngoại lệ Tồn kho** | `SUM(quantity_on_hand) = 202,397,400` đơn vị do lọt các dòng giả lập `999,999` vượt ngưỡng thực tế siêu thị | Tồn kho siêu thị theo SKU/cửa hàng nằm trong dải hợp lý; chặn ngoại lệ bất thường tại DQ Gate | **`U1.2`**: Bổ sung rule **`DQ_INV_03`** (`quantity_on_hand <= 50,000`) và chuẩn hóa dữ liệu tồn kho mẫu |
| **B4 — Loyalty** | 100% giao dịch là `EARN` (kể cả đơn `CANCELLED`), `0%` `REDEEM`; 73/75 khách mua nhiều bị `DQ_CUST_02` cách ly vì 50k đơn dồn vào 75 khách | `EARN` chỉ trên đơn `COMPLETED`, có `REDEEM` (30%–50% thành viên đổi điểm), phân bổ khách hàng thực tế theo Zipf/Pareto | **`U1.4`**: Phân bổ khách hàng tự nhiên + sinh đủ `EARN`/`REDEEM`/`ADJUSTMENT` khớp `loyalty_point_balance` |
| **B5 — Split-Tender** | `0%` đơn hàng nguồn POS có >1 phương thức thanh toán (dù `BuildFactPayment` đã hỗ trợ & có unit test) | 5%–15% hóa đơn giá trị lớn thanh toán chia tách (VD: tiền mặt + MoMo/VietQR) | **`U1.5`**: Sinh 5%–10% đơn Split-Tender thật trên SQL Server POS và kiểm chứng Drill Across trên Superset |
| **B6 — Voucher & Chiết khấu** | Giảm giá phẳng 8% trên đơn giá, bỏ qua `quantity` và luật `PERCENT`/`FIXED_AMOUNT` + `max_discount_amount` của `Voucher` | Phân bổ chiết khấu Voucher đầu đơn xuống từng dòng hàng theo **Largest Remainder Method** | **`U1.6`**: Áp đúng công thức phân bổ Voucher trong generator & đối chiếu toán học 100% |
| **Kỹ thuật Lakehouse** | Chưa có kịch bản demo sống cho Closed-Loop Steward, SCD2 2 phiên bản, Iceberg Time-Travel, Incremental còn ~35 phút, chưa có C360 & Observability Mart trên DAG | Chứng minh sống Closed-Loop, SCD2 lịch sử, Iceberg Time-Travel, Incremental nhanh **≤ 6–8 phút**, Omnichannel C360 & Observability Mart | **`U2`** (Closed-Loop Steward), **`U3`** (SCD2 + Time-Travel), **`U4`** (Tối ưu Incremental ≤ 6–8p), **`U6`** (C360 + Observability Mart) |
