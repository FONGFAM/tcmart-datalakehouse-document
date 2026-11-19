# 1. Chi Tiết Các Miền Nghiệp Vụ Bán Lẻ (Retail POS Domains) — TC MART

> Status: IMPLEMENTED/PARTIAL
> Verified against: integration/lakehouse-baseline/6b14d52
> Last verified: 2026-11-03

> **Scope note:** DDL POS hiện tại xác minh 16 bảng nguồn. Các quy tắc nghiệp
> vụ bên dưới là contract; cột hoặc enforcement chỉ được xem là implemented
> khi xuất hiện trong DDL/job/test tương ứng.

Tài liệu này đặc tả chi tiết 5 miền nghiệp vụ cốt lõi của chuỗi siêu thị TC MART, đóng vai trò làm tài liệu tham chiếu nghiệp vụ khi xây dựng các Data Marts và bảng Dimension/Fact trong Data Lakehouse.

---

## 1.1. Miền Tổ Chức & Chi Nhánh (Store & Organization Domain)

### 1.1.1. Cấu Trúc Cửa Hàng (`STORE`)
- Chuỗi siêu thị vận hành tại các trung tâm đô thị lớn thuộc 3 miền:
  - **Miền Bắc**: Hà Nội (Hoàn Kiếm, Cầu Giấy, Đống Đa), Hải Phòng (Lê Chân).
  - **Miền Trung**: Đà Nẵng (Hải Châu).
  - **Miền Nam**: TP.HCM (Quận 1, Gò Vấp), Cần Thơ (Ninh Kiều), Bình Dương (Thủ Dầu Một), Đồng Nai (Biên Hòa).
- Trạng thái cửa hàng: `ACTIVE` (đang vận hành), `INACTIVE` (đã đóng cửa/bảo trì).

Mapping kiểm chứng: 16 bảng POS được khai báo tại
`infra/sources/init-scripts/sqlserver/01_tao_bang_ban_le_pos.sql`; extractor
POS là `src/jobs/extract/ExtractPosToRaw.py` và
`src/jobs/extract/ExtractPosIncremental.py`. Những trường không có trong DDL
không được coi là source contract đã triển khai.

### 1.1.2. Nhân Sự & Vai Trò (`EMPLOYEES`)
- Nhân sự gắn liền với một cửa hàng cụ thể (`store_id`), bao gồm 5 chức danh chính:
  - `CASHIER`: Thu ngân trực tiếp tạo đơn hàng và nhận thanh toán tại quầy.
  - `STORE_MANAGER`: Cửa hàng trưởng chịu trách nhiệm doanh số và xuất nhập kho.
  - `SUPERVISOR`: Giám sát ca làm việc, duyệt chốt ca và xử lý sự cố.
  - `SALES`: Nhân viên tư vấn bán hàng.
  - `INVENTORY`: Thủ kho quản lý kiểm kê và xuất nhập hàng.

---

## 1.2. Miền Danh Mục Hàng Hóa & Đóng Gói (Product & Inventory Domain)

### 1.2.1. Cây Danh Mục & Nhà Cung Cấp
- **Danh mục (`CATEGORY`)**: Phân loại theo 7 nhóm ngành hàng tiêu dùng nhanh (FMCG):
  1. Đồ uống (Nước giải khát, bia, sữa chua uống).
  2. Thực phẩm khô (Gạo, mì gói, gia vị).
  3. Bánh kẹo (Bánh ngọt, socola, snack).
  4. Hóa mỹ phẩm (Bột giặt, dầu gội, nước rửa chén).
  5. Gia dụng (Đồ dùng nhà bếp, hộp nhựa).
  6. Chăm sóc cá nhân (Sữa tắm, kem đánh răng).
  7. Đồ dùng trẻ em (Tã bỉm, bình sữa).
- **Nhà cung cấp (`SUPPLIER`)**: Quản lý thông tin nhà phân phối, mã số thuế và hợp đồng cung ứng.

### 1.2.2. Quy Cách Đóng Gói & Tỷ Lệ Quy Đổi (`PRODUCT_BARCODE`)
- Một mặt hàng (`PRODUCT`) có thể lưu hành dưới nhiều mã vạch đại diện cho các quy cách đóng gói khác nhau:
  - `PIECE`: Đơn vị cái/chai lẻ (Hệ số quy đổi = 1.0).
  - `BOX`: Hộp/lốc gồm nhiều cái (Hệ số quy đổi = 6.0).
  - `CARTON`: Thùng hàng đóng gói lớn (Hệ số quy đổi = 24.0).
- **Ý nghĩa Lakehouse**: Cho phép phân tích doanh số theo sản phẩm gốc mà không bị lệch dữ liệu giữa bán lẻ từng lon và bán theo thùng.

---

## 1.3. Miền Quầy Bán Hàng & Ca Thu Ngân (POS Checkout & Shift Domain)

### 1.3.1. Ca Làm Việc Thu Ngân (`CASHIER_SHIFT`)
- Mỗi giao dịch POS phải thuộc về một ca làm việc cụ thể (`shift_id`).
- Mỗi ca kéo dài tiêu chuẩn 8 giờ làm việc, gắn với một nhân viên thu ngân và một chi nhánh.
- Dữ liệu ca làm việc là cơ sở để phân tích năng suất nhân viên (*Cashier Performance*) và đối soát dòng tiền mặt.

### 1.3.2. Quy Trình Bán Hàng Tại Quầy (`ORDERS` & `ORDER_DETAIL`)
- Khách hàng chọn hàng -> Thu ngân quét mã vạch sản phẩm.
- Hệ thống tự động tra cứu giá bán lẻ có hiệu lực tại cửa hàng (`PRICE_BOOK`).
- Nhập mã voucher nếu khách hàng cung cấp -> Hệ thống tính toán chiết khấu.
- Tính toán tổng tiền phải thanh toán -> Chuyển sang bước thanh toán.

---

## 1.4. Miền Phương Thức Thanh Toán (Payment Domain)

### 1.4.1. Đa Dạng Hình Thức Thanh Toán (`PAYMENT_METHOD` & `ORDER_PAYMENT`)
Chuỗi siêu thị hỗ trợ 8 phương thức thanh toán linh hoạt:
1. `CASH`: Tiền mặt truyền thống.
2. `CARD_VISA`: Thẻ thanh toán quốc tế Visa.
3. `CARD_MASTER`: Thẻ thanh toán quốc tế MasterCard.
4. `BANK_TRANSFER`: Chuyển khoản ngân hàng qua cổng VNPay.
5. `E_WALLET_MOMO`: Ví điện tử MoMo.
6. `E_WALLET_ZALO`: Ví điện tử ZaloPay.
7. `QR_CODE`: Quét mã QR tĩnh/động tại quầy (VNPAY-QR).
8. `POINT`: Sử dụng điểm thưởng tích lũy của khách hàng thành viên.

### 1.4.2. Đa Tiền Tệ & Quy Đổi
- Cho phép thanh toán nhiều loại tiền tệ (mặc định VND), lưu trữ `currency_code`, `exchange_rate`, `tender_amount_original` và số tiền quy chuẩn `tender_amount_vnd`.
- **Ý nghĩa Lakehouse**: Cung cấp góc nhìn phân tích xu hướng thanh toán không dùng tiền mặt (Cashless Payment Adoption) của người tiêu dùng.

---

## 1.5. Miền Khách Hàng & Chiến Dịch Khuyến Mãi (Customer, Loyalty & Promotion)

### 1.5.1. Hồ Sơ Khách Hàng 360 (`CUSTOMERS`)
- Lưu trữ thông tin nhân khẩu học: Độ tuổi, giới tính, vùng địa lý thường mua sắm.
- Phân khúc khách hàng phục vụ bài toán **RFM Analysis**:
  - **Recency (R)**: Thời gian từ lần mua hàng gần nhất đến hiện tại.
  - **Frequency (F)**: Tần suất mua hàng trong một khoảng thời gian (tháng/quý/năm).
  - **Monetary (M)**: Tổng số tiền khách hàng đã chi tiêu tại chuỗi siêu thị.

### 1.5.2. Chương Trình Loyalty & Lịch Sử Tích Điểm (`LOYALTY_POINT_HISTORY`)
- Ghi nhận lịch sử cộng điểm (`EARN`) khi mua hàng thành công và trừ điểm (`REDEEM`) khi đổi quà hoặc trừ tiền trực tiếp trên hóa đơn.

### 1.5.3. Quản Lý Voucher & ROI Khuyến Mãi (`VOUCHER`)
- Đánh giá tỷ lệ sử dụng voucher (`usage_limit` vs số đơn thực tế áp dụng).
- Đánh giá mức độ kích cầu: Khách hàng dùng voucher có xu hướng mua giỏ hàng giá trị lớn hơn khách hàng không dùng voucher hay không (*Average Basket Size comparison*).
