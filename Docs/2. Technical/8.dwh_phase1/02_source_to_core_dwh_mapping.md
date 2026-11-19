# 1. Source to Core DWH Mapping

## 1.1. Dimension Mapping

| Core DWH Table | Source OLTP Table(s) | Business Key | Transformation / Note |
| :--- | :--- | :--- | :--- |
| **DIM_DATE** | N/A (Generated) | `full_date` | Tạo bằng script từ 2020-2035. |
| **DIM_STORE** | `STORE` | `store_id` | Lấy nguyên gốc, SCD Type 2. |
| **DIM_EMPLOYEE** | `EMPLOYEES` | `employee_id` | Lấy nguyên gốc, SCD Type 2. |
| **DIM_PRODUCT** | `PRODUCT`<br>`CATEGORY`<br>`SUPPLIER`<br>`PRODUCT_BARCODE` | `product_id` | Nối 3 bảng. Cột Barcode lấy giá trị `barcode` có `conversion_rate = 1`. SCD Type 2. |
| **DIM_CUSTOMER** | `CUSTOMERS` | `customer_id` | Lấy nguyên gốc, SCD Type 2. |
| **DIM_PAYMENT_METHOD** | `PAYMENT_METHOD` | `payment_method_id` | Lấy nguyên gốc, SCD Type 1. |
| **DIM_VOUCHER** | `VOUCHER` | `voucher_id` | Lấy nguyên gốc, SCD Type 1. |

## 1.2. Fact Mapping

| Core DWH Table | Source OLTP Table(s) | Surrogate Keys Lookup | Transformation / Note |
| :--- | :--- | :--- | :--- |
| **FACT_SALES** | `ORDERS` (Header)<br>`ORDER_DETAIL` (Line) | date_key, store_key, employee_key, customer_key, voucher_key, product_key | **Allocation Rule:** Phân bổ `ORDERS.discount_amount` xuống từng line theo tỷ trọng `line_total` của line đó trên tổng `subtotal`. Dùng order_id làm Degenerate Dimension. |
| **FACT_PAYMENT** | `ORDER_PAYMENT`<br>*(kèm ORDERS)* | date_key, store_key, customer_key, employee_key, payment_method_key | Lấy `tender_amount_vnd` làm doanh thu thanh toán thực. Dùng order_id làm Degenerate Dimension. |
| **FACT_INVENTORY** | `INVENTORY` | date_key, store_key, product_key | ETL chạy hàng ngày để snapshot dữ liệu thành dòng mới. |
| **FACT_LOYALTY** | `LOYALTY_POINT_HISTORY`<br>*(kèm ORDERS)* | date_key, customer_key | `order_id` là optional (có thể null). |
| **FACT_CASHIER_SHIFT** | `CASHIER_SHIFT` | date_key, store_key, employee_key | `shift_id` là Degenerate Dimension. |
