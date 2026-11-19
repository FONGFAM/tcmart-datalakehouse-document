# 1. Core DWH Design

## 1.1. Grain Của Các Bảng Fact

*   **FACT_SALES:**
    *   **Grain:** 1 row = 1 Sản phẩm trong 1 Đơn hàng (1 ORDER_DETAIL line của 1 ORDER_HEADER).
    *   **Tính chất:** Lấy chi tiết nhỏ nhất. Không group theo bill. Order_id trở thành Degenerate Dimension.
*   **FACT_PAYMENT:**
    *   **Grain:** 1 row = 1 Bản ghi thanh toán của 1 Đơn hàng (1 ORDER_PAYMENT record).
    *   **Tính chất:** Cho phép 1 order có nhiều lượt quẹt thẻ/tiền mặt.
*   **FACT_INVENTORY:**
    *   **Grain:** 1 row = 1 Sản phẩm tại 1 Cửa hàng tại 1 Thời điểm snapshot cuối ngày (1 INVENTORY record/day).
    *   **Tính chất:** Periodic Snapshot Fact.
*   **FACT_LOYALTY:**
    *   **Grain:** 1 row = 1 Lần biến động điểm của 1 Khách hàng.
*   **FACT_CASHIER_SHIFT:**
    *   **Grain:** 1 row = 1 Ca làm việc của 1 Nhân viên tại 1 Cửa hàng.

## 1.2. Thiết Kế Dimension & Chiến Lược SCD (Slowly Changing Dimension)

Tất cả các Dimensions sẽ áp dụng Surrogate Key (`_key`) kiểu số tự tăng. Key từ OLTP giữ lại nguyên bản làm Business Key (`_id`).

### 1.2.1. SCD Type 2 (Lưu Lịch Sử)
Áp dụng cho các bảng thường xuyên bị thay đổi cấu trúc quản lý mà cần truy vết quá khứ:
1.  **DIM_STORE:** Khi cửa hàng đổi địa điểm, đổi người quản lý khu vực.
2.  **DIM_PRODUCT:** Khi sản phẩm đổi nhà cung cấp, đổi danh mục (ví dụ từ "Hàng Khô" sang "Đồ Ngọt").
3.  **DIM_CUSTOMER:** Khi khách hàng đổi địa chỉ, hạng thẻ.
4.  **DIM_EMPLOYEE:** Khi nhân viên thuyên chuyển công tác sang store khác, thăng chức.

**Cách triển khai SCD Type 2:**
Thêm 3 trường metadata vào bảng Dimension:
*   `effective_from` (DATETIME): Thời điểm bản ghi bắt đầu có hiệu lực.
*   `effective_to` (DATETIME): Thời điểm bản ghi hết hiệu lực (NULL nếu đang active).
*   `is_current` (BIT/INT): 1 = Đang active, 0 = Đã là quá khứ.

### 1.2.2. SCD Type 1 (Ghi Đè)
Áp dụng cho các bảng ít quan trọng về tính lịch sử, hoặc bản chất dữ liệu không cần tracking:
1.  **DIM_PAYMENT_METHOD:** Chỉ cập nhật nếu đổi tên hiển thị.
2.  **DIM_VOUCHER:** Voucher thường là cố định từ khi sinh ra.

## 1.3. Allocation Rule Cho Discount (Đặc biệt quan trọng)
`FACT_SALES` phải tuân thủ nghiêm ngặt rule sau để không duplicate tiền giảm giá:
- **Line Discount:** `ORDER_DETAIL.discount_amount` -> Áp dụng trực tiếp vào `promo_discount_vnd`.
- **Order Discount:** `ORDERS.discount_amount` -> Bắt buộc phân bổ đều xuống từng dòng dựa trên công thức: 
  `Allocated Order Discount = (Line Subtotal / Order Subtotal) * Order Discount`
- **Net Amount:** `net_amount = (unit_price * quantity) - Line Discount - Allocated Order Discount`
