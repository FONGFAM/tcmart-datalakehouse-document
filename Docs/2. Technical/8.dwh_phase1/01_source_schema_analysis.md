# 1. Source Schema Analysis - TC MART RETAIL POS

## 1.1. A. Database Engine
- **Nguồn (Source):** Microsoft SQL Server 2022 (T-SQL). Database: `retail_pos_db`.
- **Đích (Core DWH):** ClickHouse (Data Lakehouse Gold Zone).

## 1.2. B. Bức Tranh Tổng Thể (Source Schema)
Hệ thống OLTP hiện tại được thiết kế chuẩn mực với 16 bảng, phục vụ toàn bộ quy trình bán lẻ tại quầy (POS), quản lý kho, chính sách giá, nhân sự và chăm sóc khách hàng.

## 1.3. C. Danh Sách 16 Bảng Source
1. `STORE` (Cửa hàng)
2. `EMPLOYEES` (Nhân viên)
3. `CASHIER_SHIFT` (Ca làm việc)
4. `CATEGORY` (Danh mục)
5. `SUPPLIER` (Nhà cung cấp)
6. `PRODUCT` (Sản phẩm)
7. `PRODUCT_BARCODE` (Mã vạch)
8. `INVENTORY` (Tồn kho)
9. `PRICE_BOOK` (Chính sách giá)
10. `CUSTOMERS` (Khách hàng)
11. `LOYALTY_POINT_HISTORY` (Lịch sử điểm)
12. `VOUCHER` (Khuyến mãi)
13. `ORDERS` (Header đơn hàng)
14. `ORDER_DETAIL` (Chi tiết đơn hàng)
15. `PAYMENT_METHOD` (Phương thức thanh toán)
16. `ORDER_PAYMENT` (Lịch sử thanh toán)

## 1.4. D & E. PK/FK và Relationships
- Các bảng sử dụng `ID` dạng `INT` hoặc `BIGINT` tự tăng (`IDENTITY(1,1)`) làm Primary Key.
- Khóa ngoại (FK) được ràng buộc chặt chẽ:
  - `ORDERS` -> `STORE`, `EMPLOYEES`, `CUSTOMERS`, `VOUCHER`, `CASHIER_SHIFT`.
  - `ORDER_DETAIL` -> `ORDERS`, `PRODUCT`.
  - `ORDER_PAYMENT` -> `ORDERS`, `PAYMENT_METHOD`.
  - `PRODUCT` -> `CATEGORY`, `SUPPLIER`.
  - `PRODUCT_BARCODE` -> `PRODUCT` (Quan hệ N-1).
  - `INVENTORY` -> `STORE`, `PRODUCT`.
  - `CASHIER_SHIFT` -> `STORE`, `EMPLOYEES`.
  - `LOYALTY_POINT_HISTORY` -> `CUSTOMERS`, `ORDERS` (Có thể NULL).

## 1.5. F. Các Column Quan Trọng
- `ORDERS.discount_amount`: Giảm giá tổng toàn đơn hàng.
- `ORDER_DETAIL.discount_amount`: Giảm giá trực tiếp trên line item.
- `ORDER_PAYMENT.tender_amount_vnd`: Số tiền khách trả thực tế.
- `PRICE_BOOK.effective_from` / `effective_to`: Lịch sử áp dụng giá bán lẻ.
- `INVENTORY.quantity_on_hand`: Tồn kho hiện tại.

## 1.6. G. Những Điểm Chưa Rõ / Cần Quyết Định Trước Khi Xây Dựng Core DWH
1. **PRODUCT_BARCODE (1 Product có nhiều Barcode):**
   *Hạn chế:* Việc nối thẳng vào DIM_PRODUCT sẽ gây duplicate (nhân bản) dữ liệu sản phẩm.
   *Quyết định:* Sẽ chọn Barcode có `conversion_rate = 1` làm Primary Barcode lưu vào `DIM_PRODUCT`. Bảng Barcode chi tiết sẽ giữ ở lớp Staging.
2. **INVENTORY (Không có lịch sử):**
   *Hạn chế:* Chỉ lưu `last_updated_at`. Không thể backfill quá khứ.
   *Quyết định:* ETL job phải chạy hàng ngày để lấy Snapshot và insert thành dòng mới vào `FACT_INVENTORY`.
3. **PRICE_BOOK:**
   *Hạn chế:* Đủ dữ liệu lịch sử giá nhưng chưa yêu cầu thiết kế `FACT_PRICE_HISTORY` trong phase này.
   *Quyết định:* Giữ lại ở Staging/Curated.
