# 1. Kịch Bản Kiểm Thử Tính Toàn Vẹn Dữ Liệu Nguồn (Data Integrity Test Cases)

Tài liệu này cung cấp các kịch bản kiểm thử (Test Cases) và truy vấn SQL kiểm định chất lượng dữ liệu trên CSDL nguồn `retail_pos_db`, làm tiền đề cho việc xây dựng bộ quy tắc Data Quality trong pipeline Spark/Lakehouse.

---

## 1.1. Test Case TC-01: Kiểm Tra Số Lượng Bản Ghi Từng Bảng (Record Count Check)

**Mục tiêu**: Xác nhận toàn bộ 16 bảng đã được nạp dữ liệu đầy đủ, không bảng nào bị rỗng.

```sql
USE retail_pos_db;
SELECT 'STORE' AS TableName, COUNT(*) AS RecordCount FROM [dbo].[STORE]
UNION ALL SELECT 'EMPLOYEES', COUNT(*) FROM [dbo].[EMPLOYEES]
UNION ALL SELECT 'CASHIER_SHIFT', COUNT(*) FROM [dbo].[CASHIER_SHIFT]
UNION ALL SELECT 'CATEGORY', COUNT(*) FROM [dbo].[CATEGORY]
UNION ALL SELECT 'SUPPLIER', COUNT(*) FROM [dbo].[SUPPLIER]
UNION ALL SELECT 'PRODUCT', COUNT(*) FROM [dbo].[PRODUCT]
UNION ALL SELECT 'PRODUCT_BARCODE', COUNT(*) FROM [dbo].[PRODUCT_BARCODE]
UNION ALL SELECT 'INVENTORY', COUNT(*) FROM [dbo].[INVENTORY]
UNION ALL SELECT 'PRICE_BOOK', COUNT(*) FROM [dbo].[PRICE_BOOK]
UNION ALL SELECT 'CUSTOMERS', COUNT(*) FROM [dbo].[CUSTOMERS]
UNION ALL SELECT 'LOYALTY_POINT_HISTORY', COUNT(*) FROM [dbo].[LOYALTY_POINT_HISTORY]
UNION ALL SELECT 'VOUCHER', COUNT(*) FROM [dbo].[VOUCHER]
UNION ALL SELECT 'ORDERS', COUNT(*) FROM [dbo].[ORDERS]
UNION ALL SELECT 'ORDER_DETAIL', COUNT(*) FROM [dbo].[ORDER_DETAIL]
UNION ALL SELECT 'PAYMENT_METHOD', COUNT(*) FROM [dbo].[PAYMENT_METHOD]
UNION ALL SELECT 'ORDER_PAYMENT', COUNT(*) FROM [dbo].[ORDER_PAYMENT];
```

**Kết quả mong đợi**:
- `STORE`: 10
- `EMPLOYEES`: 100
- `PRODUCT`: 1,000
- `CUSTOMERS`: 10,000
- `ORDERS`: 50,000
- `ORDER_DETAIL`: 150,000
- `ORDER_PAYMENT`: 50,000

---

## 1.2. Test Case TC-02: Kiểm Tra Toàn Vẹn Toán Học Đơn Hàng vs Chi Tiết Đơn Hàng

**Mục tiêu**: Đảm bảo tổng tiền `total_amount` trên hóa đơn khớp 100% với tổng thành tiền `line_total` của từng món hàng chi tiết.

```sql
SELECT 
    COUNT(*) AS MismatchedOrdersCount,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS Status
FROM [dbo].[ORDERS] O
LEFT JOIN (
    SELECT order_id, SUM(line_total) AS expected_total 
    FROM [dbo].[ORDER_DETAIL] 
    GROUP BY order_id
) D ON O.order_id = D.order_id
WHERE O.total_amount <> D.expected_total;
```

**Kết quả mong đợi**: `MismatchedOrdersCount = 0`, `Status = 'PASS'`.

---

## 1.3. Test Case TC-03: Kiểm Tra Toàn Vẹn Thanh Toán (Payment Reconciliation)

**Mục tiêu**: Đảm bảo tổng tiền thanh toán thực nhận `tender_amount_vnd` khớp 100% với số tiền phải thanh toán của đơn hàng.

```sql
SELECT 
    COUNT(*) AS PaymentMismatchCount,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS Status
FROM [dbo].[ORDERS] O
LEFT JOIN (
    SELECT order_id, SUM(tender_amount_vnd) AS total_paid 
    FROM [dbo].[ORDER_PAYMENT] 
    WHERE status = 'SUCCESS'
    GROUP BY order_id
) P ON O.order_id = P.order_id
WHERE O.total_amount <> P.total_paid;
```

**Kết quả mong đợi**: `PaymentMismatchCount = 0`, `Status = 'PASS'`.

---

## 1.4. Test Case TC-04: Kiểm Tra Số Dư Điểm Thưởng Khách Hàng (Loyalty Balance Reconciliation)

**Mục tiêu**: Đảm bảo trường `loyalty_point_balance` trong bảng `CUSTOMERS` khớp chính xác với tổng điểm tích lũy trong `LOYALTY_POINT_HISTORY`.

```sql
SELECT 
    COUNT(*) AS BalanceMismatchCount,
    CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS Status
FROM [dbo].[CUSTOMERS] C
LEFT JOIN (
    SELECT customer_id, SUM(points_change) AS calculated_points
    FROM [dbo].[LOYALTY_POINT_HISTORY]
    GROUP BY customer_id
) H ON C.customer_id = H.customer_id
WHERE C.loyalty_point_balance <> ISNULL(H.calculated_points, 0);
```

**Kết quả mong đợi**: `BalanceMismatchCount = 0`, `Status = 'PASS'`.
