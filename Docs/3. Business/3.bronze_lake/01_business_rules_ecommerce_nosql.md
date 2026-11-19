# 1. Đặc Tả Nghiệp Vụ: Kênh E-Commerce, Sự Kiện Mobile App & Customer 360 (NoSQL Semi-Structured Processing)

Tài liệu này quy định chi tiết nghiệp vụ, cấu trúc dữ liệu bán cấu trúc (Semi-Structured JSON / JSON Lines), các quy tắc bóc tách mảng lồng nhau (Flattening) và thuật toán hợp nhất định danh khách hàng đa kênh (Customer 360 / Identity Resolution) của chuỗi siêu thị TC MART.

---

## 1.1. Bối Cảnh Nghiệp Vụ & Động Lực

Bên cạnh kênh bán lẻ trực tiếp tại quầy siêu thị (In-Store POS), TC MART vận hành nền tảng thương mại điện tử đa kênh gồm **Website và Ứng dụng di động (TC Mart Mobile App)** phục vụ giao hàng tận nhà (Home Delivery) và mô hình mua trước - nhận tại quầy (BOPIS - Buy Online, Pick Up In Store).

### 1.1.1. Thách thức kỹ thuật của dữ liệu bán cấu trúc (Semi-Structured):
1. **Cấu trúc không cố định (Schema Flexibility / Evolution)**: 
   - Dữ liệu sự kiện hành vi người dùng (Clickstream) và giỏ hàng online thay đổi liên tục theo từng phiên bản app.
   - Thông tin thiết bị di động (`device_info`), mảng danh sách mặt hàng (`items`), và dữ liệu vị trí giao hàng (`location`) được lưu trữ dưới dạng các cấu trúc lồng nhau (Nested JSON Structs & Arrays).
   - Kho dữ liệu quan hệ truyền thống (RDBMS) không thể bóc tách hiệu quả nếu không có tầng Data Lakehouse.
2. **Sự rời rạc trong nhận diện khách hàng (Data Silo & Customer Identity Fragmentation)**:
   - Một khách hàng có thể mua sắm trực tiếp tại siêu thị (được lưu trong SQL Server POS `Customers`) nhưng khi tải Mobile App lại sử dụng tài khoản Google/Apple hoặc đăng ký qua số điện thoại.
   - Doanh nghiệp cần một **Chân dung Khách hàng Đa kênh Hợp nhất (Customer 360 Single View)** để cộng gộp điểm thưởng, xếp hạng thành viên trung thành và tính toán chính xác Giá trị vòng đời khách hàng (Customer Lifetime Value - CLV).
3. **Phân tích hành vi & Tỷ lệ bỏ quên giỏ hàng (Cart Abandonment Rate)**:
   - Đo lường có bao nhiêu khách hàng thêm sản phẩm vào giỏ hàng (`ADD_TO_CART`) nhưng thoát app mà không thanh toán (`ABANDON_CART`) để bộ phận Marketing gửi voucher kích cầu.

---

## 1.2. Đặc Tả Cấu Trúc Dữ Liệu Sự Kiện (JSON Lines Specification)

Dữ liệu sự kiện từ Mobile App & Web Server được đẩy định kỳ theo từng lô vào thư mục tiếp nhận dưới dạng file JSON Lines:
- **Tên file quy chuẩn**: `app_events_YYYYMMDD_<batch_id>.jsonl`
- **Định dạng**: UTF-8, mỗi dòng là một đối tượng JSON hợp lệ (Valid JSON Object).

### 1.2.1. Cấu trúc JSON mẫu (Event Schema):
```json
{
  "event_id": "EVT_20261018_9823145",
  "session_id": "SESS_HN_0912345678_001",
  "user_id": "USR_ONLINE_88129",
  "customer_phone": "0912345678",
  "customer_email": "nguyen.van.a@gmail.com",
  "event_type": "ORDER_PLACED",
  "event_timestamp": "2026-10-18T14:32:15Z",
  "channel": "MOBILE_APP",
  "device_info": {
    "os": "iOS",
    "os_version": "17.4.1",
    "device_model": "iPhone 15 Pro",
    "app_version": "3.4.0",
    "ip_address": "113.190.234.12"
  },
  "cart_summary": {
    "total_items_count": 3,
    "cart_value": 450000.0
  },
  "order_payload": {
    "online_order_code": "ONL-20261018-0089",
    "delivery_address": "Số 15 Cầu Giấy, Phường Quan Hoa, Quận Cầu Giấy",
    "delivery_province": "Hà Nội",
    "delivery_district": "Cầu Giấy",
    "recipient_name": "Nguyễn Văn A",
    "recipient_phone": "0912345678",
    "payment_method": "VNPAY_ONLINE",
    "subtotal_amount": 450000.0,
    "discount_amount": 50000.0,
    "shipping_fee": 20000.0,
    "total_amount": 420000.0,
    "voucher_code": "FREESHIP50K",
    "items": [
      {
        "line_no": 1,
        "product_id": 105,
        "sku": "SKU_89350012",
        "product_name": "Sữa tươi tiệt trùng Vinamilk 1L",
        "quantity": 2,
        "unit_price": 35000.0,
        "line_total": 70000.0
      },
      {
        "line_no": 2,
        "product_id": 214,
        "sku": "SKU_89350024",
        "product_name": "Thịt ba chỉ bò Úc Pacow 500g",
        "quantity": 1,
        "unit_price": 380000.0,
        "line_total": 380000.0
      }
    ]
  }
}
```

### 1.2.2. Các loại sự kiện (`event_type`):
1. `APP_OPEN`: Khách hàng mở ứng dụng, ghi nhận thông tin thiết bị và phiên làm việc.
2. `PRODUCT_VIEW`: Khách hàng xem trang chi tiết của một sản phẩm.
3. `ADD_TO_CART`: Khách hàng thêm sản phẩm vào giỏ hàng.
4. `ABANDON_CART`: Phiên làm việc kết thúc (timeout 30 phút không tương tác) trong khi giỏ hàng vẫn còn sản phẩm.
5. `ORDER_PLACED`: Khách hàng nhấn nút đặt hàng thành công, sinh ra mã `online_order_code` và mảng `items`.

---

## 1.3. Quy Tắc Bóc Tách Cấu Trúc Lồng Nhau (Semi-Structured Flattening Rules)

Tại tầng **Silver Zone**, PySpark tiến hành phân tách đối tượng JSON bán cấu trúc thành các bảng quan hệ sạch:

### 1.3.1. Bảng 1: Đơn Hàng Online Phẳng (`silver.ecommerce_orders`)
- Bóc tách cấp độ đơn hàng (Order Grain - 1 dòng = 1 đơn hàng online):
  - `online_order_code` (Primary Key).
  - `event_id`, `session_id`, `event_timestamp`.
  - `channel` (`MOBILE_APP`, `WEBSITE`).
  - `customer_phone_normalized` (Số điện thoại sau khi chuẩn hóa E.164).
  - `device_os`, `device_model`, `app_version` (Bóc từ struct `device_info`).
  - `subtotal_amount`, `discount_amount`, `shipping_fee`, `total_amount`.
  - `voucher_code`, `payment_method`.
  - `delivery_province`, `delivery_district`.

### 1.3.2. Bảng 2: Chi Tiết Món Hàng Online (`silver.ecommerce_order_items`)
- Bóc tách cấp độ mặt hàng (Line Item Grain - 1 dòng = 1 sản phẩm):
  - Áp dụng toán tử `explode(order_payload.items)` trong PySpark.
  - Các cột: `online_order_code`, `line_no`, `product_id`, `sku`, `product_name`, `quantity`, `unit_price`, `line_total`.
  - Quy tắc kiểm tra tính hợp lý toán học:
    $$\text{line\_total} = \text{quantity} \times \text{unit\_price}$$
    $$\sum \text{line\_total} = \text{subtotal\_amount}$$

### 1.3.3. Bảng 3: Sự Kiện Bỏ Rơi Giỏ Hàng (`silver.ecommerce_cart_abandonment`)
- Lọc các sự kiện `event_type = 'ABANDON_CART'`.
- Lưu trữ: `session_id`, `customer_phone_normalized`, `cart_value`, `total_items_count`, `event_timestamp`.
- Chỉ số tỷ lệ bỏ quên giỏ hàng (Cart Abandonment Rate):
  $$\text{Abandonment Rate} = \frac{\text{Count}(\text{ABANDON\_CART})}{\text{Count}(\text{ADD\_TO\_CART})} \times 100\%$$

---

## 1.4. Thuật Toán Hợp Nhất Chân Dung Khách Hàng (Customer 360 / Identity Resolution)

Đây là **bài toán Master Data Management (MDM)** cốt lõi chứng minh giá trị của Data Lakehouse:

### 1.4.1. Quy Chuẩn Hóa Số Điện Thoại (E.164 Format)
Số điện thoại tại Việt Nam thường được nhập theo nhiều định dạng khác nhau:
- `0912345678` (Đầu số 0 truyền thống)
- `+84912345678` (Chuẩn quốc tế E.164)
- `84912345678` (Thiếu dấu cộng)
- `0912.345.678` hoặc `0912 345 678` (Có dấu chấm hoặc khoảng trắng)

**Quy tắc chuẩn hóa**:
1. Loại bỏ toàn bộ ký tự không phải số: `regex_replace(phone, "[^0-9]", "")`.
2. Nếu chuỗi bắt đầu bằng `0`, thay bằng `+84`.
3. Nếu chuỗi bắt đầu bằng `84` (không có dấu `+`), thêm `+` vào đầu.
4. Kiểm tra độ dài hợp lệ (11 hoặc 12 ký tự gồm cả mã quốc gia `+84`). Bản ghi không đúng cấu trúc sẽ bị đẩy vào Quarantine.

### 1.4.2. Ma Trận Ghép Nối Định Danh (Identity Matching Logic)
Thực hiện phép Full Outer Join giữa:
- **Tập khách hàng Offline**: Bảng `Customers` từ CSDL SQL Server POS.
- **Tập khách hàng Online**: Các sự kiện từ Mobile App có chứa `customer_phone`.

```
                    ┌───────────────────────────────┐
                    │  Customer 360 Match Engine    │
                    │   (Join on Normalized Phone)  │
                    └───────────────┬───────────────┘
                                    │
            ┌───────────────────────┼───────────────────────┐
            │                       │                       │
   ┌────────▼────────┐     ┌────────▼────────┐     ┌────────▼────────┐
   │ Có trên POS VÀ  │     │  Chỉ có tại     │     │   Chỉ có trên   │
   │  Có trên Online │     │  Quầy POS       │     │   App Online    │
   └────────┬────────┘     └────────┬────────┘     └────────┬────────┘
            │                       │                       │
            ▼                       ▼                       ▼
    is_omnichannel = 1      is_omnichannel = 0      is_omnichannel = 0
    (Khách Đa Kênh Cao Cấp) (Khách Thuần Offline)   (Khách Thuần Online)
            │                       │                       │
            └───────────────────────┼───────────────────────┘
                                    ▼
                         Cộng gộp Doanh số (CLV)
                       = Offline Sales + Online Sales
```

### 1.4.3. Phân Hạng Khách Hàng Sau Hợp Nhất (Unified Loyalty Tier)
Tổng chi tiêu tích lũy toàn chuỗi (Total Lifetime Spend):
$$\text{CLV} = \sum \text{POS Order Amount} + \sum \text{Online Order Amount}$$

- $\text{CLV} < 5,000,000 \text{ VND}$: **STANDARD**
- $5,000,000 \le \text{CLV} < 20,000,000 \text{ VND}$: **SILVER**
- $20,000,000 \le \text{CLV} < 50,000,000 \text{ VND}$: **GOLD**
- $\text{CLV} \ge 50,000,000 \text{ VND}$: **PLATINUM**

---

## 1.5. Kiến Trúc Lưu Trữ & Tiêu Chí Nghiệm Thu

1. **Bronze Zone**: `s3a://tcmart-bronze/ecommerce_logs/year=YYYY/month=MM/day=DD/*.jsonl`
2. **Silver Zone**:
   - `silver.ecommerce_orders` & `silver.ecommerce_order_items`
   - `silver.dim_customer_360` (Bảng khách hàng hợp nhất đa kênh)
3. **Gold Zone**:
   - `gold.DIM_CUSTOMER`: Cập nhật cờ `is_omnichannel_customer`, `loyalty_tier_unified`, `total_lifetime_spend`.
   - `gold.FACT_OMNISALES`: Tổng hợp doanh thu đa kênh (Channel = Offline vs Online).
