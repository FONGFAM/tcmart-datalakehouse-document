**Tác vụ 1.1:** Khởi tạo Cơ sở Dữ liệu Nguồn OLTP (`retail_pos_db`) và Sinh Dữ liệu Giả lập

- **Tên task:** Thiết kế 16 bảng ERD và tạo script T-SQL sinh hơn 200,000 dòng dữ liệu mẫu giả lập thực tế cho hệ thống bán lẻ POS TC Mart.
- **Loại task:** làm mới / feature
- **Người thực hiện:** Phong DE
- **Thời gian hoàn thành:** `[2026-09-16 16:40]`
- **Tham chiếu Nghiệp vụ:** `Docs/3. Business/0.common/02_business_rules_common.md`
- **Tham chiếu Sơ đồ:** `Docs/1. Diagram/1.source_oltp/01_erd_source_retail_pos.mmd`
- **Git Commit:** `af51ac7` & `98e5f5d`

---

### 0.1.1. Chi Tiết Thực Hiện:

1. **Thiết kế CSDL Nguồn (`infra/sources/init-scripts/sqlserver/01_tao_bang_ban_le_pos.sql`):**
   - Tạo database `retail_pos_db` với bảng mã `Vietnamese_CI_AS`.
   - Tạo đầy đủ 16 bảng quan hệ chuẩn hóa theo **PascalCase**: `Store`, `Employees`, `CashierShift`, `Category`, `Supplier`, `Product`, `ProductBarcode`, `Inventory`, `PriceBook`, `Customers`, `LoyaltyPointHistory`, `Voucher`, `Orders`, `OrderDetail`, `PaymentMethod`, `OrderPayment`.
   - Thiết lập đầy đủ Primary Keys, Foreign Keys, Unique Constraints và Default Values.

2. **Sinh Dữ Liệu Mẫu Toán Học Nhất Quán (`infra/sources/init-scripts/sqlserver/02_nap_du_lieu_mau_pos.sql`):**
   - 10 Siêu thị trải dài trên 3 miền Bắc - Trung - Nam.
   - 100 Nhân viên chia theo 5 vị trí công việc.
   - 30 Danh mục sản phẩm ngành hàng tiêu dùng nhanh và 50 Nhà cung cấp.
   - 1,000 Sản phẩm, 1,500 mã vạch quy cách đóng gói (Piece, Box, Carton).
   - 10,000 Bản ghi tồn kho ma trận và 10,000 bản ghi chính sách giá bán lẻ theo chi nhánh.
   - 10,000 Khách hàng thành viên và 100 chương trình Voucher khuyến mãi.
   - 5,000 Ca làm việc thu ngân.
   - 50,000 Hóa đơn giao dịch (`Orders`) và 150,000 Dòng chi tiết đơn hàng (`OrderDetail`).
   - 50,000 Bản ghi thanh toán (`OrderPayment`) và ~45,000 giao dịch tích điểm (`LoyaltyPointHistory`).

3. **Kiểm Định Chất Lượng (Validation):**
   - Script chạy thành công với câu lệnh kiểm tra toàn vẹn toán học `MathIntegrityCheck = 'PASS'`.
   - Tích hợp sẵn khối dữ liệu kiểm thử lỗi (*Bad Data Test Cases*) phục vụ xây dựng bài kiểm tra Data Quality ở Data Lakehouse.

---

### 0.1.2. Rollback:

Thực hiện lệnh DROP Database trong SQL Server Management Studio (SSMS) hoặc lệnh T-SQL:
```sql
USE master;
ALTER DATABASE retail_pos_db SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
DROP DATABASE retail_pos_db;
```
