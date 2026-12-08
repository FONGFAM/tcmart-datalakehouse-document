# 1. Business Rules Common — Chuỗi Siêu Thị TC MART

> **Status**: VERIFIED + TARGET UPGRADE SPEC
> **Verified against**: `tcmart_datalakehouse` `main` (`ccd1dbe` — 178/178 tests PASS)
> **Last verified**: 2026-12-09
> **Tài liệu tham chiếu chuẩn ngành**: [`08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md`](./08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md)

Tài liệu này là **bộ luật gốc nghiệp vụ** của dự án TC MART Data Lakehouse, áp dụng cho mọi pipeline ETL/ELT, mô hình dữ liệu Gold và báo cáo BI. Mỗi quy tắc được phân tách rõ giữa trạng thái **`IMPLEMENTED`** (đã cài đặt và kiểm chứng trên `main/ccd1dbe`), **`TARGET_UPGRADE (U1–U6)`** (mục tiêu nâng cấp sắp tới) và **`FUTURE`** (hướng mở rộng Production).

---

## 1.1. Bối Cảnh Hệ Thống Nghiệp Vụ (Business Context)

TC MART là chuỗi bán lẻ siêu thị đa chi nhánh, ghi nhận giao dịch bán lẻ tại quầy (*Point of Sale — POS*) vào cơ sở dữ liệu OLTP nguồn (`retail_pos_db` — 16 bảng CamelCase trên SQL Server 2022) cùng sao kê cổng thanh toán Fintech (VNPay, MoMo).

Dữ liệu được chuẩn hóa qua kiến trúc Medallion (`tcmart-bronze` → Apache Iceberg `tcmart-silver` → ClickHouse `gold.*`) nhằm phục vụ:
1. Phân tích doanh thu, chiết khấu, số lượng bán theo cửa hàng, ngành hàng, sản phẩm, nhà cung cấp và lịch ngày lễ Việt Nam.
2. Kiểm toán chênh lệch tiền mặt ca thu ngân (`FACT_CASHIER_SHIFT`) và đối soát thanh toán điện tử POS ↔ Fintech (`FACT_PAYMENT`).
3. Quản trị tồn kho bán cộng (`FACT_INVENTORY`), cảnh báo thiếu hàng / ngoại lệ tồn kho.
4. Theo dõi tích/tiêu điểm thành viên (`FACT_LOYALTY`) và hợp nhất chân dung khách hàng đa kênh (*Customer 360*).

---

## 1.2. Quy Tắc Toàn Vẹn Giao Dịch Bán Hàng & Thanh Toán (POS Transaction & Split-Tender Rules)

### 1.2.1. Cấu Trúc Giao Dịch & Phân Tách Trạng Thái
- **Đơn hàng hoàn tất (`status = 'COMPLETED'`)** gắn liền với tối thiểu 1 dòng hàng (`OrderDetail`) và tối thiểu 1 giao dịch thanh toán thành công (`OrderPayment.status = 'SUCCESS'`) mới được ghi nhận doanh thu trên `gold.FACT_SALES` (`IMPLEMENTED`).
- **Đơn hủy (`VOIDED` / `CANCELLED`) và đơn trả hàng (`RETURNED`)**: Tách bạch khỏi doanh thu thuần `FACT_SALES` theo Kimball Tip #156 để không làm méo tỷ lệ khuyến mãi và AOV (`IMPLEMENTED` lọc `COMPLETED`; tách `FACT_RETURNS` riêng là `FUTURE`).

### 1.2.2. Quy Tắc Toàn Vẹn Toán Học Bắt Buộc
$$\text{Line Total} = (\text{Quantity} \times \text{Unit Price}) - \text{Discount Amount}$$
$$\text{Order Subtotal} = \sum (\text{Quantity} \times \text{Unit Price}), \quad \text{Order Total Amount} = \sum (\text{Line Total})$$
$$\sum (\text{OrderPayment.tender\_amount\_vnd}) = \text{Order Total Amount}$$
- Sai số làm tròn cho phép tối đa `0.01 VND` trên từng dòng hàng (`DQ_OD_06` — `IMPLEMENTED`). Mọi đơn lệch cân bằng liên bảng được đẩy vào `ORDERS_RECONCILIATION` tại Quarantine (`IMPLEMENTED`).

### 1.2.3. Thanh Toán Đa Phương Thức (Split-Tender) & Nguyên Tắc Cấm Fan-Trap
- **Grain tách biệt (Kimball Tip #135 & #142)**: `FACT_SALES` mang grain *1 dòng sản phẩm trên đơn hàng*; `FACT_PAYMENT` mang grain *1 lần thanh toán của đơn hàng* (mỗi lần thanh toán có `payment_key` duy nhất từ `order_payment_id` — `IMPLEMENTED` trong `BuildFactPayment.py`).
- **Cấm Fan-Trap**: **Tuyệt đối không JOIN trực tiếp `FACT_SALES × FACT_PAYMENT`** theo `order_id` trong truy vấn BI (gây nhân đôi doanh thu và số tiền thanh toán). Mọi báo cáo kết hợp 2 bảng phải dùng **Drill Across** qua các Conformed Dimensions (`DIM_DATE`, `DIM_STORE`, `DIM_CUSTOMER`).
- **Phạm vi dữ liệu nguồn**: Logic `BuildFactPayment.py` đã hỗ trợ và có unit test Split-Tender (`IMPLEMENTED`); việc sinh 5%–10% đơn Split-Tender thật trên nguồn SQL Server thuộc **`TARGET_UPGRADE (U1.5)`**.

---

## 1.3. Quy Tắc Định Giá, SCD Type 2 & Khuyến Mãi (Pricing, SCD2 & Voucher Rules)

### 1.3.1. Chính Sách Giá (`PRICE_BOOK`) & Phân Biệt SCD Type 2
- Một sản phẩm tại một cửa hàng tại một thời điểm có 01 giá bán lẻ hiệu lực (`PRICE_BOOK`); `unit_price` thực tế của giao dịch phải được lưu trực tiếp trên `FACT_SALES` (`IMPLEMENTED`).
- **Chuẩn SCD Type 2**: **KHÔNG dùng SCD Type 2 trên `DIM_PRODUCT` cho biến động giá bán hàng ngày** (tránh phình bảng chiều). SCD Type 2 chỉ theo dõi thuộc tính cấu trúc (`category_name`, `supplier_name`, `status` trên `DIM_PRODUCT`; `store_name`, `city`, `region` trên `DIM_STORE`; `position`, `store_id` trên `DIM_EMPLOYEE`; `loyalty_tier`, `phone`, `email` trên `DIM_CUSTOMER` — `IMPLEMENTED`).
- **Iceberg Time-Travel** là snapshot vật lý dùng cho debug/rollback ngắn hạn và hết hạn theo `expire_snapshots`, **không thay thế SCD Type 2** cho truy vấn lịch sử nghiệp vụ.

### 1.3.2. Phân Bổ Voucher Đầu Đơn (Largest Remainder Method)
- Voucher gồm 2 loại: `PERCENT` (không vượt `max_discount_amount`) và `FIXED_AMOUNT`, áp dụng khi `order_subtotal >= min_order_value`, `status = 'ACTIVE'` và trong hiệu lực `[valid_from, valid_to]`.
- Chiết khấu đầu đơn phải phân bổ tỷ lệ xuống từng dòng hàng theo $\text{voucher\_amt} \times \frac{\text{line\_gross}}{\sum \text{order\_gross}}$, dồn phần dư làm tròn theo **Largest Remainder Method** để tổng chiết khấu dòng khớp 100% chiết khấu đầu đơn (`IMPLEMENTED` trong `ReconcileFintechPayments.allocate_order_discount`; áp dụng chuẩn vào generator POS thuộc **`TARGET_UPGRADE (U1.6)`**).

---

## 1.4. Quy Tắc Khách Hàng (Customer 360) & Điểm Thưởng (Loyalty Rules)

### 1.4.1. Định Danh Khách Hàng & Customer 360
- Khách hàng gồm **Khách vãng lai** (`customer_id IS NULL` → ánh xạ Unknown Member `customer_key = 0`) và **Khách hàng thành viên** (`customer_id` có giá trị — `IMPLEMENTED`).
- Số điện thoại chuẩn hóa 10 chữ số Việt Nam (`0xxxxxxxxx`, hỗ trợ chuyển đổi từ `+84`/`84` E.164) là khóa khớp xác định (*Deterministic Identity Resolution*, 0% dương tính giả) cho `Customer 360` (`IMPLEMENTED` trong `UtilsCleaning.py` & `BuildCustomer360.py`; nối vào DAG tự động thuộc **`TARGET_UPGRADE (U6)`**).

### 1.4.2. Tích/Tiêu Điểm Thưởng (`FACT_LOYALTY`) & Chuẩn Kế Toán ASC 606 / IFRS 15
- **Quy tắc tích điểm**: Chỉ tích điểm (`EARN`) cho đơn hàng `COMPLETED` (không tích điểm cho đơn `CANCELLED`/`VOIDED`), tỷ lệ chuẩn $1.000$ VNĐ = $1$ điểm.
- **Số dư điểm lũy kế**: `points_balance` tính lũy kế theo `(customer_id, created_at, loyalty_history_id)` trên `FACT_LOYALTY` (`IMPLEMENTED` trong `BuildFactLoyalty.py`), cân bằng với:
  $$\text{Current Balance} = \sum \text{EARN} - \sum |\text{REDEEM}| + \sum \text{ADJUSTMENT}$$
- **Chuẩn kế toán ASC 606 / IFRS 15**: Điểm thưởng chưa đổi là **nghĩa vụ doanh thu chưa thực hiện (contract liability)** cần theo dõi cùng tỷ lệ không đổi điểm (*breakage*). Bổ sung phân bổ khách hàng thực tế và giao dịch `REDEEM`/`ADJUSTMENT` trên nguồn mẫu thuộc **`TARGET_UPGRADE (U1.4)`**.

---

## 1.5. Quy Tắc Quản Lý Tồn Kho Bán Cộng (Semi-Additive Inventory Rules)

- Mỗi bản ghi `FACT_INVENTORY` là ảnh chụp định kỳ (*Periodic Snapshot*) theo `(date_key, store_key, product_key)` với các số đo `quantity_on_hand`, `quantity_reserved`, `reorder_point` (`IMPLEMENTED`).
- **Quy tắc Semi-Additive (Kimball Tip #166)**: `quantity_on_hand` chỉ được phép cộng dồn theo cửa hàng và sản phẩm; **tuyệt đối không cộng dồn theo chiều thời gian (`DIM_DATE`)** — báo cáo nhiều ngày phải dùng giá trị ngày mới nhất hoặc `AVG`.
- **Kiểm soát ngoại lệ & Stock-Out Risk**:
  - Chặn tồn kho âm (`quantity_on_hand >= 0`, `DQ_INV_01` & `DQ_INV_02` — `IMPLEMENTED`).
  - Bổ sung ngưỡng chặn tồn kho phi thực tế **`DQ_INV_03`: `quantity_on_hand <= 50,000`** (ngăn giá trị giả lập `999,999` làm méo tổng tồn kho) thuộc **`TARGET_UPGRADE (U1.2)`**.
  - Cảnh báo **Stock-Out Risk** khi `quantity_on_hand <= reorder_point` (mục tiêu ngành siêu thị: Stock-Out < 3%).

---

## 1.6. Quy Tắc Kiểm Toán Ca Thu Ngân (Cashier Shift Audit Rules)

- **Nguyên tắc vận hành chuẩn**: `Opening Float` cố định, **Blind Close** (thu ngân không thấy số tiền lý thuyết trước khi nhập `closing_cash`), **1 thu ngân = 1 két**.
- **Công thức kiểm toán (13 cột `gold.FACT_CASHIER_SHIFT` — `IMPLEMENTED`)**:
  $$\text{cash\_sales\_gross} = \sum \text{OrderPayment.tender\_amount\_vnd} \quad (\text{method}=\text{CASH}, \text{pay\_status}=\text{SUCCESS}, \text{order\_status}=\text{COMPLETED})$$
  $$\text{expected\_cash} = \text{opening\_cash} + \text{cash\_sales\_gross}, \quad \text{variance\_amount} = \text{closing\_cash} - \text{expected\_cash}$$
- **Phân loại nhãn kiểm toán `audit_status` (`IMPLEMENTED`)**:
  - `variance_amount < -500,000 VND` → **`RISK_HIGH_SHORTAGE`** (thiếu hụt trọng yếu, ưu tiên kiểm toán).
  - `-500,000 VND <= variance_amount < 0` → **`SHORTAGE`** (thiếu hụt nhỏ / trung bình; theo dõi cộng dồn 30 ngày).
  - `variance_amount = 0` → **`BALANCED`**.
  - `variance_amount > 0` → **`SURPLUS`** (dôi dư).
- **Ràng buộc liên kết ca (`TARGET_UPGRADE U1.1`)**: `Orders.shift_id` phải thuộc đúng `store_id` và có `order_date` nằm trong khung giờ `[opened_at, closed_at]` của ca.
- **Cảnh báo Balanced-Drawer Fraud (`FUTURE`)**: Theo chuẩn ngành, >60% gian lận nội bộ xảy ra khi két cân bằng (`variance = 0`) thông qua hủy đơn sau thu tiền (*post-void*), giảm giá trái phép hoặc mở két không bán (*No-Sale*) — cần theo dõi kết hợp tỷ lệ `VOIDED` theo thu ngân.

---

## 1.7. Quy Tắc Đối Soát Thanh Toán Điện Tử (Fintech Reconciliation Rules)

- **Lọc bỏ tiền mặt (`IMPLEMENTED`)**: Đối soát POS ↔ Sao kê Fintech (`ReconcileFintechPayments.py`) **bắt buộc loại bỏ 100% giao dịch `CASH`** qua `PAYMENT_METHOD.method_code` — tuyệt đối không gắn `CASH` thành `MISSING_IN_GATEWAY`.
- **Biểu phí MDR Việt Nam & Chu kỳ T+1**: VietQR/NAPAS `0,5%–1,1%`, Ví điện tử (MoMo/VNPay-QR/ZaloPay) `1,5%–2,5%`, Thẻ nội địa `1,5%–2,6%`, Thẻ quốc tế `2,5%–3,9%`, chu kỳ quyết toán phổ biến T+1.
- **6 mã ngoại lệ chuẩn**: `AMOUNT_MISMATCH`, `MISSING_IN_GATEWAY`, `MISSING_IN_POS`, `STATUS_CONFLICT` (`IMPLEMENTED`); mở rộng `FEE_MDR_VARIANCE` và `TIMING_CUTOFF_LAG` (`PENDING_SETTLEMENT` T+0..T+3) cùng mục tiêu STP Match Rate **95%–99%** thuộc **`TARGET_UPGRADE (U1.3, U5)`**.

---

## 1.8. Tiêu Chuẩn Chất Lượng Dữ Liệu, Quarantine Closed-Loop, Data Steward & Data Observability

1. **Bronze Commit Safety (`IMPLEMENTED`)**: Tầng Silver chỉ đọc các lô Bronze có tệp dấu commit `_BATCH_COMMITTED`.
2. **Toàn vẹn khóa ngoại & Unknown Member = `0` (`IMPLEMENTED`)**:
   - Mọi bảng Dimension đều có bản ghi mặc định **Unknown Member với Surrogate Key = `0`** (KHÔNG dùng `-1`).
   - Khóa ngoại `NULL` hợp lệ (như khách vãng lai, đơn không dùng voucher) được ánh xạ về `0`.
   - Khóa ngoại khác `NULL` nhưng thiếu trong Dimension sẽ ném `ValueError` (fail-fast, không bịa Surrogate Key); ngoại lệ duy nhất có kiểm soát theo chuẩn Kimball là **Quarantined Dimension Member** cho `DIM_CUSTOMER` (`allowed_missing_bks` ánh xạ có chủ đích sang `customer_key = 0` kèm cảnh báo để không mất doanh thu Fact).
3. **Quarantine Closed-Loop & Java 17 Spring Boot Data Steward (`IMPLEMENTED`)**:
   - Vòng đời trạng thái chuẩn trên Iceberg `quarantine_records`: `OPEN` → `EDITED_PENDING_RECHECK` → `RESOLVED` (khi tái kiểm định đạt chuẩn); tự động chuyển `EXPIRED` (quá 30 ngày chưa xử lý) và `OUTDATED` (khi Silver có phiên bản nguồn hợp lệ mới) qua `MaintainQuarantineLifecycle.py`.
   - Data Steward UI viết bằng **Java 17 Spring Boot**, bảo vệ bằng **Spring Security HTTP Basic** (`401` khi chưa xác thực, `/health` công khai), phân trang & KPI server-side (cache 30s).
   - Mọi thao tác (`edit`, `Phê duyệt ngoại lệ` / `ignore`, `reject`) bắt buộc nhập `reason` và ghi lịch sử bất biến append-only `steward_decisions/<sha256>/<epoch_ms>.json` kèm `decided_by` & `decided_at`. Thao tác `ignore` không tự ý đưa bản ghi vi phạm vào Silver.
4. **5 Trụ cột Data Observability (`TARGET_UPGRADE U6`)**: Freshness, Volume, Schema, Distribution, Lineage — mục tiêu Gold Tier-1: **DQ Pass Rate > 98%–99%**, **SLA Compliance > 95%**.

---

## 1.9. Bảng Mapping Business Rule ↔ Implementation ↔ Test ↔ Status (`main/ccd1dbe` — 178/178 tests)

| Nhóm Quy Tắc Nghiệp Vụ | Mã nguồn thực thi (`tcmart_datalakehouse`) | Bộ kiểm thử xác thực | Trạng thái |
|---|---|---|---|
| Bronze commit marker `_BATCH_COMMITTED` | `PosContract.py`, `ExtractPosToRaw.py`, `ExtractPosIncremental.py`, `CleanseAndValidateData.py` | `test_bronze_commit_marker.py` | **`IMPLEMENTED`** |
| Làm sạch tên chi nhánh (`TC Mart Quận 1`), SĐT VN 10 số, không silent cap điểm | `UtilsCleaning.py`, `config_data_quality.yml` | `test_phase2_cleaning_dq_quarantine.py`, `test_phone_normalization.py` | **`IMPLEMENTED`** |
| Cân bằng dòng hàng (`DQ_OD_06`) & liên bảng `ORDERS_RECONCILIATION` | `CleanseAndValidateData.py`, `BuildFactSales.py` | `TestPosPipeline.py`, `TestGoldPipeline.py` | **`IMPLEMENTED`** |
| SCD Type 2 Point-in-Time Lookup, Unknown Member = `0`, Quarantined Dim Member | `BuildDimensions.py`, `UtilsSpark.py`, `QuarantineStore.py` | `TestGoldPipeline.py`, `test_phase4_5_regressions.py` | **`IMPLEMENTED`** |
| `FACT_SALES`, `FACT_PAYMENT` (Single Source `ORDER_PAYMENT`), `FACT_LOYALTY`, `FACT_INVENTORY` | `BuildFact*.py`, `GoldPublish.py` (Atomic `EXCHANGE TABLES`) | `TestGoldPipeline.py`, `TestGoldLive.py` (5/5), Run A == Run B v2 | **`IMPLEMENTED`** |
| Kiểm toán ca thu ngân 13 cột (`expected_cash`, `audit_status`, `RISK_HIGH_SHORTAGE`) | `BuildFactCashierShift.py`, `AuditCashVariance.py` | `TestGoldPipeline.py`, `scripts/verify_reconciliation.sql` | **`IMPLEMENTED`** |
| Đối soát Fintech loại bỏ `CASH` (`0` CASH gắn `MISSING_IN_GATEWAY`) | `ExtractFintechSettlement.py`, `ReconcileFintechPayments.py` | `test_reconciliation_logic.py`, `test_phase4_5_regressions.py`, E2E DAG | **`IMPLEMENTED`** |
| Vòng đời Quarantine (`EXPIRED` 30d / `OUTDATED`) + Java Steward HTTP Basic & Server-Side Pagination | `MaintainQuarantineLifecycle.py`, `QuarantineStore.py`, `src/steward_app_java/` | `test_quarantine_lifecycle_job.py`, `TestIcebergLive.py`, `TestStewardLive.py`, `mvn verify` (25/25) | **`IMPLEMENTED`** |
| Chuẩn hóa dữ liệu mẫu thực tế (`U1.1`–`U1.6`): `shift_id`, `DQ_INV_03 <= 50k`, Fintech STP 95%, Loyalty `REDEEM`, Split-Tender POS, Voucher LRM | Generator + DQ config (`02_nap_du_lieu_mau_pos.sql`, `GenFintechSettlement.py`, `config_data_quality.yml`) | Chưa triển khai — theo Gap Analysis B1–B6 | **`TARGET_UPGRADE (U1)`** |
| Kịch bản chứng minh sống: Closed-Loop Steward (`U2`), SCD2 2 phiên bản + Iceberg Time-Travel (`U3`), tối ưu Incremental ≤ 6–8p (`U4`), Fintech MDR/T+1 (`U5`), C360 & Observability Mart (`U6`) | Pipeline & BI Superset mở rộng | Chưa triển khai — lộ trình nâng cấp U2–U6 | **`TARGET_UPGRADE (U2–U6)`** |
| `FACT_RETURNS` riêng, Balanced-Drawer Fraud, FX USD/EUR qua Open Exchange Rates API thật, Hybrid Probabilistic C360, Multi-node Cloud | Kiến trúc mục tiêu dài hạn | Chưa triển khai | **`FUTURE`** |
