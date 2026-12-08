# Phân Tích Nghiệp Vụ Chi Tiết — Hệ Thống Bán Lẻ Đa Kênh & Data Lakehouse TC MART

> **Mã tài liệu**: `DOC-BA-09`
> **Trạng thái**: VERIFIED BASELINE + TARGET UPGRADE SPEC
> **Đối chiếu mã nguồn**: `tcmart_datalakehouse` `main` (`ccd1dbe` — **178/178 tests PASS**)
> **Ngày cập nhật**: 2026-12-09
> **Tài liệu liên kết**: [`02_business_rules_common.md`](./02_business_rules_common.md) | [`08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md`](./08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md) | [`10_dac_ta_usecase_he_thong_lakehouse.md`](./10_dac_ta_usecase_he_thong_lakehouse.md)

---

## 1. Tổng Quan Nghiệp Vụ, Bối Cảnh & Phạm Vi Dự Án

### 1.1. Bối cảnh chuỗi siêu thị TC MART trong thị trường bán lẻ Việt Nam (2024–2025)
Trong ngành bán lẻ siêu thị hiện đại, **biên lợi nhuận gộp** trung bình đạt **25%–30%** nhưng **biên lợi nhuận ròng chỉ ở mức 1,6%–2,1%** (FMI). Trong khi đó, **tỷ lệ thất thoát (shrinkage)** tại siêu thị dao động từ **1,5%–3,9%** (NRF ghi nhận cơ cấu thất thoát gồm 36% trộm cắp bên ngoài, 29% gian lận nội bộ, 27% lỗi quy trình/quản trị, 8% không rõ nguyên nhân). Điều này đồng nghĩa chỉ cần thất thoát 1%–2% doanh thu hoặc sai lệch đối soát thanh toán sẽ xóa sổ toàn bộ lợi nhuận ròng của chuỗi siêu thị.

Tại thị trường Việt Nam giai đoạn 2024–2025 (số liệu SBV/NAPAS và báo cáo các chuỗi quy mô lớn như WinCommerce > 39 nghìn tỷ VND, Bách Hóa Xanh > 41 nghìn tỷ VND):
- Giao dịch không tiền mặt tăng **+56% YoY** (2024), giá trị thanh toán qua mã QR tăng **+124,1% YoY** (2025), rút tiền ATM giảm 16%–29%.
- Tuy nhiên, **70%–80%** điểm bán mới tại khu vực tỉnh/nông thôn vẫn mang tỷ trọng tiền mặt cao. Chuỗi siêu thị TC MART do đó chịu **áp lực vận hành kép**: vừa phải kiểm soát chặt két tiền mặt từng ca thu ngân, vừa phải đối soát tự động đa kênh thanh toán điện tử (VietQR/NAPAS, MoMo, VNPay, Visa/MasterCard) với biểu phí MDR và chu kỳ quyết toán T+1.

### 1.2. Phạm vi hệ thống (`In-Scope` vs `Out-of-Scope`) theo 3 mức trung thực

| Phân loại | Hạng mục nghiệp vụ & kỹ thuật | Trạng thái |
|---|---|---|
| **In-Scope (Đã kiểm chứng E2E)** | Nguồn SQL Server 2022 (16 bảng POS CamelCase), MinIO Bronze (`_BATCH_COMMITTED`), Apache Iceberg Silver + DQ Gate (`config_data_quality.yml`), 12 bảng Gold ClickHouse (7 DIM SCD2 + `DIM_DATE` 60 ngày lễ VN + 5 FACT), lũy đẳng 2 run liên tiếp (`Run A == Run B v2`), đối soát Fintech loại bỏ `CASH`, vòng đời Quarantine (`EXPIRED` 30 ngày / `OUTDATED`), Java 17 Spring Boot Data Steward (HTTP Basic, append-only audit trail, phân trang server-side), Apache Superset 4 dashboard (21 charts, auto-import) | **`IMPLEMENTED`** (`main/ccd1dbe`, 178/178 tests) |
| **In-Scope (Nâng cấp giai đoạn tới)** | Chuẩn hóa tập dữ liệu mẫu thực tế (`U1.1`–`U1.6`: `shift_id` khớp cửa hàng & giờ ca, `DQ_INV_03 <= 50.000`, Fintech STP 95%, Loyalty `REDEEM`, Split-Tender POS, phân bổ Voucher Largest Remainder), kịch bản demo sống Closed-Loop Steward (`U2`), SCD2 2 phiên bản + Iceberg Time-Travel (`U3`), tối ưu Incremental ≤ 6–8 phút (`U4`), Fintech MDR & `TIMING_CUTOFF_LAG` (`U5`), nối Customer 360 & Data Observability Mart vào DAG (`U6`) | **`TARGET_UPGRADE (U1–U6)`** |
| **Out-of-Scope (Hướng mở rộng Production)** | Oracle WMS, PostgreSQL CRM, MongoDB production, XML e-Invoice Thông tư 32/2025, Kafka/Debezium CDC streaming, `FACT_RETURNS` riêng, phát hiện Balanced-Drawer Fraud nâng cao, FX USD/EUR qua Open Exchange Rates API thật, Hybrid Probabilistic C360, ML Prophet (`FACT_FORECAST`), cụm Cloud đa nút | **`FUTURE`** |

### 1.3. Danh mục Tác nhân & Ma trận Phân quyền Dữ liệu

| Mã vai trò | Tên vai trò | Bronze (`tcmart-bronze`) | Silver (`tcmart-silver`) | Quarantine & Steward (`:8000`) | Gold (`gold.*`) | BI Superset (`:8088`) | Airflow (`:8080`) |
|---|---|---|---|---|---|---|---|
| **`ROLE-DE`** | Kỹ sư Dữ liệu (*Data Engineer*) | Đọc / Ghi (qua job) | Đọc / Ghi (qua job) | Đọc / Cấu hình DQ | Đọc / Xuất bản Atomic | Quản trị Dataset | Toàn quyền (Trigger, Pause, Debug) |
| **`ROLE-DS`** | Chuyên viên Quản trị Dữ liệu (*Data Steward*) | Không truy cập trực tiếp | Không ghi trực tiếp | **Đọc, Sửa (`edit`), Phê duyệt ngoại lệ (`ignore`), Từ chối (`reject`)** qua HTTP Basic | Chỉ đọc đối chiếu | Xem Dashboard Đối soát | Chỉ xem trạng thái chạy |
| **`ROLE-DA`** | Chuyên viên Phân tích (*Data Analyst*) | Không | Đọc (khi cần RCA) | Chỉ xem tổng hợp | **Chỉ đọc (`SELECT`)** | **Tạo/Xem Chart & Dashboard** | Không |
| **`ROLE-MGR`** | Quản lý Cửa hàng / Kế toán Kiểm toán | Không | Không | Xem báo cáo ngoại lệ | Chỉ đọc qua BI | **Xem Dashboard Doanh thu, Sản phẩm, Đối soát** | Không |
| **`ROLE-SYS`** | Tác nhân Hệ thống (*Airflow / Spark Batch*) | Ghi lô + `_BATCH_COMMITTED` | `MERGE INTO` Iceberg | Ghi `OPEN`, cập nhật `RESOLVED`/`EXPIRED`/`OUTDATED` | Atomic Staging + `EXCHANGE TABLES` | Auto-import dashboard khi khởi tạo | Tự vận hành theo lịch `@daily` |

---

## 2. Phân Tích Chuyên Sâu 6 Miền Nghiệp Vụ Cốt Lõi

### 2.1. Miền 1 — Bán lẻ tại quầy (POS), Định giá, Khuyến mãi Voucher & Split-Tender
- **Mục tiêu kinh doanh**: Ghi nhận chính xác doanh thu gộp, chiết khấu phân bổ từng mặt hàng và doanh thu thuần thực thu theo chi nhánh, sản phẩm, nhà cung cấp và khung thời gian lễ/tết mà không bị nhân đôi số liệu khi một hóa đơn thanh toán nhiều phương thức.
- **Luồng vận hành thực tế**:
```mermaid
flowchart LR
    A["Quét SKU / Barcode tại POS"] --> B["Áp giá hiệu lực (PriceBook)"]
    B --> C["Áp Voucher đầu đơn & phân bổ LRM"]
    C --> D["Thanh toán 1 hoặc nhiều phương thức (OrderPayment)"]
    D --> E{"Trạng thái đơn & thanh toán"}
    E -- "COMPLETED + SUCCESS" --> F["Nạp FACT_SALES (grain dòng hàng)"]
    E -- "Mọi trạng thái thanh toán" --> G["Nạp FACT_PAYMENT (grain lần thanh toán)"]
    E -- "CANCELLED / VOIDED / RETURNED" --> H["Loại khỏi doanh thu thuần FACT_SALES"]
```
- **Rủi ro nghiệp vụ & Điểm gãy dữ liệu**:
  1. **Fan-Trap**: JOIN trực tiếp `FACT_SALES × FACT_PAYMENT` theo `order_id` sẽ nhân bản doanh thu theo số lần thanh toán.
  2. **Lệch toán học dòng hàng**: Chiết khấu dòng vượt thành tiền hoặc tổng dòng không khớp `Orders.total_amount`.
  3. **Sai lệch làm tròn Voucher**: Phân bổ voucher toàn đơn xuống từng dòng hàng nếu không dùng *Largest Remainder Method* sẽ gây lệch vài đồng so với tổng hóa đơn.
- **Giải pháp Lakehouse**: Tách rạch ròi `FACT_SALES` (grain dòng hàng) và `FACT_PAYMENT` (grain lần thanh toán), báo cáo liên bảng dùng **Drill Across** qua Conformed Dimensions (`IMPLEMENTED`); kiểm định `DQ_OD_06` & `ORDERS_RECONCILIATION` chặn lệch toán học (`IMPLEMENTED`); nâng cấp generator POS có Split-Tender và phân bổ Voucher LRM (`TARGET_UPGRADE U1.5, U1.6`).

### 2.2. Miền 2 — Quản trị Ca thu ngân, Két tiền mặt & Chống gian lận nội bộ
- **Mục tiêu kinh doanh**: Tự động đối chiếu số tiền mặt lý thuyết phải có trong két với số tiền kiểm đếm thực tế cuối ca, phát hiện sớm thiếu hụt trọng yếu (`RISK_HIGH_SHORTAGE`) và ngăn gian lận nội bộ.
- **Luồng vận hành thực tế**:
```mermaid
flowchart LR
    A["Mở ca: Nhận Opening Float cố định (1 thu ngân = 1 két)"] --> B["Thu tiền mặt các đơn COMPLETED + CASH + SUCCESS"]
    B --> C["Đóng ca: Nhập Closing Cash (Blind Close)"]
    C --> D["Spark tính expected_cash = opening_cash + cash_sales_gross"]
    D --> E["variance_amount = closing_cash - expected_cash"]
    E --> F{"Phân loại audit_status"}
    F -- "< -500.000 VND" --> G["RISK_HIGH_SHORTAGE"]
    F -- "-500.000 đến < 0" --> H["SHORTAGE"]
    F -- "= 0" --> I["BALANCED"]
    F -- "> 0" --> J["SURPLUS"]
```
- **Rủi ro nghiệp vụ & Điểm gãy dữ liệu**:
  1. Đơn hàng gắn sai `shift_id` (khác `store_id` hoặc ngoài khung `[opened_at, closed_at]`) làm sai lệch `cash_sales_gross` (Gap **B1** hiện tại).
  2. **Balanced-Drawer Fraud**: >60% gian lận nội bộ xảy ra khi `variance_amount = 0` qua hủy đơn sau thu tiền (*post-void*), giảm giá trái phép hoặc mở két *No-Sale*.
- **Giải pháp Lakehouse**: Bảng `FACT_CASHIER_SHIFT` 13 cột lưu đủ `cash_sales_gross`, `expected_cash`, `variance_amount`, `audit_status` (`IMPLEMENTED`); chuẩn hóa ràng buộc `Orders.shift_id` (`TARGET_UPGRADE U1.1`); theo dõi chỉ số *post-void* theo thu ngân (`FUTURE`).

### 2.3. Miền 3 — Đối soát chéo Thanh toán Điện tử POS vs Fintech
- **Mục tiêu kinh doanh**: Đảm bảo 100% doanh thu qua cổng điện tử (VietQR/NAPAS, MoMo, VNPay, Visa/MasterCard) được đối tác quyết toán đầy đủ theo chu kỳ T+1 và đúng biểu phí MDR (0,5%–3,9%, cấm thu phụ phí khách hàng).
- **Luồng vận hành thực tế**:
```mermaid
flowchart LR
    A["POS Silver ORDER_PAYMENT"] --> B["Lọc bỏ 100% CASH qua PAYMENT_METHOD.method_code"]
    C["Sao kê CSV đối tác (VNPay / MoMo) tại Bronze"] --> D["Kiểm tra Header & MD5 Checksum"]
    B & D --> E["Full Outer Join đối soát (ReconcileFintechPayments)"]
    E -- "Khớp mã đơn & số tiền" --> F["MATCHED_CLEAN → Silver payment_reconciliation"]
    E -- "Lệch tiền / Thiếu cổng / Thiếu POS / Lệch trạng thái" --> G["Quarantine FINTECH_RECONCILIATION.jsonl (OPEN)"]
```
- **Rủi ro nghiệp vụ & Điểm gãy dữ liệu**:
  1. Không lọc `CASH` trước khi đối soát sẽ tạo hàng chục nghìn cảnh báo giả `MISSING_IN_GATEWAY` (đã khắc phục triệt để — `0` giao dịch `CASH` trong Quarantine, `IMPLEMENTED`).
  2. Giao dịch sát giờ cut-off cuối ngày dễ bị đánh nhầm thiếu cổng nếu chưa có cửa sổ treo `PENDING_SETTLEMENT` T+0..T+3 (`TARGET_UPGRADE U5`).
  3. Dữ liệu sao kê giả lập chưa bám `OrderPayment` thật khiến tỷ lệ khớp `MATCHED_CLEAN = 0%` thay vì chuẩn STP **95%–99%** (Gap **B2** → `TARGET_UPGRADE U1.3`).
- **Giải pháp Lakehouse**: Tách nguồn `FACT_PAYMENT` luôn đọc từ `ORDER_PAYMENT` (Single Source of Truth, không bị ảnh hưởng khi `payment_reconciliation` rỗng — `IMPLEMENTED`); nâng cấp đối soát đủ 6 mã ngoại lệ gồm `FEE_MDR_VARIANCE` & `TIMING_CUTOFF_LAG` (`TARGET_UPGRADE U5`).

### 2.4. Miền 4 — Quản trị Tồn kho & Chuỗi cung ứng cửa hàng
- **Mục tiêu kinh doanh**: Theo dõi tồn kho khả dụng (`quantity_on_hand - quantity_reserved`), kiểm soát tỷ lệ hết hàng (*Stock-Out Rate* chuẩn FMI ~5,8%, mục tiêu < 3%) và phát hiện tồn kho âm hoặc tồn kho ảo bất thường.
- **Luồng vận hành thực tế**:
```mermaid
flowchart LR
    A["Snapshot Inventory theo (store_id, product_id)"] --> B["DQ Gate: quantity_on_hand >= 0 (DQ_INV_01/02) & <= 50.000 (DQ_INV_03)"]
    B -- "Vi phạm" --> C["Quarantine INVENTORY.jsonl"]
    B -- "Đạt chuẩn" --> D["Silver Iceberg INVENTORY"]
    D --> E["Gold FACT_INVENTORY (Periodic Snapshot Semi-Additive)"]
    E --> F["Cảnh báo Stock-Out khi quantity_on_hand <= reorder_point"]
```
- **Rủi ro nghiệp vụ & Điểm gãy dữ liệu**:
  1. Cộng dồn tồn kho theo chiều thời gian (`SUM` qua nhiều ngày) làm thổi phồng số liệu gấp nhiều lần.
  2. Giá trị giả lập `999,999` lọt qua DQ tạo tổng tồn kho ảo 202 triệu đơn vị (Gap **B3** → bổ sung `DQ_INV_03 <= 50,000`, `TARGET_UPGRADE U1.2`).
- **Giải pháp Lakehouse**: Lưu ảnh chụp định kỳ theo `(date_key, store_key, product_key)` (`IMPLEMENTED`), áp quy tắc semi-additive trên BI và bổ sung `DQ_INV_03` (`TARGET_UPGRADE U1.2`).

### 2.5. Miền 5 — Khách hàng thành viên, Loyalty & Hợp nhất Đa kênh Customer 360
- **Mục tiêu kinh doanh**: Định danh nhất quán khách hàng giữa POS tại quầy và kênh trực tuyến, đo lường chính xác điểm tích/tiêu và công nợ điểm thưởng theo chuẩn kế toán ASC 606 / IFRS 15.
- **Luồng vận hành thực tế**:
```mermaid
flowchart LR
    A["Khách POS (Customers + LoyaltyPointHistory)"] --> B["Chuẩn hóa SĐT 10 số VN (0xxxxxxxxx)"]
    C["Đơn hàng Online (JSONL Events)"] --> B
    B --> D["Deterministic Identity Resolution (0% dương tính giả)"]
    D --> E["DIM_CUSTOMER (SCD Type 2) & FACT_LOYALTY (points_balance lũy kế)"]
    D --> F["Customer 360 (is_omnichannel_customer, total_clv hồi cứu)"]
```
- **Rủi ro nghiệp vụ & Điểm gãy dữ liệu**:
  1. Tích điểm `EARN` cho cả đơn `CANCELLED` và không có `REDEEM` làm sai lệch công nợ điểm thưởng (Gap **B4** → `TARGET_UPGRADE U1.4`).
  2. Khách hàng vi phạm `DQ_CUST_02` bị cách ly khỏi `DIM_CUSTOMER` có thể làm gãy lookup ở `FACT_SALES`/`FACT_PAYMENT`/`FACT_LOYALTY` nếu không xử lý Quarantined Dimension Member (`IMPLEMENTED` ánh xạ có kiểm soát về `customer_key = 0`).
- **Giải pháp Lakehouse**: `BuildFactLoyalty.py` tính `points_balance` lũy kế độc lập từng khách (`IMPLEMENTED`); `BuildCustomer360.py` khớp xác định qua SĐT (`IMPLEMENTED` độc lập, nối DAG ở `TARGET_UPGRADE U6`); Hybrid Probabilistic Matching >85% định vị ở `FUTURE`.

### 2.6. Miền 6 — Quản trị Chất lượng Dữ liệu (DQ Gate), Quarantine, Data Steward Closed-Loop & Data Observability
- **Mục tiêu kinh doanh**: Ngăn dữ liệu bẩn đi vào tầng phân tích Gold nhưng không làm mất dấu vết kiểm toán; cho phép chuyên viên Data Steward xử lý khép kín có lý do giải trình và giám sát sức khỏe đường ống qua 5 trụ cột Observability.
- **Sơ đồ vòng đời bản ghi Quarantine (`stateDiagram-v2`)**:
```mermaid
stateDiagram-v2
    [*] --> OPEN : "Vi phạm DQ Gate / Sai lệch đối soát"
    OPEN --> EDITED_PENDING_RECHECK : "Steward sửa JSON (edit + reason bắt buộc)"
    OPEN --> APPROVED_WITH_EXCEPTION : "Steward Phê duyệt ngoại lệ (ignore + reason)"
    OPEN --> REJECTED : "Steward Từ chối bản ghi rác (reject + reason)"
    OPEN --> EXPIRED : "MaintainQuarantineLifecycle quá SLA 30 ngày"
    OPEN --> OUTDATED : "MaintainQuarantineLifecycle: Silver có bản hợp lệ mới"
    EDITED_PENDING_RECHECK --> RESOLVED : "Tái kiểm định Spark đạt 100% DQ → MERGE Silver"
    EDITED_PENDING_RECHECK --> OPEN : "Tái kiểm định Spark thất bại"
    APPROVED_WITH_EXCEPTION --> [*] : "Lưu audit trail, KHÔNG nạp vào Silver"
    REJECTED --> [*] : "Đóng hồ sơ vĩnh viễn"
    EXPIRED --> [*] : "Hết hạn SLA 30 ngày"
    OUTDATED --> [*] : "Bị thay thế bởi bản ghi mới"
    RESOLVED --> [*] : "Hoàn tất vòng lặp Closed-Loop"
```
- **Giải pháp Lakehouse**: Sổ cái Iceberg `quarantine_records` + JSONL nguyên tử + Java 17 Spring Boot Steward UI (HTTP Basic, append-only `steward_decisions/<sha256>/<epoch_ms>.json`, phân trang server-side 20 dòng/trang) + `MaintainQuarantineLifecycle.py` (`IMPLEMENTED`); demo Closed-Loop sống (`TARGET_UPGRADE U2`) & Data Observability Mart 5 trụ cột mục tiêu DQ Pass Rate ≥ 98%, SLA ≥ 95% (`TARGET_UPGRADE U6`).

---

## 3. Từ Điển Quy Tắc Nghiệp Vụ Chuẩn Hóa (`BR-...`)

| Mã BR | Nội dung & Công thức / Ngưỡng | Áp dụng cho FUNC / UC | Hành động / Mã lỗi khi vi phạm | Trạng thái |
|---|---|---|---|---|
| `BR-POS-001` | Chỉ đơn `Orders.status = 'COMPLETED'` có thanh toán `OrderPayment.status = 'SUCCESS'` mới tính doanh thu `FACT_SALES` | `FUNC-TCM-004` / `UC-006` | Lọc loại khỏi `FACT_SALES` (vẫn giữ ở `FACT_PAYMENT`) | `IMPLEMENTED` |
| `BR-POS-002` | Cân bằng dòng hàng: `\|quantity * unit_price - discount_amount - line_total\| <= 0.01`, `quantity > 0`, `net_amount >= 0` | `FUNC-TCM-002`, `004` / `UC-003`, `006` | Cách ly `DQ_OD_01..06` vào `ORDER_DETAIL.jsonl`; từ chối publish Gold nếu lọt | `IMPLEMENTED` |
| `BR-POS-003` | Cân bằng liên bảng: `SUM(OrderDetail.line_total)` phải khớp `Orders.total_amount` | `FUNC-TCM-002` / `UC-003` | Cách ly vào `ORDERS_RECONCILIATION.jsonl` | `IMPLEMENTED` |
| `BR-POS-004` | Cấm Fan-Trap: không JOIN trực tiếp `FACT_SALES × FACT_PAYMENT`; dùng Drill Across qua Conformed Dimensions | `FUNC-TCM-007` / `UC-015` | Bắt buộc tách dataset/truy vấn độc lập trên Superset | `IMPLEMENTED` |
| `BR-POS-005` | Phân bổ Voucher đầu đơn (`PERCENT` trần `max_discount_amount`, `FIXED_AMOUNT`) theo *Largest Remainder Method* & hỗ trợ Split-Tender | `FUNC-TCM-001`, `004` / `UC-001`, `006` | Chuẩn hóa trên generator POS & kiểm chứng 5–10% đơn Split-Tender | `TARGET_UPGRADE (U1.5, U1.6)` |
| `BR-SHIFT-001` | `cash_sales_gross = SUM(tender_amount_vnd)` chỉ tính `CASH` + `SUCCESS` + đơn `COMPLETED` thuộc ca | `FUNC-TCM-004` / `UC-007` | Loại bỏ giao dịch thẻ/ví/thất bại/đơn hủy khỏi doanh số tiền mặt ca | `IMPLEMENTED` |
| `BR-SHIFT-002` | `expected_cash = opening_cash + cash_sales_gross`; `variance_amount = closing_cash - expected_cash` | `FUNC-TCM-004` / `UC-007` | Ghi đầy đủ 13 cột vào `gold.FACT_CASHIER_SHIFT` | `IMPLEMENTED` |
| `BR-SHIFT-003` | Phân loại `audit_status`: `< -500.000` → `RISK_HIGH_SHORTAGE`; `[-500.000, 0)` → `SHORTAGE`; `= 0` → `BALANCED`; `> 0` → `SURPLUS` | `FUNC-TCM-004` / `UC-007` | Gắn nhãn cảnh báo trên `FACT_CASHIER_SHIFT` & Dashboard Đối soát | `IMPLEMENTED` |
| `BR-SHIFT-004` | `Orders.shift_id` phải khớp `store_id` và `order_date ∈ [opened_at, closed_at]`; quy tắc Blind Close & 1 thu ngân = 1 két | `FUNC-TCM-002` / `UC-003` | Chặn `DQ_SHIFT_01/02` (`closed_at >= opened_at`); chuẩn hóa generator `shift_id` | `TARGET_UPGRADE (U1.1)` |
| `BR-FIN-001` | Loại bỏ 100% giao dịch `CASH` trước khi đối soát Fintech thông qua `PAYMENT_METHOD.method_code` | `FUNC-TCM-003` / `UC-005` | Ném `ValueError` nếu thiếu `method_code`; `0` dòng `CASH` bị gắn `MISSING_IN_GATEWAY` | `IMPLEMENTED` |
| `BR-FIN-002` | Kiểm tra toàn vẹn kỹ thuật file sao kê CSV: đủ 11 cột header & khớp MD5 Checksum từng dòng | `FUNC-TCM-003` / `UC-005` | Từ chối nạp file sai header/checksum; giữ file gốc để điều tra | `IMPLEMENTED` |
| `BR-FIN-003` | `FACT_PAYMENT` luôn đọc từ `tcmart_catalog.default.ORDER_PAYMENT` (Single Source of Truth) | `FUNC-TCM-004` / `UC-006` | Tuyệt đối không thay thế bằng bảng `payment_reconciliation` | `IMPLEMENTED` |
| `BR-FIN-004` | Đủ 6 mã ngoại lệ đối soát (thêm `FEE_MDR_VARIANCE` theo biểu phí VN 0,5%–3,9% & `TIMING_CUTOFF_LAG` T+0..T+3), STP mục tiêu 95%–99% | `FUNC-TCM-003` / `UC-005` | Gắn `PENDING_SETTLEMENT` trong cửa sổ cut-off trước khi đẩy Quarantine | `TARGET_UPGRADE (U1.3, U5)` |
| `BR-INV-001` | Chặn tồn kho âm: `quantity_on_hand >= 0`, `quantity_reserved >= 0` | `FUNC-TCM-002` / `UC-003` | Cách ly `DQ_INV_01`, `DQ_INV_02` vào `INVENTORY.jsonl` | `IMPLEMENTED` |
| `BR-INV-002` | `FACT_INVENTORY` là Periodic Snapshot bán cộng (semi-additive): không cộng `quantity_on_hand` theo `DIM_DATE` | `FUNC-TCM-007` / `UC-015` | Dùng giá trị ngày mới nhất hoặc `AVG` khi phân tích đa ngày | `IMPLEMENTED` |
| `BR-INV-003` | Chặn tồn kho ảo vượt ngưỡng thực tế siêu thị: `quantity_on_hand <= 50.000` (`DQ_INV_03`) | `FUNC-TCM-002` / `UC-003` | Cách ly bản ghi vượt 50.000 vào `INVENTORY.jsonl` | `TARGET_UPGRADE (U1.2)` |
| `BR-LOY-001` | `points_balance` tính lũy kế độc lập theo từng `customer_id` theo `(created_at, loyalty_history_id)` | `FUNC-TCM-004` / `UC-006` | Nạp chuẩn 8 cột vào `gold.FACT_LOYALTY` | `IMPLEMENTED` |
| `BR-LOY-002` | Chặn số dư điểm bất thường `loyalty_point_balance` ngoài `[0, 100.000]` (không silent cap) | `FUNC-TCM-002` / `UC-003` | Cách ly `DQ_CUST_02` vào `CUSTOMERS.jsonl` | `IMPLEMENTED` |
| `BR-LOY-003` | Chỉ `EARN` trên đơn `COMPLETED`, bổ sung `REDEEM`/`ADJUSTMENT` và theo dõi công nợ điểm ASC 606 | `FUNC-TCM-001`, `004` / `UC-001`, `006` | Chuẩn hóa nguồn Loyalty & tỷ lệ đổi điểm 30%–50% | `TARGET_UPGRADE (U1.4)` |
| `BR-C360-001` | Chuẩn hóa SĐT Việt Nam 10 chữ số (`0xxxxxxxxx`, đổi `+84`/`84` → `0`) làm khóa khớp xác định | `FUNC-TCM-002`, `005` / `UC-003`, `009` | Trả `NULL` nếu SĐT sai định dạng | `IMPLEMENTED` |
| `BR-C360-002` | Hợp nhất POS + Online qua SĐT chuẩn hóa (Deterministic 0% dương tính giả), tính `is_omnichannel_customer` & `total_clv` hồi cứu | `FUNC-TCM-005` / `UC-009` | Tích hợp vào DAG định kỳ & xuất bản Gold Mart | `TARGET_UPGRADE (U6)` |
| `BR-DQ-001` | Bronze chỉ hợp lệ để Silver đọc khi lô có tệp dấu commit `_BATCH_COMMITTED` | `FUNC-TCM-001`, `002` / `UC-001..003` | Bỏ qua lô chưa commit, chống đọc dữ liệu dở dang | `IMPLEMENTED` |
| `BR-DQ-002` | Chuẩn hóa tên thực thể bằng `clean_entity_name` bảo toàn chữ số quận/chi nhánh (`TC Mart Quận 1`) | `FUNC-TCM-002` / `UC-003` | Không dùng regex xóa số trên tên cửa hàng/sản phẩm | `IMPLEMENTED` |
| `BR-DQ-003` | Mọi quyết định Steward (`edit`, `ignore`, `reject`) bắt buộc có `reason`, ghi file bất biến `steward_decisions/<sha256>/<epoch_ms>.json` kèm `decided_by`, `decided_at` | `FUNC-TCM-006` / `UC-012..014` | Trả `HTTP 400` nếu thiếu `reason`; `ignore` không đẩy vào Silver | `IMPLEMENTED` |
| `BR-DQ-004` | Vòng đời Quarantine tự động: `OPEN` > 30 ngày → `EXPIRED`; Silver có bản hợp lệ mới → `OUTDATED` | `FUNC-TCM-002` / `UC-004` | `MaintainQuarantineLifecycle.py` cập nhật Iceberg & xuất lại JSONL | `IMPLEMENTED` |
| `BR-DQ-005` | Cổng Data Steward bắt buộc xác thực Spring Security HTTP Basic; chỉ `/health` mở công khai | `FUNC-TCM-006` / `UC-011` | Trả `HTTP 401 Unauthorized` nếu chưa xác thực | `IMPLEMENTED` |
| `BR-GOLD-001` | Xuất bản Gold nguyên tử bằng Staging Table `gold.<table>__stage_<uuid>` + kiểm tra grain/NULL + `EXCHANGE TABLES` | `FUNC-TCM-004` / `UC-008` | Hủy swap & giữ nguyên bảng live nếu kiểm tra Staging thất bại | `IMPLEMENTED` |
| `BR-GOLD-002` | SCD Type 2 Point-in-Time Lookup `T_event ∈ [effective_from, effective_to)`; `Unknown Member = 0`; ném `ValueError` khi thiếu non-null BK (trừ Quarantined `DIM_CUSTOMER`) | `FUNC-TCM-004` / `UC-006`, `008` | Fail-fast nếu thiếu khóa chiều bất thường; log warning khi ánh xạ Quarantined `customer_id` → `0` | `IMPLEMENTED` |
| `BR-GOLD-003` | Lũy đẳng tuyệt đối: chạy lặp nhiều lần cùng `run_date` cho cùng số dòng & tổng tiền (sai lệch = `0`) | `FUNC-TCM-001..004` / `UC-001..008` | Kiểm chứng `Run A == Run B v2` trên 12/12 bảng Gold | `IMPLEMENTED` |

---

## 4. Từ Điển Chỉ Số KPI Quản Trị (Business KPI Dictionary)

| Mã KPI | Tên KPI | Công thức chuẩn | Bảng Gold nguồn | Ngưỡng tham chiếu ngành | Trạng thái |
|---|---|---|---|---|---|
| `KPI-REV-01` | Tổng Doanh Thu Thuần | `SUM(net_amount)` | `gold.FACT_SALES` | Khớp 100% `FACT_PAYMENT` của đơn `COMPLETED` + `SUCCESS` (`31,792,812,611.20` ₫) | `IMPLEMENTED` |
| `KPI-REV-02` | Tổng Tiền Bán Ra & Giảm Giá | `SUM(gross_amount)`, `SUM(discount_amount)` | `gold.FACT_SALES` | Tỷ lệ chiết khấu lành mạnh `2%–8%` | `IMPLEMENTED` |
| `KPI-REV-03` | Tổng Số Hóa Đơn & AOV | `COUNT_DISTINCT(order_id)`, `SUM(net_amount)/COUNT_DISTINCT(order_id)` | `gold.FACT_SALES` | `41,375` hóa đơn trên tập hiện tại | `IMPLEMENTED` |
| `KPI-REV-04` | Tổng Sản Lượng Bán Ra Theo Quý | `SUM(quantity)` nhóm theo `quarter_label` (`YYYY-Q#`) | `FACT_SALES` + `DIM_DATE` | `678,509` đơn vị (5 quý `2025-Q4` → `2026-Q4`) | `IMPLEMENTED` |
| `KPI-PAY-01` | Tổng Tiền Thanh Toán Theo Phương Thức | `SUM(payment_amount)` nhóm theo `method_code`, `status` | `FACT_PAYMENT` + `DIM_PAYMENT_METHOD` | `32,430,681,753.60` ₫; tỷ trọng QR/Ví tăng mạnh theo xu hướng VN | `IMPLEMENTED` |
| `KPI-PAY-02` | Tỷ Lệ Khớp Tự Động Fintech (STP) | `COUNT(MATCHED_CLEAN) / COUNT(electronic_txns)` | `payment_reconciliation` + Quarantine | Chuẩn ngành **95%–99%** (ngoại lệ 1%–5%) | `TARGET_UPGRADE (U1.3, U5)` |
| `KPI-SHF-01` | Tổng Chênh Lệch Két & Tỷ Lệ Ca Rủi Ro Cao | `SUM(variance_amount)`, `COUNT(RISK_HIGH_SHORTAGE) / COUNT(*)` | `gold.FACT_CASHIER_SHIFT` | Thất thoát ngành siêu thị **1,5%–3,9%**; lệch nặng `< -500k` ₫ cần < 2% ca | `IMPLEMENTED` (dữ liệu mẫu: `U1.1`) |
| `KPI-INV-01` | Tổng Tồn Kho Hiện Hành (Semi-Additive) | `SUM(quantity_on_hand)` tại `MAX(date_key)` | `gold.FACT_INVENTORY` | Không cộng theo ngày; chuẩn hóa `DQ_INV_03 <= 50.000` | `IMPLEMENTED` (ngưỡng `U1.2`) |
| `KPI-INV-02` | Tỷ Lệ Hết Hàng (Stock-Out Rate) | `COUNT(quantity_on_hand <= reorder_point) / COUNT(*)` | `gold.FACT_INVENTORY` | Trung bình FMI **~5,8%**; xuất sắc **< 3%** | `TARGET_UPGRADE (U1.2)` |
| `KPI-LOY-01` | Tổng Biến Động Điểm & Tỷ Lệ Đổi Điểm | `SUM(points_change)`, `SUM(REDEEM)/SUM(EARN)` | `gold.FACT_LOYALTY` | Chuẩn FMI: **30%–50%** thành viên đổi điểm, tỷ lệ điểm đổi **60%–90%** | `IMPLEMENTED` (`REDEEM`: `U1.4`) |
| `KPI-C360-01` | Tỷ Lệ Khách Hàng Đa Kênh | `COUNT(is_omnichannel=1) / COUNT(customers)` | `Customer 360` Mart | Khớp xác định SĐT đạt **30%–50%** (0% dương tính giả) | `TARGET_UPGRADE (U6)` |
| `KPI-OBS-01` | DQ Pass Rate & Pipeline SLA Compliance | `silver_rows / bronze_rows`, `% runs đạt SLA` | Data Observability Mart | Gold Tier-1: **DQ Pass Rate > 98%–99%**, **SLA > 95%** | `TARGET_UPGRADE (U6)` |

---

## 5. Kiến Trúc Dữ Liệu – Tích Hợp & Phân Loại Bảo Mật Dữ Liệu

### 5.1. Ma trận Dữ liệu & Tích hợp

| Luồng tích hợp | Nguồn | Tầng trung gian | Đích | Cơ chế & Tần suất | Trạng thái |
|---|---|---|---|---|---|
| **POS Batch / Incremental** | SQL Server 2022 (`retail_pos_db`, 16 bảng) | MinIO `tcmart-bronze` (`_BATCH_COMMITTED`) → Iceberg `tcmart-silver` | ClickHouse `gold.*` (12 bảng) | PySpark JDBC + Iceberg `MERGE` + Atomic `EXCHANGE TABLES`, Airflow `@daily` | `IMPLEMENTED` |
| **Fintech Settlement** | File CSV VNPay / MoMo (`drop/` → `archive/`) | MinIO `tcmart-bronze/fintech_settlement/` | Iceberg `payment_reconciliation` & `FINTECH_RECONCILIATION.jsonl` | S3 upload + MD5 validate + PySpark Full Outer Join, Airflow `@daily` | `IMPLEMENTED` |
| **Quarantine & Steward** | Iceberg `quarantine_records` | MinIO `tcmart-quarantine/quarantine_records/*.jsonl` & `steward_decisions/` | Java 17 Spring Boot UI (`:8000`) ↔ Spark Re-validation | Xuất JSONL nguyên tử + append-only decision JSON + `MaintainQuarantineLifecycle` | `IMPLEMENTED` |
| **BI Serving** | ClickHouse `gold.*` (12 bảng) | Virtual Datasets trên Superset | Apache Superset (`:8088`, 4 dashboards, 21 charts) | `clickhouse-connect`, auto-import `tcmart_dashboards.zip` | `IMPLEMENTED` |
| **Omnichannel & Observability** | JSONL E-commerce + Metrics Airflow/Iceberg | `tcmart-bronze` → `tcmart-silver` | `FACT_SALES_ONLINE`, `Customer 360`, `Observability Mart` | Nối vào DAG tự động | `TARGET_UPGRADE (U6)` |

### 5.2. Bảng Phân Loại & Bảo Vệ Dữ Liệu

| Nhóm trường dữ liệu | Mức bảo mật | Quy tắc che / bảo vệ | Ghi nhật ký (Audit) | Thời hạn lưu giữ |
|---|---|---|---|---|
| `Customers.full_name`, `phone`, `email`, `date_of_birth`; `Employees.full_name`, `phone`, `email` | **PII (Cá nhân định danh)** | Chỉ truy cập trong mạng nội bộ Docker; cổng Steward bảo vệ bằng Spring Security HTTP Basic (`401`) | Ghi `decided_by`, `decided_at`, `reason` khi Steward thao tác | Theo chính sách lưu trữ hồ sơ hội viên; Quarantine `OPEN` quá 30 ngày → `EXPIRED` |
| `CashierShift.opening_cash`, `closing_cash`, `variance_amount`; `OrderPayment.tender_amount_vnd`; sao kê Fintech | **Confidential (Tài chính)** | Cấm hardcode mật khẩu DB/MinIO/ClickHouse (bắt buộc `${VAR:?}` trong `.env`); tách quyền `ROLE-MGR`/`ROLE-DS` | Lưu bất biến file thô tại Bronze & quyết định tại `steward_decisions/` | Bronze & Gold lưu giữ dài hạn phục vụ kiểm toán tài chính |
| `FACT_SALES`, `FACT_INVENTORY`, `FACT_LOYALTY`, `DIM_STORE`, `DIM_PRODUCT`, `DIM_VOUCHER` | **Internal (Nội bộ)** | Truy vấn đọc qua ClickHouse & Superset có xác thực tài khoản | Log truy vấn Airflow/ClickHouse | Dài hạn theo lịch sử SCD Type 2 |
| `DIM_DATE` (lịch & 60 ngày lễ VN), trạng thái `/health` | **Public (Công khai)** | Không chứa thông tin nhạy cảm; endpoint `/health` mở công khai cho Docker healthcheck | Healthcheck log định kỳ | Vĩnh viễn |

---

## 6. Danh Mục Vấn Đề Còn Mở (`Open Issues`) & Lịch Sử Thay Đổi

### 6.1. Danh mục Vấn đề còn mở (Ánh xạ `B1–B6` → `U1–U6`)

| Mã vấn đề | Mô tả ngắn | Tác động nghiệp vụ | Hướng xử lý mục tiêu |
|---|---|---|---|
| `OI-01` (**B1**) | `Orders.shift_id` mẫu lệch `store_id` & khung giờ ca gây tổng lệch két `-10` tỷ | Biểu đồ lệch két chưa phản ánh phân bố thực tế siêu thị | `TARGET_UPGRADE U1.1` |
| `OI-02` (**B2**) | Sao kê Fintech giả lập chưa khớp `OrderPayment` thật (`MATCHED_CLEAN = 0%`) | Chưa thể hiện tỷ lệ STP 95%–99% trên Dashboard | `TARGET_UPGRADE U1.3, U5` |
| `OI-03` (**B3**) | Tồn kho mẫu lọt `999,999` tạo tổng 202 triệu đơn vị | Méo chỉ số tồn kho bình quân cửa hàng | `TARGET_UPGRADE U1.2` (`DQ_INV_03`) |
| `OI-04` (**B4**) | Loyalty 100% `EARN` (cả đơn hủy), 0% `REDEEM`; 50k đơn dồn vào 75 khách | 95% giao dịch gắn `customer_key = 0` trên Superset | `TARGET_UPGRADE U1.4` |
| `OI-05` (**B5**) | Nguồn POS mẫu chưa có đơn Split-Tender đa phương thức | Chưa demo trực quan Split-Tender end-to-end trên BI | `TARGET_UPGRADE U1.5` |
| `OI-06` (**B6**) | Voucher nguồn mẫu giảm phẳng 8%, chưa dùng phân bổ Largest Remainder | Chưa kiểm chứng đầy đủ Voucher ROI thực tế | `TARGET_UPGRADE U1.6` |
| `OI-07` | Thời lượng chạy Incremental ~35 phút; chưa có demo sống Closed-Loop, SCD2 2 phiên bản, Iceberg Time-Travel, C360 & Observability Mart trên DAG | Tối ưu trải nghiệm demo & nâng tầm bảo vệ đồ án | `TARGET_UPGRADE U2, U3, U4, U6` |

### 6.2. Lịch sử thay đổi

| Phiên bản | Ngày | Người thực hiện | Nội dung thay đổi |
|---|---|---|---|
| `1.0` | 2026-12-09 | Nhóm phát triển TC MART | Khởi tạo tài liệu Phân tích Nghiệp vụ Chi tiết chuẩn doanh nghiệp đối chiếu `main/ccd1dbe` (178/178 tests) & tham chiếu chuẩn ngành `08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md` |
