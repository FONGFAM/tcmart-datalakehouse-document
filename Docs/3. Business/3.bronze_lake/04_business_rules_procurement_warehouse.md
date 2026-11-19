# 1. Đặc Tả Nghiệp Vụ: Chuỗi Cung Ứng, Nhập Kho Nhà Cung Cấp & Kiểm Kê Hao Hụt (Procurement & Warehouse)

Tài liệu này quy định chi tiết nghiệp vụ quản lý chuỗi cung ứng, cấu trúc file giao nhận hàng (Goods Receipt Note - GRN) dạng Excel nhiều sheet, biên bản kiểm kê kho định kỳ dạng CSV, và các chỉ số đo lường hiệu suất nhà cung cấp (Supplier SLA) của chuỗi siêu thị TC MART.

---

## 1.1. Bối Cảnh Nghiệp Vụ & Động Lực

Chuỗi siêu thị TC MART nhập hàng từ hơn 50 nhà cung cấp (Vinamilk, Masan, CP Group, Unilever, v.v.) vào 3 Trung tâm phân phối (Distribution Centers - DC) tại Hà Nội, Đà Nẵng và TP. Hồ Chí Minh.

### 1.1.1. Thách thức thực tế trong quản trị chuỗi cung ứng:
1. **Tính không đồng nhất của chứng từ đối tác**:
   - Mỗi nhà cung cấp hoặc đơn vị vận tải xuất biên bản giao nhận hàng (GRN / ASN) dưới dạng file Excel (`.xlsx`) gồm nhiều sheet: Sheet 1 lưu thông tin chuyến xe/nhà cung cấp, Sheet 2 lưu chi tiết từng mặt hàng và tình trạng kiểm đếm thực tế.
   - Biên bản kiểm kê định kỳ tại kho trung tâm được thủ kho ghi nhận dưới dạng file phẳng CSV.
2. **Hao hụt và dập nát hàng hóa (Inventory Shrinkage & Spoilage)**:
   - Các mặt hàng thực phẩm tươi sống (Rau củ, thịt bò, hoa quả nhập khẩu) có tỷ lệ hư hỏng, dập nát tự nhiên trong quá trình vận chuyển.
   - Siêu thị cần đo lường chính xác tỷ lệ loại bỏ hàng lỗi (`rejected_qty`) để trừ công nợ nhà cung cấp và đánh giá năng lực nhà xe.
3. **Đối soát đơn mua hàng (Purchase Order vs Goods Receipt Note)**:
   - Tỷ lệ đáp ứng đơn hàng (Supplier Fill Rate): So sánh giữa số lượng siêu thị đặt mua (`ordered_qty`) và số lượng thực tế nhà cung cấp giao đến kho (`accepted_qty`).
   - Nếu tỷ lệ giao thiếu hoặc hàng hỏng vượt ngưỡng thỏa thuận dịch vụ (SLA) $\rightarrow$ Cảnh báo để phòng Mua sắm (Procurement) phạt hợp đồng.

---

## 1.2. Đặc Tả Cấu Trúc Dữ Liệu Chứng Từ

### 1.2.1. File Excel Phiếu Giao Nhận Hàng (`grn_supplier_YYYYMMDD_<grn_id>.xlsx`)
File gồm 2 Sheets liên kết qua trường `grn_number`:

#### 1.2.1.1. Sheet 1: `GRN_HEADER` (Thông tin chung chuyến giao hàng)
| Tên Cột | Kiểu Dữ Liệu | Ràng Buộc | Ý Nghĩa Nghiệp Vụ |
|---|---|---|---|
| `grn_number` | String | PK, NOT NULL | Mã phiếu giao nhận hàng (VD: `GRN-20261018-0012`) |
| `po_reference_number` | String | NOT NULL | Mã đơn đặt mua hàng tương ứng của siêu thị (PO Code) |
| `supplier_id` | Integer | NOT NULL | Mã nhà cung cấp trong danh mục hệ thống |
| `supplier_name` | String | NOT NULL | Tên công ty nhà cung cấp |
| `destination_warehouse_id` | Integer | NOT NULL | Mã kho trung tâm tiếp nhận (1: DC Miền Bắc, 2: DC Miền Nam) |
| `delivery_date` | Date | NOT NULL | Ngày giao hàng (`YYYY-MM-DD`) |
| `driver_name` | String | NULLABLE | Tên tài xế giao hàng |
| `license_plate` | String | NULLABLE | Biển số xe tải giao hàng |
| `receiving_staff` | String | NOT NULL | Tên thủ kho ký nhận biên bản |

#### 1.2.1.2. Sheet 2: `GRN_DETAILS` (Chi tiết mặt hàng kiểm đếm)
| Tên Cột | Kiểu Dữ Liệu | Ràng Buộc | Ý Nghĩa Nghiệp Vụ |
|---|---|---|---|
| `grn_number` | String | FK, NOT NULL | Mã phiếu liên kết với Sheet Header |
| `line_no` | Integer | NOT NULL | Số thứ tự dòng mặt hàng (1, 2, 3...) |
| `product_id` | Integer | NOT NULL | Mã sản phẩm |
| `sku` | String | NOT NULL | Mã vạch SKU |
| `product_name` | String | NOT NULL | Tên sản phẩm |
| `ordered_qty` | Decimal(12,2) | > 0 | Số lượng siêu thị đặt mua |
| `delivered_qty` | Decimal(12,2) | >= 0 | Số lượng xe tải chở đến cổng kho |
| `accepted_qty` | Decimal(12,2) | >= 0 | Số lượng thủ kho đồng ý nhập vào kệ kho |
| `rejected_qty` | Decimal(12,2) | >= 0 | Số lượng thủ kho từ chối nhận do lỗi/hỏng |
| `unit_cost` | Decimal(15,2) | > 0 | Giá vốn nhập hàng (VND) |
| `rejection_reason` | String | NULLABLE | Lý do trả hàng: `HẾT HẠN`, `DẬP NÁT`, `RÁCH BAO BÌ`, `SAI QUY CÁCH` |

---

### 1.2.2. File CSV Biên Bản Kiểm Kê Kho (`warehouse_audit_YYYYMMDD.csv`)
Ghi nhận kết quả kiểm kê thực tế định kỳ tại các kho phân phối:
- `audit_id`: Mã đợt kiểm kê.
- `warehouse_id`: Mã kho kiểm kê.
- `audit_date`: Ngày kiểm kê.
- `product_id`: Mã sản phẩm kiểm kê.
- `system_qty`: Số lượng tồn trên phần mềm máy tính.
- `physical_counted_qty`: Số lượng tồn thực tế thủ kho đếm được tại kệ.
- `variance_qty`: Chênh lệch tồn (`physical_counted_qty - system_qty`).
- `variance_reason`: Lý do chênh lệch (`HAO HỤT TỰ NHIÊN`, `THẤT THOÁT`, `HỎNG HỦY`).

---

## 1.3. Các Quy Tắc Nghiệp Vụ & Chỉ Số Đo Lường (KPIs & SLAs)

### 1.3.1. Cân Bằng Toán Học Giao Nhận (Receipt Balance Equation)
Tại mỗi dòng kiểm đếm, số lượng hàng chở đến kho phải bằng tổng số lượng nhận cộng số lượng trả về:
$$\text{delivered\_qty} = \text{accepted\_qty} + \text{rejected\_qty}$$
Nếu $\text{delivered\_qty} \ne \text{accepted\_qty} + \text{rejected\_qty} \rightarrow$ Bản ghi sai số liệu, chuyển vào **Quarantine**.

### 1.3.2. Tỷ Lệ Đáp Ứng Đơn Hàng (Supplier Fill Rate)
Đo lường năng lực cấp hàng của nhà cung cấp so với hợp đồng đặt mua:
$$\text{Fill Rate} = \frac{\sum \text{accepted\_qty}}{\sum \text{ordered\_qty}} \times 100\%$$
- $\text{Fill Rate} \ge 95\%$: **Đạt chuẩn xuất sắc (Tier A)**.
- $85\% \le \text{Fill Rate} < 95\%$: **Cảnh báo giao thiếu (Tier B)**.
- $\text{Fill Rate} < 85\%$: **Vi phạm nghiêm trọng cam kết SLA (Penalty SLA)**.

### 1.3.3. Tỷ Lệ Hàng Lỗi/Dập Nát (Damage / Defect Rate)
$$\text{Damage Rate} = \frac{\sum \text{rejected\_qty}}{\sum \text{delivered\_qty}} \times 100\%$$
- **Hàng công nghệ phẩm (Bánh kẹo, dầu ăn, hóa mỹ phẩm)**:
  - Cho phép $\text{Damage Rate} \le 2\%$.
  - Nếu $> 5\% \rightarrow$ Báo động chất lượng đóng gói của nhà sản xuất.
- **Hàng tươi sống & thực phẩm mát (Rau củ, thịt tươi, sữa tươi)**:
  - Cho phép $\text{Damage Rate} \le 5\%$.
  - Nếu $> 10\% \rightarrow$ Yêu cầu đơn vị vận tải lạnh kiểm tra nhiệt độ container.

---

## 1.4. Kiến Trúc Lưu Trữ Qua Các Tầng Lakehouse

1. **Bronze Zone**:
   - `s3a://tcmart-bronze/procurement/year=YYYY/month=MM/day=DD/*.xlsx`
   - `s3a://tcmart-bronze/procurement/year=YYYY/month=MM/day=DD/*.csv`
2. **Silver Zone**:
   - `silver.procurement_goods_receipt` (bảng phiếu nhập kho chuẩn hóa).
   - `silver.procurement_grn_items` (bảng chi tiết từng dòng mặt hàng nhập).
   - `silver.warehouse_inventory_audit` (bảng kết quả kiểm kê).
   - `quarantine_records`: Các dòng vi phạm cân bằng hoặc giá vốn $\le 0$.
3. **Gold Zone (ClickHouse)**:
   - `gold.FACT_INVENTORY`: Cập nhật snapshot tồn kho sau khi cộng hàng nhập (`accepted_qty`).
   - `gold.FACT_PROCUREMENT_RECEIPT`: Phục vụ Dashboard Quản trị Chuỗi cung ứng & Nhà cung cấp.
