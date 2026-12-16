# 1. TÀI LIỆU ĐẶC TẢ NGHIỆP VỤ TỔNG QUAN TOÀN DỰ ÁN (MASTER BUSINESS SPECIFICATION)
## 1.1. HỆ THỐNG DATA LAKEHOUSE CHO CHUỖI SIÊU THỊ BÁN LẺ ĐA KÊNH TC MART

> **Status**: VERIFIED BASELINE + VISION ARCHITECTURE
> **Verified against**: `tcmart_datalakehouse` `main` (`ccd1dbe` — 178/178 tests PASS)
> **Last verified**: 2026-12-09
> **Tài liệu liên kết**: [`02_business_rules_common.md`](./02_business_rules_common.md) | [`08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md`](./08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md)

> **Implementation status and scope boundary:** Các chương dưới đây giữ lại
> tầm nhìn tổng thể (Enterprise Vision) cho chuỗi bán lẻ đa kênh, đồng thời
> phân định rành mạch giữa phần **`IMPLEMENTED`** (đã chạy E2E & kiểm chứng
> 178/178 tests trên `main/ccd1dbe`), phần **`TARGET_UPGRADE (U1–U6)`** (nâng cấp
> sắp tới) và phần **`PLANNED/FUTURE`** (Oracle, PostgreSQL, MongoDB, XML/CDC/Kafka,
> Prophet ML). Không suy diễn các hạng mục tầm nhìn thành tính năng đã chạy production.

---

> **Dự án**: Nghiên Cứu, Thiết Kế Và Xây Dựng Hệ Thống Data Lakehouse Cho Chuỗi Siêu Thị Bán Lẻ Đa Kênh TC MART  
> **Cấp độ**: Đồ Án Tốt Nghiệp Kỹ Sư / Cử Nhân Công Nghệ Thông Tin & Kỹ Thuật Dữ Liệu (Data Engineering)  
> **Kiến trúc cốt lõi**: Medallion Lakehouse (MinIO S3 Raw Lake $\rightarrow$ Apache Iceberg Silver $\rightarrow$ ClickHouse Galaxy Schema Gold $\rightarrow$ Apache Superset BI & Prophet ML)  
> **Đặc thù kỹ thuật**: Xử lý dữ liệu không đồng nhất quy mô lớn: **Cả Structured SQL (SQL Server, PostgreSQL, Oracle), NoSQL Document / Event (MongoDB, JSON/JSONL) và Tập tin nghiệp vụ (Excel, XML, CSV, REST API)**.

---

## 1.2. MỤC LỤC TỔNG QUAN

1. [CHƯƠNG 1: BỐI CẢNH DOANH NGHIỆP & BÀI TOÁN KINH DOANH](#chương-1-bối-cảnh-doanh-nghiệp--bài-toán-kinh-doanh)
2. [CHƯƠNG 2: HỆ SINH THÁI NGUỒN DỮ LIỆU ĐA DẠNG (HETEROGENEOUS DATA LANDSCAPE)](#chương-2-hệ-sinh-thái-nguồn-dữ-liệu-đa-dạng)
   - [2.1 Nhóm CSDL Quan Hệ (Structured SQL)](#21-nhóm-csdl-quan-hệ-structured-sql)
   - [2.2 Nhóm Dữ Liệu Bán Cấu Trúc & NoSQL (Semi-Structured & Document)](#22-nhóm-dữ-liệu-bán-cấu-trúc--nosql)
   - [2.3 Nhóm Tập Tin Nghiệp Vụ & Dịch Vụ Công (Flat Files, XML, Excel, REST API)](#23-nhóm-tập-tin-nghiệp-vụ--dịch-vụ-công)
3. [CHƯƠNG 3: BỐN (04) MẪU HÌNH THU THẬP DỮ LIỆU VÀO RAW LAKE (INGESTION PATTERNS)](#chương-3-bốn-04-mẫu-hình-thu-thập-dữ-liệu)
4. [CHƯƠNG 4: QUẢN TRỊ CHẤT LƯỢNG DỮ LIỆU & ĐỐI SOÁT CHÉO (DATA QUALITY & RECONCILIATION)](#chương-4-quản-trị-chất-lượng-dữ-liệu--đối-soát-chéo)
   - [4.1 Bộ Quy Tắc Data Quality Đa Cấp](#41-bộ-quy-tắc-data-quality-đa-cấp)
   - [4.2 Cơ Chế Xử Lý Lỗi & Data Steward Portal](#42-cơ-chế-xử-lý-lỗi--data-steward-portal)
   - [4.3 Bốn Bộ Quy Tắc Đối Soát Chéo Liên Hệ Thống (Cross-Source Reconciliation)](#43-bốn-bộ-quy-tắc-đối-soát-chéo)
5. [CHƯƠNG 5: MÔ HÌNH HÓA DỮ LIỆU PHỤC VỤ KHAI THÁC (CORE DWH GALAXY SCHEMA)](#chương-5-mô-hình-hóa-dữ-liệu-phục-vụ-khai-thác)
   - [5.1 Bảy (07) Conformed Dimensions](#51-bảy-07-conformed-dimensions)
   - [5.2 Năm (05) Fact Tables Hạt Nhân](#52-năm-05-fact-tables-hạt-nhân)
   - [5.3 Các Fact Tables Mở Rộng Đa Kênh](#53-các-fact-tables-mở-rộng-đa-kênh)
   - [5.4 Bốn (04) Data Marts Phục Vụ BI Dashboard](#54-bốn-04-data-marts-phục-vụ-bi-dashboard)
6. [CHƯƠNG 6: DỰ BÁO NHU CẦU TIÊU DÙNG VÀ TỐI ƯU TỒN KHO (DEMAND FORECASTING ML)](#chương-6-dự-báo-nhu-cầu-tiêu-dùng-và-tối-ưu-tồn-kho)
7. [CHƯƠNG 7: CHIẾN LƯỢC TRIỂN KHAI PHÂN NHÁNH VÀ TỐI ƯU TÀI NGUYÊN (16GB RAM BUDGET)](#chương-7-chiến-lược-triển-khai-phân-nhánh)

### 1.2.1. Ranh giới triển khai thực tế (`main/ccd1dbe` — 2026-12-09)

- **`IMPLEMENTED` (đã kiểm chứng E2E + 178/178 tests PASS)**:
  - **Nguồn POS SQL Server 2022 (16 bảng CamelCase)** + **MinIO Bronze (`_BATCH_COMMITTED`)** + **Apache Iceberg Silver** (`MERGE INTO` lũy đẳng, bộ quy tắc DQ `config_data_quality.yml`).
  - **12 bảng Gold lõi trên ClickHouse 24.3** (Atomic Staging `EXCHANGE TABLES`): 7 Conformed Dimensions (SCD Type 2 + `DIM_DATE` 60 ngày lễ VN) và 5 Fact Tables (`FACT_SALES`, `FACT_PAYMENT`, `FACT_LOYALTY`, `FACT_CASHIER_SHIFT` 13 cột, `FACT_INVENTORY`), đã chứng minh lũy đẳng 100% qua 2 run liên tiếp (`Run A == Run B v2`).
  - **Đối soát Fintech** (`ExtractFintechSettlement` → `ReconcileFintechPayments`, loại bỏ 100% `CASH`) và **Vòng đời Quarantine tự động** (`MaintainQuarantineLifecycle`: `EXPIRED` 30 ngày / `OUTDATED`) trên DAG `tcmart_daily_incremental`.
  - **Data Steward Portal (Java 17 Spring Boot)**: truy cập trực tiếp nội bộ (`X-Steward-User` & `/health` `200`), bắt buộc `reason`, lịch sử quyết định bất biến append-only `steward_decisions/<sha256>/<epoch_ms>.json`, phân trang & KPI server-side (cache 30s).
  - **Apache Superset 3.1.0**: 4 Dashboard (`published`), 21/21 Chart trả dữ liệu thật khớp ClickHouse 0 sai lệch, hỗ trợ auto-import (`infra/bi/dashboards/tcmart_dashboards.zip`).
  - **Kiểm thử**: `145` Python unit tests (`make test`) + `8` Live integration tests (`make test-integration`) + `25` Java Steward tests (`mvn verify`) = **178/178 PASS**.
- **`TARGET_UPGRADE (U1–U6)`** *(xem chi tiết Gap Analysis tại `08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md`)*: Chuẩn hóa dữ liệu mẫu thực tế (`U1.1`–`U1.6` gồm `shift_id`, `DQ_INV_03 <= 50,000`, Fintech STP 95%, Loyalty `REDEEM`, Split-Tender POS, Voucher Largest Remainder), demo sống Closed-Loop Steward (`U2`), SCD2 2 phiên bản + Iceberg Time-Travel (`U3`), tối ưu Incremental ≤ 6–8 phút (`U4`), Fintech MDR/T+1 (`U5`), Omnichannel C360 & Data Observability Mart (`U6`).
- **`PLANNED/FUTURE`**: Oracle WMS, PostgreSQL CRM, MongoDB production, XML e-Invoice, Debezium/Kafka CDC streaming, Prophet ML (`FACT_FORECAST`), FX ngoại tệ USD/EUR qua Open Exchange Rates API thật và cụm Cloud đa nút.

---

# 2. CHƯƠNG 1: BỐI CẢNH DOANH NGHIỆP & BÀI TOÁN KINH DOANH

### 2.1.1. Hoàn Cảnh Thực Tế Của Chuỗi Siêu Thị TC MART
TC MART là chuỗi bán lẻ siêu thị hiện đại hoạt động trên phạm vi toàn quốc với mạng lưới hàng chục siêu thị vật lý, kho trung tâm, xưởng chế biến và kênh thương mại điện tử. Hằng ngày, hệ thống đón tiếp hàng chục nghìn lượt khách mua sắm trực tiếp tại quầy cũng như đặt hàng qua ứng dụng di động:
- **Chuỗi cung ứng (Supply Chain)**: Hàng hóa được đặt mua từ hàng trăm Nhà cung cấp (Suppliers) trong nước và quốc tế, nhập vào Tổng kho phân phối (Central Distribution Center - DC / WMS), một phần được chuyển đến xưởng chế biến đóng gói thành phẩm tươi sống, phần lớn được điều phối đến các siêu thị chi nhánh và hệ thống các đại lý nhượng quyền (Franchise Partners).
- **Mô hình bán lẻ đa kênh (Omni-channel Retailing)**:
  - *Tại quầy siêu thị (Offline POS)*: Khách hàng mua sắm, nhân viên thu ngân quét mã vạch GS1/EAN-13, xử lý ca kíp két tiền mặt, áp dụng voucher, quẹt thẻ thành viên tích điểm Loyalty, và thanh toán đa phương thức (Split-tender: Tiền mặt, Thẻ POS, Quét mã VietQR/VNPay/MoMo, hoặc ngoại tệ USD/CNY đối với khách du lịch).
  - *Kênh trực tuyến (Online E-Commerce & Mobile App)*: Khách đặt hàng qua app giao tận nhà, giỏ hàng trực tuyến đa dạng thuộc tính biến động (màu sắc, size, quy cách), tích hợp cổng thanh toán trực tuyến.
  - *Kênh đại lý nhượng quyền (Franchise)*: Nhận hàng sỉ từ TC MART và định kỳ gửi báo cáo doanh thu, sản lượng bán hàng tháng.

### 2.1.2. "Nỗi Đau" Nghiệp Vụ Cần Giải Quyết (Business Pain Points)
1. **Nghẽn cổ chai và suy giảm hiệu năng hệ thống vận hành (OLTP Overload)**:
   - Các giám đốc chi nhánh và bộ phận kế toán thường xuyên chạy các báo cáo doanh thu, tồn kho trực tiếp trên cơ sở dữ liệu bán hàng. Việc này khóa bảng (Table Lock), gây nghẽn I/O và làm đơ máy POS tính tiền tại quầy thu ngân trong giờ cao điểm.
2. **Sự phân mảnh dữ liệu thành các "Ốc đảo thông tin" (Data Silos)**:
   - Dữ liệu bán lẻ nằm trong **SQL Server**, dữ liệu tồn kho kho tổng nằm trong **Oracle**, dữ liệu khách hàng E-commerce nằm trong **PostgreSQL**, báo cáo đại lý nằm trong **File Excel**, hóa đơn điện tử nằm trong **File XML**, sao kê ngân hàng nằm trong **File CSV**, dữ liệu quảng cáo Marketing nằm trong **File JSON**. Ban giám đốc không có cách nào nhìn được một báo cáo toàn diện 360 độ từ một nguồn chân lý duy nhất.
3. **Thất thoát tài chính & Gian lận ca kíp thu ngân**:
   - Chênh lệch tiền két cuối ca (`cash_variance`) giữa phần mềm tính toán và tiền mặt thực tế đếm được.
   - Thu ngân tự gõ tỷ giá ngoại tệ (USD/CNY) khi khách nước ngoài thanh toán, dẫn đến nguy cơ ăn chênh lệch tỷ giá so với tỷ giá chính thức của ngân hàng.
   - Lệch tiền giữa hóa đơn quầy POS và số tiền đối tác cổng thanh toán (VNPay / MoMo) thực tế giải ngân về tài khoản siêu thị do lỗi rớt mạng hoặc gian lận xác nhận bill khống.
4. **Lãng phí chuỗi cung ứng và thất thoát hàng tươi sống**:
   - Thiếu năng lực dự báo nhu cầu dẫn đến tình trạng: Hàng khô thì đọng kho quá hạn, hàng rau củ thịt tươi sống thì dập nát, tỷ lệ hao hụt cao hoặc đứt hàng cục bộ (Stock-out) vào các ngày rằm, mùng một và dịp lễ Tết.

### 2.1.3. Mục Tiêu Dự Án Data Lakehouse
Xây dựng một nền tảng **TC MART Data Lakehouse** hiện đại theo kiến trúc Medallion (Bronze $\rightarrow$ Silver $\rightarrow$ Gold) nhằm:
1. Tiếp nhận tự động, phi tập trung toàn bộ các luồng dữ liệu từ **SQL, NoSQL, Files và API**.
2. Thiết lập vùng lưu trữ thô bất biến (Raw Zone MinIO) lưu giữ 100% dữ liệu gốc phục vụ kiểm toán và chạy lại dữ liệu (Data Replay/Backfill).
3. Tự động kiểm định chất lượng (Data Quality), phân loại dữ liệu lỗi vào vùng cách ly (Quarantine), cung cấp cổng duyệt thủ công (Data Steward Portal).
4. Thực hiện đối soát chéo liên hệ thống (**Cross-Source Reconciliation**), bảo đảm cân bằng tài chính đến từng đồng.
5. Cung cấp kho dữ liệu phân tích đa chiều (**ClickHouse Galaxy Schema**) với thời gian phản hồi truy vấn dưới 1 giây.
6. Xây dựng mô hình Machine Learning dự báo nhu cầu hàng hóa kết hợp chu kỳ Lịch Âm Việt Nam.

---

# 3. CHƯƠNG 2: HỆ SINH THÁI NGUỒN DỮ LIỆU ĐA DẠNG (HETEROGENEOUS DATA LANDSCAPE)

Hệ thống TC MART tích hợp đồng thời 3 nhóm dữ liệu lớn đại diện cho toàn bộ các dạng dữ liệu thực tế:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                      HỆ SINH THÁI DỮ LIỆU NGUỒN CHUỖI BÁN LẺ TC MART                   │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
    ┌───────────────────────────────────────┼───────────────────────────────────────┐
    │                                       │                                       │
┌───▼──────────────────────────┐ ┌──────────▼──────────────────────────┐ ┌──────────▼──────────────────────────┐
│  NHÓM 1: CSDL QUAN HỆ (SQL)  │ │  NHÓM 2: NoSQL & BÁN CẤU TRÚC (JSON)│ │    NHÓM 3: TẬP TIN & DỊCH VỤ CÔNG    │
│  (Structured Relational)     │ │  (Semi-Structured & Documents)      │ │    (Flat Files, XML & REST APIs)     │
├──────────────────────────────┤ ├─────────────────────────────────────┤ ├─────────────────────────────────────┤
│ • SQL Server 2022:           │ │ • MongoDB / NoSQL Document:         │ │ • File Excel (.xlsx):               │
│   Hệ thống POS bán lẻ tại    │ │   Đơn hàng Online E-Commerce,       │ │   Báo cáo doanh thu tháng đại lý    │
│   quầy (16 bảng quan hệ)     │ │   Giỏ hàng trực tuyến (Carts),      │ │   nhượng quyền gửi về.              │
│                              │ │   Thuộc tính sản phẩm động (Specs)  │                                       │
│ • Oracle XE / Oracle DB:     │ │                                     │ │ • File XML (e-Invoice):             │
│   Hệ thống Tổng kho (WMS),   │ │ • Clickstream & Event Logs (.jsonl):│ │   Hóa đơn điện tử theo quy chuẩn    │
│   chuỗi cung ứng & kiểm kê   │ │   Sự kiện app mobile, lướt hàng,    │ │   Thông tư 32/2025/TT-BTC.          │
│                              │ │   giỏ hàng bỏ quên (abandoned cart) │                                       │
│ • PostgreSQL:                │ │                                     │ │ • File CSV (Fintech Settlement):    │
│   Hồ sơ CRM khách hàng,      │ │ • Marketing Campaign Logs (JSON):   │ │   Sao kê đối soát cổng thanh toán   │
│   đối tác nhà cung cấp       │ │   Lượt hiển thị (Impression),       │ │   VNPay, MoMo, VietQR Napas.        │
│                              │ │   Click, Chi phí quảng cáo (Cost)   │                                       │
│                              │ │                                     │ │ • REST API (External JSON):         │
│                              │ │                                     │ │   Tỷ giá ngoại tệ hối đoái NHNN,    │
│                              │ │                                     │ │   Dữ liệu thời tiết theo tọa độ     │
└───┬──────────────────────────┘ └───┬─────────────────────────────────┘ └───┬─────────────────────────────────┘
    │                                │                                       │
    └────────────────────────────────┼───────────────────────────────────────┘
                                     │
                                     ▼
      ┌─────────────────────────────────────────────────────────────┐
      │          TẦNG BRONZE MINIO (RAW OBJECT STORAGE LAKE)        │
      │   Lưu trữ nguyên bản mọi định dạng (Append-Only / Parquet)   │
      └─────────────────────────────────────────────────────────────┘
```

---

### 3.1.1. Nhóm CSDL Quan Hệ (Structured SQL)

#### 3.1.1.1. A. Microsoft SQL Server — Phân Hệ Bán Lẻ POS Tại Quầy (`retail_pos_db`)
Gồm **16 bảng quan hệ** chuẩn hóa 3NF phản ánh đầy đủ hoạt động của một siêu thị:
1. `Store`: Danh mục siêu thị (Mã cửa hàng, tên, địa chỉ, thành phố, khu vực, diện tích sàn `floor_area_sqm`, trạng thái).
2. `Employees`: Danh mục nhân viên (Thu ngân, Quản lý siêu thị, Nhân viên kho, phân công chi nhánh).
3. `CashierShift`: Quản lý phiên làm việc của thu ngân (Mã ca, giờ mở ca, giờ chốt ca, tiền lẻ bàn giao đầu ca `opening_cash`, tiền mặt thực tế kiểm đếm cuối ca `closing_cash`, chênh lệch `variance_amount`).
4. `Category`: Cây phân loại ngành hàng (Thực phẩm tươi sống, FMCG, Đồ gia dụng, Hóa mỹ phẩm).
5. `Supplier`: Danh mục nhà cung cấp hàng hóa cho chuỗi.
6. `Product`: Danh mục sản phẩm Master (Mã SKU, tên sản phẩm, đơn vị tính cơ bản `base_uom`, giá cơ sở, thuế suất VAT).
7. `ProductBarcode`: Quản lý mã vạch quét máy POS (Mã GS1/EAN-13, quy cách đóng gói: Chiếc, Lốc, Thùng; hệ số quy đổi).
8. `PriceBook`: Bảng giá bán lẻ phân theo vùng miền và thời gian hiệu lực (`effective_from`, `effective_to`).
9. `Inventory`: Số lượng tồn kho thực tế tại quầy và kho phụ sau siêu thị (`quantity_on_hand`, `quantity_reserved`, `reorder_level`).
10. `Customers`: Hồ sơ khách hàng thành viên (Họ tên, số điện thoại định danh, ngày sinh, hạng thẻ Loyalty, số dư điểm thưởng).
11. `LoyaltyPointHistory`: Lịch sử biến động tích và tiêu điểm thưởng (`EARN`, `REDEEM`, `ADJUSTMENT`).
12. `Voucher`: Danh mục mã giảm giá (Mã code, loại giảm phần trăm/tiền cố định, hạn mức giảm tối đa, giá trị đơn tối thiểu).
13. `Orders`: Đầu phiếu hóa đơn bán lẻ (Mã đơn, chi nhánh, thu ngân, khách hàng, ca làm việc, thời gian xuất hóa đơn, tổng tiền hàng `subtotal`, chiết khấu `discount_amount`, thuế, tổng thanh toán `total_amount`, trạng thái `COMPLETED`/`VOIDED`/`RETURNED`).
14. `OrderDetail`: Chi tiết giỏ hàng từng dòng sản phẩm (Mã vạch đã quét, số lượng bán, đơn giá bán lẻ, chiết khấu phân bổ cho dòng hàng, thành tiền dòng hàng).
15. `PaymentMethod`: Danh mục phương thức thanh toán (`CASH`, `CREDIT_CARD`, `VIETQR`, `MOMO`, `VOUCHER`).
16. `OrderPayment`: Phân bổ thanh toán đa hình thức (Split-tender: Một hóa đơn có thể vừa trả tiền mặt, vừa quẹt MoMo, hoặc trả bằng ngoại tệ USD/CNY kèm tỷ giá hối đoái nhập tay và tiền thừa thối lại VND).

#### 3.1.1.2. B. Oracle Database / Oracle XE — Phân Hệ Quản Lý Kho Trung Tâm (WMS & SCM)
1. `CentralWarehouse`: Danh mục các tổng kho phân phối vùng (Miền Bắc: Kho Mê Linh, Miền Nam: Kho Sóng Thần).
2. `PurchaseOrder` & `PurchaseOrderDetail`: Đơn đặt hàng nhập sỉ từ Nhà cung cấp.
3. `GoodsReceiptNote (GRN)`: Biên bản thực nhận hàng nhập kho (Số lượng đặt mua, số lượng thực giao, số lượng đạt chuẩn, số lượng bị từ chối do dập nát/hết date).
4. `StockTransferRequest`: Lệnh điều phối chuyển hàng từ Tổng kho đến các Siêu thị chi nhánh.
5. `WarehouseAudit`: Biên bản kiểm kê định kỳ kho trung tâm và ghi nhận tỷ lệ hao hụt tự nhiên.

#### 3.1.1.3. C. PostgreSQL — Phân Hệ CRM & Kênh Trực Tuyến
1. `OnlineCustomerAccount`: Tài khoản định danh người dùng ứng dụng di động / website (Email, SĐT, Password hash, Địa chỉ nhận hàng mặc định).
2. `CustomerAddressBook`: Sổ địa chỉ giao hàng của khách (Tỉnh/Thành, Quận/Huyện, Phường/Xã, Tọa độ GPS).
3. `CustomerFeedback`: Phản hồi, khiếu nại và đánh giá sao (Rating 1-5 sao, ý kiến đóng góp).

---

### 3.1.2. Nhóm Dữ Liệu Bán Cấu Trúc & NoSQL (Semi-Structured & Document)

#### 3.1.2.1. A. MongoDB / NoSQL Documents — Giỏ Hàng Trực Tuyến & Thuộc Tính Sản Phẩm Động
- **Đặc thù**: Kênh E-commerce có hàng nghìn mặt hàng có thông số kỹ thuật (Specs) không cố định, không thể ép vào bảng quan hệ cứng nhắc (quần áo có size/màu, đồ điện máy có công suất/bảo hành, đồ ăn có hạn sử dụng/nhiệt độ bảo quản).
- **Cấu trúc JSON Giỏ hàng & Đơn online (`online_orders.json`)**:
  ```json
  {
    "order_id": "TC_ONL_20261019_0889",
    "customer_id": "CUST_HN_8923",
    "channel": "MOBILE_APP",
    "device": {"os": "Android", "app_version": "2.4.0"},
    "delivery_info": {
      "recipient_name": "Nguyễn Văn A",
      "phone": "0987654321",
      "address": "Số 20 Hồ Tùng Mậu, Cầu Giấy, Hà Nội"
    },
    "cart_items": [
      {
        "sku": "SKU_MILK_001",
        "product_name": "Sữa Tươi Tiệt Trùng 1L",
        "qty": 3,
        "price": 38000,
        "variant": {"fat_content": "Full Cream", "origin": "Da Lat"}
      },
      {
        "sku": "SKU_BEEF_005",
        "product_name": "Thịt Bò Úc Nhập Khẩu",
        "qty": 0.55,
        "price": 320000,
        "variant": {"cut": "Ribeye", "packaged_date": "2026-10-18"}
      }
    ],
    "payment_method": "VNPAY_QR",
    "total_amount": 290000,
    "applied_coupons": ["FREESHIP", "SALE10K"]
  }
  ```

#### 3.1.2.2. B. Clickstream & Event Logs — Nhật Ký Hành Vi Người Dùng (`app_events.jsonl`)
- Định dạng: JSON Lines (`.jsonl`), mỗi dòng là một sự kiện tương tác trên ứng dụng:
  - `SCREEN_VIEW`: Xem danh mục sản phẩm, lướt trang chủ.
  - `SEARCH_QUERY`: Từ khóa khách hàng gõ trên thanh tìm kiếm.
  - `ADD_TO_CART`: Thêm sản phẩm vào giỏ.
  - `ABANDONED_CART`: Sự kiện thoát app khi giỏ hàng chưa thanh toán.

#### 3.1.2.3. C. Marketing Logs — Chiến Dịch Tiếp Thị Số (Marketing Campaign JSON)
- Dữ liệu kéo về từ Facebook Ads / Google Ads API:
  - `campaign_id`, `campaign_name`, `adset_id`, `date`.
  - `impressions`: Lượt hiển thị quảng cáo.
  - `clicks`: Lượt click vào link mua hàng.
  - `spend_vnd`: Chi phí ngân sách đã tiêu.

---

### 3.1.3. Nhóm Tập Tin Nghiệp Vụ & Dịch Vụ Công (Flat Files, XML, Excel, REST API)

#### 3.1.3.1. A. File Bảng Tính Excel (`.xlsx`) — Báo Cáo Doanh Thu Tháng Từ Đại Lý Nhượng Quyền
- **Bối cảnh**: Các đại lý nhượng quyền (Franchise) vận hành độc lập, không dùng chung phần mềm POS nội bộ của siêu thị. Cuối mỗi tháng, kế toán đại lý gửi một file Excel báo cáo tổng hợp:
  - *Sheet 1 — General Info*: Mã đại lý `franchise_code`, tháng báo cáo, người lập.
  - *Sheet 2 — Sales Summary*: Doanh số theo từng nhóm mặt hàng, tổng số hóa đơn đã xuất.
  - *Sheet 3 — Inventory & Replenishment*: Tồn kho cuối tháng tại đại lý và đề xuất nhập bổ sung hàng cho tháng sau.

#### 3.1.3.2. B. File Hóa Đơn Điện Tử XML (`.xml`) — Theo Quy Chuẩn Thông Tư 32/2025/TT-BTC
- Hóa đơn điện tử có giá trị pháp lý và thuế GTGT do cơ quan Thuế quản lý.
- Cấu trúc cây XML chứa:
  - Thẻ `<TTChung>`: Ký hiệu mẫu số hóa đơn, ký hiệu hóa đơn, số hóa đơn, ngày lập.
  - Thẻ `<NMua>`: Mã số thuế người mua, tên đơn vị, địa chỉ, tài khoản ngân hàng.
  - Thẻ `<DSHHDVu>`: Danh sách các dòng hàng hóa, đơn giá, thuế suất VAT (0%, 5%, 8%, 10%), tiền thuế.
  - Thẻ `<DSCKS>`: Chữ ký số điện tử của doanh nghiệp.

#### 3.1.3.3. C. File Sao Kê Đối Soát Cổng Thanh Toán CSV (`settlement_YYYYMMDD_vnpay.csv`)
- File sao kê do cổng thanh toán VNPay / MoMo gửi về lúc 06:00 sáng hàng ngày để kế toán đối soát:
  - `partner_transaction_id`: Mã giao dịch cổng thanh toán.
  - `pos_order_id`: Mã hóa đơn quầy POS tham chiếu.
  - `terminal_id`: Mã máy POS quẹt thẻ tại cửa hàng.
  - `gross_amount`: Số tiền khách đã thanh toán qua cổng.
  - `merchant_fee`: Phí cổng thanh toán khấu trừ (thường 0.8% - 1.2%).
  - `net_amount`: Tiền thực tế chuyển về tài khoản ngân hàng của TC MART.
  - `transaction_status`: `SUCCESS`, `REFUNDED`, `DISPUTED`.

#### 3.1.3.4. D. External REST API — Tỷ Giá Ngoại Tệ & Khí Tượng
1. **API Tỷ Giá (ExchangeRate-API / Ngân hàng Nhà nước)**:
   - Endpoint: `GET /v6/latest/VND`
   - Payload: Tỷ giá quy đổi tham chiếu chính thức lúc 08:00 sáng cho USD, EUR, CNY, JPY.
2. **API Khí Tượng Thời Tiết (Open-Meteo REST API)**:
   - Endpoint: `GET /v1/forecast?latitude=21.0285&longitude=105.8542&daily=temperature_2m_max,precipitation_sum`
   - Dữ liệu: Nhiệt độ cao nhất, lượng mưa hàng ngày tại tọa độ địa lý của từng siêu thị chi nhánh.

---

# 4. CHƯƠNG 3: BỐN (04) MẪU HÌNH THU THẬP DỮ LIỆU VÀO RAW LAKE (INGESTION PATTERNS)

Để tiếp nhận đầy đủ toàn bộ hệ sinh thái trên, hệ thống TC MART Data Lakehouse triển khai **4 mẫu hình Ingestion kinh điển**:

| Mẫu hình Ingestion | Công nghệ triển khai | Nguồn áp dụng | Tần suất & Cơ chế nạp | Định dạng lưu tại Raw Bronze |
|---|---|---|---|---|
| **1. JDBC Batch Ingestion** | PySpark JDBC / Airflow | SQL Server (POS), Oracle (WMS), PostgreSQL (CRM) | Chạy định kỳ (Mỗi 1h / Hàng đêm lúc 01:00) | `s3a://tcmart-bronze/{source}/YYYY/MM/DD/*.parquet` |
| **2. Change Data Capture (CDC)** | Debezium + Kafka + Spark Streaming | SQL Server `ORDERS`, `ORDER_DETAIL` thời gian thực | Bắt Transaction Log liên tục (Độ trễ < 5 giây) | Micro-batch ghi nối tiếp Append-Only vào Bronze |
| **3. Event-Driven Ingestion** | File Watcher / Airflow S3 Sensor | File Excel (Đại lý), File XML (Hóa đơn), File CSV (Sao kê) | Kích hoạt ngay khi có file được upload vào drop-zone | Lưu nguyên trạng file thô: `s3a://tcmart-bronze/files/{type}/` |
| **4. API Polling Ingestion** | Python Worker / Airflow HTTP Operator | REST API Tỷ giá hối đoái, REST API Thời tiết | Quét định kỳ lúc 08:00 sáng hàng ngày | `s3a://tcmart-bronze/api_market_rates/YYYY/MM/DD/*.json` |

---

# 5. CHƯƠNG 4: QUẢN TRỊ CHẤT LƯỢNG DỮ LIỆU & ĐỐI SOÁT CHÉO (DATA QUALITY & RECONCILIATION)

### 5.1.1. Bộ Quy Tắc Data Quality Đa Cấp
Mọi bản ghi từ tầng Raw Bronze trước khi được nạp vào Silver Layer đều phải đi qua **Data Quality Gate** được định nghĩa bằng luật YAML (`config_data_quality.yml`):
1. **Kiểm tra Tính Toàn vẹn Cấu trúc (Schema Enforcement)**: Kiểu dữ liệu, định dạng số, ngày tháng hợp lệ.
2. **Kiểm tra Rỗng (Completeness)**: Các trường bắt buộc như `store_id`, `product_id`, `order_date`, `total_amount` tuyệt đối không được phép `NULL`.
3. **Kiểm tra Miền giá trị (Range & Validity)**:
   - `quantity > 0` (đối với hàng bán) hoặc `quantity < 0` (đối với phiếu trả hàng).
   - `unit_price >= 0`.
   - `order_date <= CURRENT_TIMESTAMP()` (không chấp nhận hóa đơn có ngày trong tương lai).
   - Số điện thoại khách hàng phải khớp định dạng Việt Nam (10 số, bắt đầu bằng 03, 05, 07, 08, 09).
4. **Kiểm tra Khử trùng lặp (Uniqueness / Deduplication)**: Không tồn tại hai bản ghi cùng cặp khóa `(order_id, line_number)`.
5. **Kiểm tra Cân Bằng Toán Học Bắt Buộc (Mathematical Balance Rule)**:
   $$\text{Thành tiền dòng} = (\text{Số lượng} \times \text{Đơn giá}) - \text{Tiền giảm giá dòng}$$
   $$\text{Tổng tiền hóa đơn} = \sum (\text{Thành tiền từng dòng})$$
   $$\sum (\text{Tiền thanh toán thực tế OrderPayment}) = \text{Tổng tiền hóa đơn}$$

### 5.1.2. Cơ Chế Xử Lý Lỗi & Data Steward Portal
Dữ liệu vi phạm chất lượng được xử lý theo 2 luồng:
- **Luồng 1 — Tự động sửa (Auto-cleanse Engine)**:
  - Tự động cắt khoảng trắng thừa hai đầu (`trim()`), thu gọn khoảng trắng kép.
  - Chuẩn hóa tên người sang Title Case (Viết hoa chữ cái đầu: "nguyễn văn an" $\rightarrow$ "Nguyễn Văn An").
  - Chuẩn hóa đầu số điện thoại (+8491... $\rightarrow$ 091...).
  - Map mã danh mục cũ sang mã mới thông qua từ điển quy đổi.
- **Luồng 2 — Vùng cách ly (Quarantine Zone) & Người duyệt (Data Steward)**:
  - Bản ghi lỗi nặng (lệch tiền toán học, sai khóa ngoại, mã sản phẩm không tồn tại) lập tức bị loại khỏi pipeline chính và ghi vào `s3a://tcmart-quarantine/`.
  - Cổng thông tin **Data Steward Portal (Java 17 Spring Boot Web App — `IMPLEMENTED`)** tích hợp định danh `X-Steward-User` & nhật ký kiểm toán bất biến, hỗ trợ phân trang & tổng hợp KPI server-side, hiển thị danh sách bản ghi `OPEN` kèm mã quy tắc vi phạm. Nhân viên nghiệp vụ có thể:
    1. `Phê duyệt ngoại lệ` (`ignore`): Ghi nhận quyết định ngoại lệ kiểm toán kèm lý do (`reason`) bắt buộc và ẩn khỏi danh sách chờ (không tự ý đưa bản ghi vi phạm vượt rào vào Silver).
    2. `Từ chối` (`reject`): Từ chối vĩnh viễn bản ghi rác kèm lý do (`reason`) bắt buộc.
    3. `Sửa dữ liệu` (`edit`): Chỉnh sửa payload JSON hợp lệ kèm lý do (`reason`) bắt buộc để pipeline tái kiểm định tự động ở phiên chạy kế tiếp; mọi quyết định được lưu thành lịch sử bất biến append-only (`steward_decisions/<sha256>/<epoch_ms>.json`) kèm `decided_by` và `decided_at`.

---

### 5.1.3. Bốn Bộ Quy Tắc Đối Soát Chéo Liên Hệ Thống (Cross-Source Reconciliation)

Đây là **trọng tâm kỹ thuật then chốt** giải quyết bài toán cốt lõi của chuỗi siêu thị:

```mermaid
sequenceDiagram
    autonumber
    participant POS as Hệ Thống Quầy POS (SQL Server)
    participant VNP as Sao Kê Cổng VNPay/MoMo (File CSV)
    participant API as API Tỷ Giá Ngân Hàng (JSON)
    participant WMS as Kho Trung Tâm WMS (Oracle)
    participant SPK as PySpark Reconciliation Engine
    participant SLV as Apache Iceberg (Silver Zone)
    participant QUA as MinIO Quarantine Zone

    Note over POS,QUA: BÀI TOÁN 1: ĐỐI SOÁT DOANH THU & CỔNG THANH TOÁN (POS vs FINTECH CSV)
    SPK->>POS: Đọc OrderPayment (Giao dịch không tiền mặt)
    SPK->>VNP: Đọc Settlement CSV (Sao kê tài khoản ngân hàng)
    SPK->>SPK: Full Outer Join theo order_id và payment_method
    alt Khớp 100%: Mã đơn khớp và số tiền khớp hoàn toàn
        SPK->>SLV: Ghi nhận MATCHED_CLEAN vào FACT_PAYMENT
    else Lệch số tiền (Amount Mismatch)
        SPK->>QUA: Đẩy bản ghi lệch tiền vào Quarantine
        SPK->>SLV: Gắn cờ AMOUNT_MISMATCH để kế toán truy thu
    else Rớt mạng (Missing in POS)
        SPK->>QUA: Cảnh báo POS rớt mạng (Cổng trừ tiền nhưng POS không in bill)
    end

    Note over POS,QUA: BÀI TOÁN 2: KIỂM TOÁN TỶ GIÁ NGOẠI TỆ CHỐNG GIAN LẬN THU NGÂN
    SPK->>POS: Đọc exchange_rate thu ngân nhập tay khi khách trả USD/CNY
    SPK->>API: Đọc official_rate từ API Ngân hàng Nhà nước
    SPK->>SPK: Tính độ lệch tỷ giá: |POS_Rate - Official_Rate| / Official_Rate
    alt Chênh lệch > 3.0% (Nghi vấn trục lợi tỷ giá)
        SPK->>QUA: Cách ly giao dịch nghi vấn vào Quarantine
        SPK->>SLV: Gắn cờ SUSPICIOUS_FX_VARIANCE gửi thanh tra nội bộ
    else Chênh lệch <= 1.5%
        SPK->>SLV: Phê duyệt giao dịch hợp lệ
    end

    Note over POS,QUA: BÀI TOÁN 3: ĐỐI SOÁT NHẬP HÀNG & HAO HỤT TỒN KHO
    SPK->>WMS: Đọc Goods Receipt Note (GRN) thực nhận tại kho
    SPK->>WMS: Đọc Purchase Order (PO) đặt mua từ NCC
    SPK->>SPK: Tính Fill Rate và Damage Rate (Tỷ lệ dập nát hàng tươi sống)
    SPK->>SLV: Nạp chỉ số vào FACT_INVENTORY & FACT_PROCUREMENT
```

1. **Quy Tắc 1 — Đối Soát Thanh Toán Điện Tử (POS vs. Fintech Settlement)**:
   - Cặp khóa đối chiếu: `order_id` hoặc `pos_reference_code`.
   - Tiêu chuẩn hợp lệ: $|\text{tender\_amount\_vnd} - \text{gross\_amount}| = 0$.
   - Phát hiện các trường hợp: Lệch tiền, Giao dịch rớt mạng (Drop-off), hoặc Thu ngân ấn khống bill.
2. **Quy Tắc 2 — Kiểm Toán Tỷ Giá Thu Ngân (POS FX vs. Central Bank API)**:
   - Nếu tỷ giá thu ngân tự áp dụng lệch quá $3\%$ so với tỷ giá chính thức $\rightarrow$ Đưa vào diện nghi vấn gian lận ăn chênh lệch tỷ giá (`SUSPICIOUS_FX_VARIANCE`).
3. **Quy Tắc 3 — Đối Soát Chuỗi Cung Ứng & Hao Hụt Kho**:
   - Tỷ lệ đáp ứng đơn hàng của nhà cung cấp: $\text{Fill Rate} = \frac{\sum \text{accepted\_qty}}{\sum \text{ordered\_qty}} \times 100\%$.
   - Tỷ lệ hàng hỏng dập nát: $\text{Damage Rate} = \frac{\sum \text{rejected\_qty}}{\sum \text{delivered\_qty}} \times 100\%$.
4. **Quy Tắc 4 — Hợp Nhất Chân Dung Khách Hàng Đa Kênh (Customer 360)**:
   - Số điện thoại chuẩn hóa E.164 là khóa định danh duy nhất.
   - Hợp nhất lịch sử mua tại quầy POS với tài khoản đặt hàng qua mobile app thành 1 bản ghi duy nhất trong `DIM_CUSTOMER` kèm thuộc tính `is_omnichannel_customer = TRUE`.

---

# 6. CHƯƠNG 5: MÔ HÌNH HÓA DỮ LIỆU PHỤC VỤ KHAI THÁC (CORE DWH GALAXY SCHEMA)

Tại tầng Gold (ClickHouse OLAP Engine), dữ liệu được tổ chức theo mô hình **Galaxy Schema (Mô hình chòm sao / Fact Constellation)** gồm **07 Dimensions dùng chung** và **05 Fact Tables cốt lõi** cùng các Fact mở rộng:

```
                  ┌─────────────────────────────────────────────────────────┐
                  │                 DIM_DATE (Khóa ngày YYYYMMDD)           │
                  └────────────┬──────────────┬──────────────┬──────────────┘
                               │              │              │
         ┌─────────────────────┼──────────────┼──────────────┼─────────────────────┐
         │                     │              │              │                     │
┌────────▼─────────┐ ┌─────────▼────────┐ ┌───▼────────────┐ ┌▼────────────────┐ ┌────────▼────────┐
│   FACT_SALES     │ │   FACT_PAYMENT   │ │ FACT_INVENTORY │ │  FACT_LOYALTY    │ │FACT_CASHIER_SHIFT│
│ (Doanh số bán lẻ)│ │(Thanh toán & đối)│ │(Tồn kho & hao) │ │(Tích/tiêu điểm)  │ │ (Két tiền ca kíp)│
└────────▲─────────┘ └─────────▲────────┘ └───▲────────────┘ └▲────────────────┘ └────────▲────────┘
         │                     │              │               │                            │
         ├─────────────────────┼──────────────┴───────────────┼────────────────────────────┘
         │                     │                              │
┌────────┴─────────┐ ┌─────────┴────────┐             ┌───────┴────────┐
│    DIM_STORE     │ │   DIM_EMPLOYEE   │             │  DIM_CUSTOMER  │
│  (SCD Type 2)    │ │   (SCD Type 2)   │             │  (SCD Type 2)  │
└──────────────────┘ └──────────────────┘             └────────────────┘
         │                                                    │
┌────────┴─────────┐                                  ┌───────┴────────┐
│   DIM_PRODUCT    │                                  │  DIM_VOUCHER   │
│  (SCD Type 2)    │                                  │  (SCD Type 1)  │
└──────────────────┘                                  └────────────────┘
```

### 6.1.1. Bảy (07) Conformed Dimensions (Dùng Chung Toàn Chuỗi)
1. `DIM_DATE`: Ngày, tháng, năm, quý, tuần, thứ trong tuần, cờ ngày cuối tuần (`is_weekend`), ngày lễ quốc gia (`is_holiday`), và tích hợp chu kỳ **Lịch Âm Việt Nam** (Rằm, Mùng 1, Tháng Chạp, Tết Nguyên Đán).
2. `DIM_STORE` (SCD Type 2): Cửa hàng/siêu thị, địa chỉ, thành phố, vùng miền, diện tích kinh doanh `floor_area_sqm`, `effective_from`, `effective_to`, `is_current`.
3. `DIM_PRODUCT` (SCD Type 2): Sản phẩm, danh mục cha, nhà cung cấp, đơn vị tính, quy cách đóng gói, giá niêm yết.
4. `DIM_CUSTOMER` (SCD Type 2 / Customer 360): Khách hàng, số điện thoại, email, ngày sinh, hạng thành viên, số dư điểm Loyalty, cờ khách hàng đa kênh `is_omnichannel`.
5. `DIM_EMPLOYEE` (SCD Type 2): Nhân viên, mã số, chức vụ (Thu ngân, Quản lý, Thủ kho), chi nhánh làm việc.
6. `DIM_PAYMENT_METHOD` (SCD Type 1): Hình thức thanh toán (Tiền mặt, Thẻ ngân hàng, Ví MoMo, VNPay-QR, Điểm Loyalty).
7. `DIM_VOUCHER` (SCD Type 1): Mã khuyến mãi, loại giảm giá, hạn mức giảm, ngày bắt đầu/kết thúc.

---

### 6.1.2. Năm (05) Fact Tables Hạt Nhân
1. **`FACT_SALES` (Grain: 1 dòng sản phẩm trên 1 đơn hàng)**:
   - Khóa ngoại: `date_key`, `product_key`, `store_key`, `customer_key`, `employee_key`, `voucher_key`.
   - Chỉ số đo lường (Measures): `quantity`, `unit_price`, `gross_amount` (nguyên giá), `discount_amount` (tiền giảm giá phân bổ), `net_amount` (doanh thu thuần thực thu).
2. **`FACT_PAYMENT` (Grain: 1 lần thanh toán của đơn hàng)**:
   - Khóa ngoại: `date_key`, `store_key`, `customer_key`, `employee_key`, `payment_method_key`.
   - Chỉ số: `payment_amount`, `tender_amount_original`, `exchange_rate_applied`, trạng thái đối soát `reconciliation_status` (`MATCHED`, `MISMATCH`).
3. **`FACT_INVENTORY` (Grain: Snapshot tồn kho của 1 sản phẩm tại 1 cửa hàng theo ngày)**:
   - Khóa ngoại: `date_key`, `product_key`, `store_key`.
   - Chỉ số: `quantity_on_hand` (tồn thực tế), `quantity_reserved` (đang giữ cho đơn), `reorder_level` (ngưỡng cảnh báo đặt hàng).
4. **`FACT_LOYALTY` (Grain: 1 giao dịch biến động điểm thưởng của khách hàng)**:
   - Khóa ngoại: `date_key`, `customer_key`.
   - Chỉ số: `points_change` (+ cộng điểm đơn hàng, - trừ điểm đổi quà), `transaction_type`.
5. **`FACT_CASHIER_SHIFT` (Grain: 1 ca làm việc của thu ngân tại cửa hàng — 13 cột, `IMPLEMENTED`)**:
   - Khóa ngoại: `shift_key`, `date_key`, `store_key`, `employee_key`, `shift_id`.
   - Chỉ số: `opening_cash` (tiền két đầu ca), `cash_sales_gross` (tổng thu tiền mặt bán hàng trong ca), `expected_cash` (tiền lý thuyết), `closing_cash` (tiền thực đếm), `variance_amount` (chênh lệch thừa/thiếu), `audit_status` (`RISK_HIGH_SHORTAGE`, `SHORTAGE`, `BALANCED`, `SURPLUS`).

---

### 6.1.3. Bốn (04) Data Marts Phục Vụ BI Dashboard (Apache Superset)
1. **Mart 1 — Bán Lẻ Đa Kênh & Hiệu Suất Điểm Bán (`mart_omni_sales_daily`)**:
   - Doanh thu thuần, số lượng đơn hàng, giá trị đơn hàng trung bình (AOV), doanh thu trên mỗi mét vuông sàn (`Sales per sqm`), tỷ trọng doanh thu tại quầy vs online.
2. **Mart 2 — Kiểm Soát Thất Thoát & Kiểm Toán Ca Kíp (`mart_cash_and_reconciliation_audit`)**:
   - Tổng tiền chênh lệch két thu ngân theo từng chi nhánh/ca làm việc; số lượng giao dịch lệch tiền với cổng VNPay/MoMo; các giao dịch nghi vấn tỷ giá ngoại tệ.
3. **Mart 3 — Sức Khỏe Chuỗi Cung Ứng & Hao Hụt Tồn Kho (`mart_supply_chain_inventory_health`)**:
   - Tỷ lệ hoàn tất đơn hàng nhà cung cấp (Fill Rate); tỷ lệ dập nát hàng tươi sống (Damage Rate); danh sách mặt hàng dưới ngưỡng tồn an toàn (Out-of-Stock Alert).
4. **Mart 4 — Chân Dung Khách Hàng & Phân Tích Giỏ Hàng (`mart_customer_rfm_basket_analysis`)**:
   - Phân khúc khách hàng RFM (Recency, Frequency, Monetary); tỷ lệ rời bỏ (Churn Rate); khai phá các cặp sản phẩm thường mua cùng nhau (Market Basket Analysis - Support, Confidence, Lift).

---

# 7. CHƯƠNG 6: DỰ BÁO NHU CẦU TIÊU DÙNG VÀ TỐI ƯU TỒN KHO (DEMAND FORECASTING ML)

- **Mục tiêu**: Tận dụng dữ liệu lịch sử trong `FACT_SALES` để xây dựng mô hình Machine Learning chuỗi thời gian (Time-series Forecasting bằng **Facebook Prophet** hoặc **SARIMA**).
- **Yếu tố đặc thù Việt Nam**:
  - Tích hợp chu kỳ **Lịch Âm (Lunar Calendar)**: Sức mua các mặt hàng như hoa quả, vàng mã, gà tươi sống, bánh kẹo luôn tăng đột biến vào các ngày Rằm (ngày 15 âm lịch), Mùng Một (ngày 1 âm lịch) và tháng Chạp cuối năm.
  - Tích hợp dữ liệu **Khí tượng thời tiết**: Ngày mưa to làm tăng nhu cầu đặt hàng online giao tận nhà; ngày nắng nóng làm tăng doanh số đồ uống giải khát, kem tươi.
- **Đầu ra**: Lưu trữ vào bảng `FACT_FORECAST` trong ClickHouse, trực quan hóa đường dự báo vs thực tế trên Superset để hỗ trợ quản lý siêu thị chủ động đặt hàng từ nhà cung cấp, giảm tối đa hàng tồn hết date.

---

# 8. CHƯƠNG 7: CHIẾN LƯỢC TRIỂN KHAI PHÂN NHÁNH VÀ TỐI ƯU TÀI NGUYÊN (16GB RAM BUDGET)

Để đồ án đạt quy mô enterprise đồ sộ nhưng **vẫn chạy ổn định trên máy tính cá nhân 16GB RAM** và **cực kỳ dễ bảo trì theo chuẩn Git**:

### 8.1.1. Quy Tắc Phân Nhánh Tính Năng (Modular Feature Branching)
Mỗi nguồn dữ liệu và bài toán nghiệp vụ được triển khai trên **một nhánh Git riêng biệt**. Sau khi viết xong code, kiểm thử `py_compile`, chạy test đạt yêu cầu sẽ ghi nhật ký `Docs/5. Done/` và merge vào `main`:
1. `feature/retail-source`: *(Đã xong & Merge)* Nguồn SQL Server POS 16 bảng.
2. `feature/fintech-settlement`: Nguồn File CSV sao kê cổng thanh toán & Đối soát chéo `FACT_PAYMENT`.
3. `feature/ecommerce-nosql`: Nguồn NoSQL JSON giỏ hàng online & Bóc tách cấu trúc lồng Customer 360.
4. `feature/postgres-source`: Nguồn PostgreSQL quản lý CRM khách hàng & đơn online.
5. `feature/franchise-excel`: Nguồn File Excel bảng tính báo cáo doanh thu tháng đại lý nhượng quyền.
6. `feature/oracle-warehouse`: Nguồn Oracle XE quản trị kho trung tâm WMS & Nhập xuất tồn.
7. `feature/e-invoice-xml`: Nguồn File XML hóa đơn điện tử Bộ Tài chính.
8. `feature/external-rates-api`: Nguồn REST API tỷ giá ngoại tệ & thời tiết.
9. `feature/demand-forecasting`: Mô hình Machine Learning Prophet dự báo nhu cầu Lịch Âm.

### 8.1.2. Ngân Sách RAM Container (Docker Memory Budget $\le$ 12 GB)
- Cấu hình Spark nhẹ nhàng: `spark.executor.memory = 512m`, `spark.driver.memory = 512m`, `spark.sql.shuffle.partitions = 4`.
- Sử dụng Docker Profiles: Khi làm việc với nguồn nào chỉ bật service nguồn đó (`--profile sources`, `--profile oracle`), sau khi trích xuất vào MinIO Bronze là tắt container nguồn để trả RAM cho Spark và ClickHouse.
