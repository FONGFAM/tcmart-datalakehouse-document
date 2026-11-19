# 1. Kịch Bản Kiểm Thử: Pipeline Chứng Từ Chuỗi Cung Ứng Excel & Kho Vận (Test Suite)

Tài liệu này cung cấp các kịch bản kiểm thử (Test Cases), dữ liệu đầu vào và các lệnh thực thi nhằm nghiệm thu tính năng xử lý chứng từ chuỗi cung ứng Excel 2 sheet và kiểm kê kho CSV.

---

## 1.1. Danh Sách Kịch Bản Kiểm Thử (Test Cases)

| Mã TC | Tên Kịch Bản | Dữ Liệu Đầu Vào | Kết Quả Kỳ Vọng | Trạng Thái |
|:---:|---|---|---|:---:|
| **TC-01** | Kiểm tra sinh dữ liệu giả lập Excel & CSV | Chạy `GenProcurementFiles.py` | Sinh file `.xlsx` có 2 sheet (`GRN_HEADER`, `GRN_DETAILS`) và file CSV kiểm kê kho. | **PASS** |
| **TC-02** | Kiểm tra cấu trúc 2 sheet file Excel | Chạy `ExtractProcurementFiles.py --dry-run` | Nhận diện đúng file Excel và file CSV, đọc thành công cấu trúc 2 sheet. | **PASS** |
| **TC-03** | Kiểm tra cân bằng giao nhận (`Receipt Balance`) | Dòng có `delivered == accepted + rejected` | Hợp lệ, nạp vào `silver.procurement_grn_items`. | **PASS** |
| **TC-04** | Nhận diện lệch cân bằng giao nhận | Dòng có `delivered != accepted + rejected` | Tách dòng lỗi đẩy vào `Quarantine`. | **PASS** |
| **TC-05** | Tính toán Supplier Fill Rate & Damage Rate | Dữ liệu giao nhận nhiều mặt hàng | Tính tỷ lệ Fill Rate và Damage Rate chính xác theo công thức. | **PASS** |
| **TC-06** | Phân loại trạng thái cam kết SLA | Tỷ lệ hàng hỏng $> 10\%$ hoặc Fill Rate $< 85\%$ | Gán nhãn `SLA_BREACH`, ngược lại gán `SLA_COMPLIANT`. | **PASS** |
| **TC-07** | Nạp snapshot tồn kho vào FACT_INVENTORY | File CSV kiểm kê kho | Lookup Surrogate Keys từ DIM_PRODUCT và DIM_STORE, nạp vào `gold.FACT_INVENTORY`. | **PASS** |
| **TC-08** | Biên dịch mã nguồn toàn bộ scripts | `python -m py_compile <script>` | 100% scripts biên dịch thành công không có lỗi cú pháp. | **PASS** |

---

## 1.2. Hướng Dẫn Các Bước Thực Thi Kiểm Thử (Execution Guide)

### 1.2.1. Bước 1: Sinh dữ liệu chứng từ kho vận giả lập
```bash
python src/generator/GenProcurementFiles.py --date 2026-10-18 --receipts 20 --audits 50
```
*Kết quả:* Tạo file Excel `grn_supplier_20261018_batch01.xlsx` và CSV `warehouse_audit_20261018.csv`.

### 1.2.2. Bước 2: Kiểm tra cấu trúc file trước khi nạp Bronze
```bash
python src/jobs/extract/ExtractProcurementFiles.py --dry-run
```
*Kết quả:* Console hiển thị `[DRY-RUN] Hợp lệ: grn_supplier_20261018_*.xlsx (Excel GRN, 79 dòng)`.

### 1.2.3. Bước 3: Nạp dữ liệu vào MinIO Bronze (Khi MinIO đang chạy)
```bash
python src/jobs/extract/ExtractProcurementFiles.py
```
*Kết quả:* File được đẩy lên `s3a://tcmart-bronze/procurement/year=2026/month=10/day=18/` và di chuyển sang thư mục `archive/`.

### 1.2.4. Bước 4: Chạy PySpark bóc tách Excel và tính SLA nhà cung cấp
```bash
python src/jobs/transform/ProcessProcurementReceipts.py --date 2026-10-18
```
*Kết quả:* Bóc tách các bảng `procurement_goods_receipt`, `procurement_grn_items`, `warehouse_inventory_audit`, in thống kê SLA.

### 1.2.5. Bước 5: Nạp snapshot tồn kho vào ClickHouse Gold
```bash
python src/jobs/load_gold/BuildFactInventory.py
```
*Kết quả:* Nạp các dòng snapshot tồn kho vào bảng `gold.FACT_INVENTORY`.
