# 1. Business Rules Common — Chuỗi Siêu Thị TC MART

> Status: PARTIAL
> Verified against: integration/lakehouse-baseline/6b14d52
> Last verified: 2026-11-03

Tài liệu này là **bộ luật gốc nghiệp vụ** của dự án TC MART Data Lakehouse. Áp dụng bắt buộc cho **mọi pipeline ETL/ELT, mô hình dữ liệu (Data Models), báo cáo phân tích và mọi thành viên/AI** tham gia phát triển.

---

## 1.1. Bối Cảnh Hệ Thống Nghiệp Vụ (Business Context)

TC MART là chuỗi bán lẻ siêu thị quy mô toàn quốc hoạt động đa chi nhánh. Hệ thống xử lý dòng giao dịch bán lẻ tại quầy (Point of Sale - POS) theo thời gian thực và ghi nhận vào cơ sở dữ liệu OLTP nguồn (`retail_pos_db`).

Dữ liệu từ hệ thống nguồn phải được đưa về Data Lakehouse nhằm phục vụ các bài toán:
1. Phân tích doanh số, hiệu quả hoạt động theo cửa hàng, ca thu ngân, ngành hàng.
2. Quản trị vòng quay hàng tồn kho, cảnh báo thiếu hàng/tồn kho quá mức.
3. Phân khúc khách hàng (RFM Segmentation), đánh giá mức độ gắn bó (Loyalty).
4. Đo lường hiệu quả các chiến dịch khuyến mãi (Voucher ROI).

---

## 1.2. Quy Tắc Toàn Vẹn Dữ Liệu Giao Dịch Bán Hàng (POS Transaction Rules)

### 1.2.1. Cấu Trúc Giao Dịch Chuẩn
Mỗi giao dịch bán lẻ hoàn tất (`status = 'COMPLETED'`) bắt buộc phải có đầy đủ 3 thành phần liên kết chặt chẽ:
1. **Thông tin đầu phiếu (Order Header - `ORDERS`)**: Ghi nhận thời gian, cửa hàng, thu ngân, khách hàng (nếu có), voucher (nếu có), ca làm việc và các giá trị tổng tài chính.
2. **Chi tiết danh mục hàng hóa (Order Details - `ORDER_DETAIL`)**: Tối thiểu 1 mặt hàng, ghi nhận số lượng, đơn giá bán, chiết khấu dòng hàng và thành tiền dòng hàng.
3. **Thanh toán (Order Payment - `ORDER_PAYMENT`)**: Tối thiểu 1 phương thức thanh toán, ghi nhận số tiền thanh toán thực tế quy đổi theo đồng tiền cơ sở (VND).

### 1.2.2. Quy Tắc Toàn Vẹn Toán Học Bắt Buộc (Mathematical Integrity Rule)
Hệ thống Data Lakehouse khi kiểm định dữ liệu (Data Quality) phải áp dụng công thức sau làm điều kiện tiên quyết:

$$\text{Line Total} = (\text{Quantity} \times \text{Unit Price}) - \text{Discount Amount}$$

$$\text{Order Subtotal} = \sum (\text{Quantity} \times \text{Unit Price})$$

$$\text{Order Discount Amount} = \sum (\text{Discount Amount của từng dòng})$$

$$\text{Order Total Amount} = \text{Order Subtotal} - \text{Order Discount Amount} = \sum (\text{Line Total})$$

$$\sum (\text{Order Payment Tender Amount VND}) = \text{Order Total Amount}$$

> **Quy tắc Lakehouse**: Bất kỳ bản ghi đơn hàng nào vi phạm quy tắc cân bằng toán học trên sẽ bị coi là **Dữ liệu lỗi (Corrupted / Bad Data)**, được chuyển vào vùng cách ly (*Quarantine Area*) để điều tra và không được nạp trực tiếp vào Gold Layer.

---

## 1.3. Quy Tắc Định Giá & Khuyến Mãi (Pricing & Discount Rules)

### 1.3.1. Chính Sách Giá Theo Chi Nhánh (`PRICE_BOOK`)
- Giá bán sản phẩm là giá biến động theo từng cửa hàng (`store_id`) và theo mốc thời gian (`effective_from` đến `effective_to`).
- Một sản phẩm tại một cửa hàng tại một thời điểm chỉ có duy nhất **01 giá bán lẻ có hiệu lực** (`effective_to IS NULL` hoặc `order_date BETWEEN effective_from AND effective_to`).
- Khi phát sinh đơn hàng, `unit_price` trong `ORDER_DETAIL` phải khớp với giá bán lẻ có hiệu lực của cửa hàng đó tại thời điểm xuất hóa đơn.

### 1.3.2. Quy Tắc Áp Dụng Mã Giảm Giá (`VOUCHER`)
- Voucher có hai hình thức:
  - Giảm theo phần trăm (`PERCENT`): Giảm $X\%$ trên tổng giá trị hàng, nhưng không vượt quá hạn mức tối đa `max_discount_amount`.
  - Giảm theo số tiền cố định (`FIXED_AMOUNT`): Giảm trực tiếp $Y$ VNĐ.
- Điều kiện hợp lệ: `order_subtotal >= min_order_value`, trạng thái `status = 'ACTIVE'`, và `order_date` nằm trong khoảng `[start_date, end_date]`.
- Giảm giá của toàn đơn hàng được phân bổ tỷ lệ thuận vào từng dòng sản phẩm trong `ORDER_DETAIL` để phục vụ phân tích lợi nhuận biên (*Gross Margin*) từng sản phẩm chính xác.

---

## 1.4. Quy Tắc Khách Hàng & Chương Trình Điểm Thưởng (Customer & Loyalty Rules)

### 1.4.1. Định Danh Khách Hàng
- Khách hàng có thể là **Khách vãng lai** (`customer_id IS NULL` trong đơn hàng) hoặc **Khách hàng thành viên** (`customer_id` có giá trị).
- Mỗi khách hàng định danh duy nhất qua `customer_code` và số điện thoại (`phone`).

### 1.4.2. Tích & Tiêu Điểm Thưởng (`LOYALTY_POINT_HISTORY`)
- **Tỷ lệ tích điểm chuẩn**: Mỗi $1,000$ VNĐ giá trị thanh toán thực tế (`total_amount`) của khách hàng thành viên được quy đổi thành $1$ điểm thưởng (`EARN`).
- **Cập nhật số dư điểm**: `loyalty_point_balance` trong bảng `CUSTOMERS` phải luôn bằng tổng điểm tích lũy trừ đi tổng điểm đã tiêu trong lịch sử:
  $$\text{Current Balance} = \sum (\text{points\_change của giao dịch EARN}) - \sum (\text{points\_change của giao dịch REDEEM})$$

---

## 1.5. Quy Tắc Quản Lý Tồn Kho (Inventory Rules)

### 1.5.1. Quản Lý Số Lượng
Mỗi bản ghi tồn kho được định danh bởi cặp khóa `(store_id, product_id)`:
- `quantity_on_hand`: Số lượng thực tế có trong kho cửa hàng.
- `quantity_reserved`: Số lượng đã được giữ trước cho đơn đặt hàng.
- `quantity_available` (Khả dụng): $\text{quantity\_on\_hand} - \text{quantity\_reserved}$.
- Không cho phép `quantity_on_hand < 0`. Nếu xảy ra, đây là dấu hiệu của sai lệch tồn kho vật lý (âm kho nghiệp vụ).

### 1.5.2. Ngưỡng Đặt Hàng Lại (Reorder Level)
- Khi `quantity_on_hand <= reorder_level`, hệ thống báo cáo cần kích hoạt cảnh báo tái nhập hàng (*Inventory Replenishment Alert*).

---

## 1.6. Quy Tắc Ca Làm Việc & Tiền Mặt Thu Ngân (Cashier Shift Rules)

- Mỗi ca thu ngân (`CASHIER_SHIFT`) được mở với số tiền mặt đầu ca (`opening_cash`).
- Cuối ca, thu ngân thực hiện kiểm đếm tiền mặt thực tế (`closing_cash`).
- **Chênh lệch thu ngân (Cash Variance)**:
  $$\text{variance\_amount} = \text{closing\_cash} - (\text{opening\_cash} + \sum \text{Tiền mặt thu từ đơn hàng trong ca})$$
- `variance_amount = 0`: Cân bằng hoàn hảo.
- `variance_amount <> 0`: Thừa/thiếu tiền mặt trong ca, cần kiểm toán.

---

## 1.7. Tiêu Chuẩn Chất Lượng Dữ Liệu Lakehouse (Data Quality Thresholds)

Khi dữ liệu được chuyển đổi từ Bronze sang Silver/Gold Layer:
1. **Tính Duy Nhất (Uniqueness)**: Khóa chính của các bảng thực thể (`order_id`, `product_id`, `store_id`, `customer_id`) phải là duy nhất 100%, không trùng lặp.
2. **Tính Hợp Lệ Của Khóa Ngoại (Referential Integrity)**: Mọi khóa ngoại trỏ từ bảng Fact (như `Orders`, `Inventory`) đến Dimension (`Store`, `Product`, `Customer`) phải tồn tại trong Dimension tương ứng. Nếu thiếu, Dimension phải tạo bản ghi dự phòng `Unknown / Unassigned` (Key = -1).
3. **Dữ Liệu Ngày Tháng (Temporal Validity)**: `order_date <= CURRENT_TIMESTAMP`, `birth_date <= CURRENT_DATE`.
4. **Xử Lý Dữ Liệu Lỗi (Data Quarantine)**: Bản ghi không đạt tiêu chuẩn được gắn nhãn `is_quarantine = true` và lưu riêng để phân tích nguyên nhân gốc (*Root Cause Analysis*).

---

## 1.8. Mapping Business Rule với Implementation hiện tại

| Business rule | Source/DQ implementation | Test | Status |
|---|---|---|---|
| Quantity > 0 | `src/shared/config_data_quality.yml` và transform validation | `tests/unit/test_data_quality_config.py` | IMPLEMENTED |
| Order total balance | `src/jobs/transform/CleanseAndValidateData.py` | `tests/unit/test_reconciliation_logic.py`, `tests/unit/test_receipt_balance_validation.py` | PARTIAL |
| Referential integrity | Gold lookup/unknown-member logic trong jobs load | Chưa có test đầy đủ cho mọi fact/dimension | PARTIAL |
| Price book validity | Chưa có enforcement đầy đủ trong DQ config | Chưa có test tương ứng | PLANNED |
| Loyalty balance | Chưa có enforcement đầy đủ trong pipeline hiện tại | Chưa có test tương ứng | PLANNED |
| Temporal validity | Chưa có rule đầy đủ cho mọi bảng | Chưa có test tương ứng | PLANNED |

Baseline hiện có 13 DQ rules cấu hình và một nhóm reconciliation lõi; không được
diễn giải thành việc toàn bộ business rules ở các mục trên đã được enforce.
