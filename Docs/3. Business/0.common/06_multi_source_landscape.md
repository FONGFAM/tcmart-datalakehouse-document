# 1. Đặc Tả Nghiệp Vụ: Hệ Sinh Thái Đa Nguồn & Đối Soát Chéo (Multi-Source Business Landscape)

> Status: PARTIAL
> Verified against: integration/lakehouse-baseline/6b14d52
> Last verified: 2026-11-03

Tài liệu này định nghĩa chi tiết **5 mảng nghiệp vụ, 5 nguồn dữ liệu, cấu trúc trường thông tin và các quy tắc nghiệp vụ đối soát chéo (Cross-Source Reconciliation)** của chuỗi siêu thị TC MART.

---

## 1.1. Tổng Quan 5 Miền Nghiệp Vụ (Business Domains)

> **Implementation boundary:** Tài liệu giữ nguyên đặc tả 5 miền. Trạng thái
> triển khai trên baseline tích hợp: POS `IMPLEMENTED`; External Rates
> `IMPLEMENTED/PARTIAL`; E-commerce `IMPLEMENTED/PARTIAL`; Fintech
> `IMPLEMENTED/PARTIAL`; Procurement/Warehouse `IMPLEMENTED/PARTIAL`.
> Mức `PARTIAL` phản ánh việc có job/schema nhưng chưa có live end-to-end
> evidence cho mọi nguồn và mọi reconciliation.

Oracle, PostgreSQL, MongoDB, XML, Franchise, Marketing JSON và CDC/Kafka là
`PLANNED/FUTURE` nếu không có source runtime tương ứng trong baseline. Bốn
reconciliation cross-source trong đặc tả là yêu cầu nghiệp vụ, không phải
claim đã chạy production.

Chuỗi siêu thị bán lẻ hiện đại TC MART vận hành theo mô hình hợp nhất bán lẻ đa kênh (Omni-channel Retailing) với 5 luồng thông tin nghiệp vụ độc lập:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   HỆ THỐNG VẬN HÀNH CHUỖI SIÊU THỊ TC MART             │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┼───────────────────────────────┐
    │                               │                               │
┌───▼──────────────────┐ ┌──────────▼──────────┐ ┌──────────────────▼───┐
│ 1. In-Store POS      │ │ 2. Cổng Thanh Toán  │ │ 3. Chuỗi Cung Ứng     │
│ (Bán lẻ tại quầy)    │ │ (Fintech Settlement)│ │ (Kho & Nhà cung cấp)  │
│ - 16 Bảng quan hệ    │ │ - File CSV sao kê   │ │ - File Excel/CSV GRN  │
│ - Giao dịch thu ngân │ │ - Khớp tiền VNPay   │ │ - Hao hụt kiểm kê kho │
└───┬──────────────────┘ └──────────┬──────────┘ └──────────────────┬───┘
    │                               │                               │
    └───────────────────────────────┼───────────────────────────────┘
                                    │
    ┌───────────────────────────────┴───────────────────────────────┐
    │                                                               │
┌───▼──────────────────────────────────┐ ┌──────────────────────────▼───┐
│ 4. Kênh E-Commerce & App Mobile      │ │ 5. Dịch Vụ Công & Ngoại Cảnh │
│ (Đặt hàng online & Clickstream)      │ │ (Tỷ giá ngoại tệ & Thời tiết)│
│ - Semi-structured JSON Lines         │ │ - REST API JSON payloads     │
│ - Giỏ hàng, đơn giao tận nhà         │ │ - So sánh tỷ giá, kiểm toán  │
└──────────────────────────────────────┘ └──────────────────────────────┘
```

---

## 1.2. Đặc Tả Chi Tiết Từng Nguồn Dữ Liệu

### 1.2.1. Nguồn 1: Bán Lẻ Tại Quầy (In-Store POS - SQL Server)
- **Bản chất**: Cơ sở dữ liệu quan hệ OLTP chuẩn hóa 3NF, xử lý giao dịch mua sắm trực tiếp tại các chi nhánh siêu thị.
- **Dữ liệu cốt lõi**:
  - `Store`, `Employees`, `CashierShift`: Quản lý siêu thị, nhân sự và ca kíp két tiền.
  - `Product`, `Category`, `ProductBarcode`, `PriceBook`: Danh mục hàng hóa và bảng giá vùng.
  - `Customers`, `LoyaltyPointHistory`, `Voucher`: Khách hàng thành viên và ưu đãi.
  - `Orders`, `OrderDetail`, `OrderPayment`: Giao dịch mua hàng chi tiết theo từng dòng (Line-item grain) và phân bổ thanh toán đa phương thức (Split-tender).
- **Định dạng**: RDBMS Tables qua kết nối JDBC.

---

### 1.2.2. Nguồn 2: Sao Kê Cổng Thanh Toán & Ví Điện Tử (Fintech Settlement - CSV)
- **Bản chất**: Báo cáo sao kê giao dịch thanh toán không tiền mặt được các đối tác tài chính (VNPay, MoMo, VietQR Napas) gửi định kỳ qua SFTP/S3 batch vào cuối ngày hoặc 6h sáng hôm sau.
- **Mục tiêu nghiệp vụ**: Đối soát độc lập xem tiền khách thanh toán qua mã QR/Ví trên máy POS có thực sự chảy vào tài khoản ngân hàng của siêu thị hay không.
- **Cấu trúc trường thông tin file CSV (`settlement_YYYYMMDD_partner.csv`)**:
  - `partner_transaction_id`: Mã giao dịch duy nhất từ phía cổng thanh toán.
  - `partner_code`: Mã đối tác (`VNPAY`, `MOMO`, `VIETQR_NAPAS`).
  - `pos_reference_id`: Mã tham chiếu đơn hàng hoặc mã hóa đơn quầy POS (`order_id` hoặc số tham chiếu in trên hóa đơn).
  - `terminal_id`: Mã máy POS thực hiện giao dịch tại cửa hàng.
  - `transaction_time`: Thời gian ghi nhận giao dịch thành công tại hệ thống đối tác.
  - `gross_amount`: Số tiền khách đã thanh toán (VND).
  - `fee_amount`: Phí giao dịch đối tác khấu trừ (thường từ 0.8% - 1.5%).
  - `net_amount`: Số tiền thực tế đối tác giải ngân cho siêu thị (`gross_amount - fee_amount`).
  - `status`: Trạng thái đối tác ghi nhận (`SUCCESS`, `REVERSED`, `FAILED`).
  - `checksum`: Mã hash toàn vẹn của dòng giao dịch.

---

### 1.2.3. Nguồn 3: Chuỗi Cung Ứng & Biên Bản Kho Vận (Procurement & Warehouse - Excel / CSV)
- **Bản chất**: Dữ liệu chứng từ giao nhận hàng và kiểm kê kho do các nhà cung cấp (Suppliers), đơn vị giao vận và thủ kho trung tâm phát hành.
- **Mục tiêu nghiệp vụ**: Đo lường tỷ lệ hoàn tất đơn hàng nhập (Fill Rate), chênh lệch giữa số lượng đặt mua và thực nhận, và tỷ lệ hao hụt dập nát hàng tươi sống.
- **Các loại chứng từ**:
  1. **Phiếu Giao Nhận Hàng (Goods Receipt Note - GRN / ASN) dạng Excel (`grn_supplier_YYYYMMDD.xlsx`)**:
     - *Sheet 1: Header*: `grn_number`, `supplier_id`, `supplier_name`, `destination_warehouse_id`, `delivery_date`, `po_reference_number` (Mã đơn đặt hàng).
     - *Sheet 2: Details*: `line_no`, `product_id`, `product_name`, `ordered_qty`, `delivered_qty`, `accepted_qty`, `rejected_qty`, `unit_cost`, `rejection_reason` (Hết hạn, vỡ dập, sai quy cách).
  2. **Biên Bản Kiểm Kê Định Kỳ Kho (Warehouse Inventory Audit) dạng CSV (`warehouse_audit_YYYYMMDD.csv`)**:
     - `audit_id`, `warehouse_id`, `audit_date`, `product_id`, `system_qty`, `physical_counted_qty`, `variance_qty`, `variance_reason` (Hao hụt tự nhiên, hết hạn hủy bỏ, thất thoát).

---

### 1.2.4. Nguồn 4: Kênh E-Commerce & Ứng Dụng Mobile App (Semi-Structured JSON Lines)
- **Bản chất**: Dữ liệu sự kiện hành vi người dùng (Clickstream) và đơn đặt hàng giao tận nhà qua Website/App TC Mart.
- **Mục tiêu nghiệp vụ**: Phân tích phễu chuyển đổi (Funnel Analysis), giỏ hàng bị bỏ quên (Abandoned Cart), và xây dựng chân dung khách hàng đa kênh (Customer 360).
- **Cấu trúc dữ liệu JSON Lines (`app_events_YYYYMMDD.jsonl`)**:
  ```json
  {
    "event_id": "evt_987213812739",
    "session_id": "sess_89123891",
    "user_id": "user_hn_0912345678",
    "customer_phone": "0912345678",
    "event_type": "ORDER_PLACED",
    "timestamp": "2026-10-18T14:32:15Z",
    "device_info": {
      "os": "iOS",
      "app_version": "3.4.1",
      "device_model": "iPhone 15 Pro"
    },
    "order_payload": {
      "online_order_id": "WEB_20261018_0089",
      "delivery_address": "Số 15 Cầu Giấy, Hà Nội",
      "delivery_province": "Hà Nội",
      "payment_method": "VNPAY_ONLINE",
      "total_amount": 420000.0,
      "voucher_code": "FREESHIP50K",
      "items": [
        {"product_id": "PROD_MILK_01", "sku": "SKU_8935001", "qty": 2, "price": 35000.0},
        {"product_id": "PROD_BEEF_02", "sku": "SKU_8935002", "qty": 1, "price": 350000.0}
      ]
    }
  }
  ```

---

### 1.2.5. Nguồn 5: Dịch Vụ Công & Ngoại Cảnh (External Public REST APIs)
- **Bản chất**: Các API công cộng cung cấp dữ liệu tham chiếu vĩ mô hàng ngày.
- **Các luồng API**:
  1. **Tỷ Giá Hối Đoái (Exchange Rates API)**:
     - Kéo tỷ giá tham chiếu chính thức lúc 8:00 sáng hàng ngày: `USD/VND`, `EUR/VND`, `CNY/VND`.
     - Phục vụ kiểm toán tỷ giá mà nhân viên thu ngân gõ trên màn hình POS khi khách thanh toán bằng ngoại tệ.
  2. **Dữ Liệu Khí Tượng / Thời Tiết (Weather API - Open-Meteo)**:
     - Cung cấp: Nhiệt độ trung bình, lượng mưa, độ ẩm theo tọa độ của từng siêu thị.
     - Phục vụ phân tích tương quan thời tiết: Mưa gió tác động thế nào đến lượng khách ghé siêu thị và doanh số đồ uống giải khát/hàng tươi sống.

---

## 1.3. Các Quy Tắc Nghiệp Vụ Đối Soát Chéo (Cross-Source Reconciliation Rules)

Đây là **trọng tâm kỹ thuật Data Engineering** giải quyết bài toán cốt lõi của doanh nghiệp bán lẻ:

### 1.3.1. Quy Tắc 1: Đối Soát Giao Dịch Thanh Toán (POS vs Fintech Settlement)
- **Điều kiện kết nối**: Cặp khóa `(order_id, payment_method)` hoặc `pos_reference_id = order_id`.
- **Tiêu chuẩn khớp hợp lệ (`MATCHED_CLEAN`)**:
  - Giao dịch tồn tại ở cả 2 hệ thống.
  - Số tiền thanh toán tại quầy `tender_amount_vnd` phải **bằng chính xác 100%** với `gross_amount` trên sao kê của cổng thanh toán:
    $$\Delta_{\text{Amount}} = |\text{tender\_amount\_vnd} - \text{gross\_amount}| = 0$$
- **Các trường hợp vi phạm cần cách ly (*Quarantine*)**:
  - `AMOUNT_MISMATCH`: Khớp mã giao dịch nhưng lệch số tiền (VD: POS ghi nhận 500,000 VND nhưng cổng chỉ trừ 450,000 VND).
  - `MISSING_IN_POS`: Giao dịch có trên sao kê ngân hàng nhưng không tìm thấy đơn hàng trên POS (nghi ngờ lỗi đường truyền POS rớt mạng không lưu bill).
  - `MISSING_IN_GATEWAY`: Thu ngân ấn xác nhận thành công trên POS nhưng cổng thanh toán không ghi nhận dòng tiền (nguy cơ gian lận thu ngân).

---

### 1.3.2. Quy Tắc 2: Kiểm Toán Chênh Lệch Tỷ Giá Ngoại Tệ (POS FX vs Central Bank FX)
- **Nghiệp vụ**: Khách nước ngoài mua sắm tại siêu thị có thể thanh toán bằng tiền mặt USD/CNY. Thu ngân nhập tỷ giá quy đổi tại quầy.
- **Công thức kiểm toán chênh lệch**:
  $$\text{Variance}_{\text{FX}} = \left| \frac{\text{POS Exchange Rate} - \text{Official API Rate}}{\text{Official API Rate}} \right| \times 100\%$$
- **Quy tắc xếp hạng giao dịch**:
  - $\text{Variance}_{\text{FX}} \le 1.5\%$: Hợp lệ (nằm trong biên độ chênh lệch mua bán ngoại tệ cho phép).
  - $1.5\% < \text{Variance}_{\text{FX}} \le 3.0\%$: Cảnh báo (*Warning / Review required*).
  - $\text{Variance}_{\text{FX}} > 3.0\%$: **Nghi vấn gian lận tỷ giá (`SUSPICIOUS_FX`)** $\rightarrow$ Cách ly vào Quarantine để phòng thanh tra nội bộ kiểm tra.

---

### 1.3.3. Quy Tắc 3: Đối Soát Nhập Kho & Hao Hụt (Purchase Order vs Goods Receipt Note)
- **Nghiệp vụ**: Đối soát số lượng hàng thực nhận tại kho (`accepted_qty`) với số lượng siêu thị đặt mua (`ordered_qty`).
- **Chỉ số tỷ lệ hoàn tất đơn hàng nhập (Supplier Fulfillment Rate)**:
  $$\text{Fill Rate} = \frac{\sum \text{accepted\_qty}}{\sum \text{ordered\_qty}} \times 100\%$$
- **Chỉ số tỷ lệ hàng lỗi/hỏng (Defect / Damaged Rate)**:
  $$\text{Damage Rate} = \frac{\sum \text{rejected\_qty}}{\sum \text{delivered\_qty}} \times 100\%$$
- Nếu $\text{Damage Rate} > 5\%$ đối với hàng công nghệ phẩm hoặc $> 10\%$ đối với hàng tươi sống $\rightarrow$ Gắn cờ cảnh báo năng lực nhà cung cấp (`SUPPLIER_QUALITY_ALERT`).

---

### 1.3.4. Quy Tắc 4: Hợp Nhất Chân Dung Khách Hàng Đa Kênh (Customer 360 Resolution)
- **Quy tắc định danh**: Số điện thoại chuẩn hóa (E.164: chuyển đổi `0912...` thành `+84912...`) là khóa định danh khách hàng trên toàn chuỗi.
- **Hợp nhất**:
  - Nếu khách hàng đã có thẻ thành viên tại quầy POS (`Customers.phone`) và sau đó tải App đặt hàng online (`user_id` có cùng SĐT) $\rightarrow$ Hợp nhất thành 01 bản ghi duy nhất trong `Dim_Customer` tầng Silver với thuộc tính `is_omnichannel_customer = TRUE`.
  - Doanh thu của khách hàng được tính gộp cả 2 kênh để xếp hạng thẻ thành viên (Silver, Gold, Platinum).

---

## 1.4. Tổng Kết Tác Động Đến Đồ Án Tốt Nghiệp

Việc đặc tả 5 nguồn dữ liệu và 4 bộ quy tắc đối soát chéo trên đã giải quyết trọn vẹn:
1. **Độ dày dữ liệu**: Dữ liệu không còn đơn điệu là bảng hóa đơn SQL mà có sự tương tác, cọ xát giữa các hệ thống thực tế.
2. **Kỹ thuật xử lý đa dạng**: Đòi hỏi PySpark phải thực hiện các kỹ thuật từ bóc tách JSON, đọc Excel/CSV lộn xộn, thực hiện Outer Join đối soát chéo, lọc ngoại lệ tỷ giá đến hợp nhất Master Data.
3. **Giá trị phân tích vượt trội**: Cung cấp bức tranh toàn diện cho ban lãnh đạo siêu thị về Doanh thu, Thất thoát tài chính, Chuỗi cung ứng và Hành vi người tiêu dùng.
