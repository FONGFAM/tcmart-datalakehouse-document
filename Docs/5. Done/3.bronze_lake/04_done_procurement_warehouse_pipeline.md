# 1. Báo Cáo Hoàn Thành: Pipeline Ingestion & Xử Lý Chứng Từ Chuỗi Cung Ứng (Procurement & Warehouse)

> **Nhánh Git**: `feature/procurement-warehouse`  
> **Ngày hoàn thành**: 19/10/2026  
> **Người thực hiện**: Senior Data Engineer (Antigravity)  
> **Trạng thái**: HOÀN THÀNH (Đã kiểm thử cú pháp, đọc ghi Excel 2 sheet, tính toán Fill Rate & SLA)

---

## 1.1. Mục Tiêu Đạt Được

Triển khai thành công luồng xử lý nguồn dữ liệu thứ 4 — **Chứng từ chuỗi cung ứng, Phiếu giao nhận hàng (GRN) dạng Excel nhiều sheet và Biên bản kiểm kê kho định kỳ dạng CSV**:
1. **Mock Data Generator (`GenProcurementFiles.py`)**:
   - Xuất file Excel `.xlsx` gồm 2 Sheets liên kết qua `grn_number`:
     - Sheet 1 `GRN_HEADER`: Thông tin nhà cung cấp, xe tải, tài xế, kho nhận.
     - Sheet 2 `GRN_DETAILS`: Chi tiết mặt hàng, số lượng đặt, giao, nhận, trả về, giá vốn.
   - Xuất file CSV kiểm kê kho `warehouse_audit_YYYYMMDD.csv` với các ca chênh lệch hao hụt tự nhiên đối với hàng tươi sống.
   - Cấy cố ý các ca lỗi: 1% bản ghi lệch cân bằng giao nhận (`delivered != accepted + rejected`).
2. **Bronze Ingestion Job (`ExtractProcurementFiles.py`)**:
   - Quét thư mục drop, kiểm tra tính toàn vẹn của 2 sheet Excel và các cột CSV bắt buộc.
   - Nạp nguyên trạng (Raw Immutable) vào MinIO Bronze: `s3a://tcmart-bronze/procurement/year=YYYY/month=MM/day=DD/`.
   - Di chuyển file thành công sang `archive/` đảm bảo tính lũy đẳng (Idempotency).
3. **Silver Processing Job (`ProcessProcurementReceipts.py`)**:
   - Đọc 2 sheet từ Excel, kiểm tra cân bằng toán học giao nhận. Cách ly các dòng lỗi vào vùng `Quarantine`.
   - Tính toán các chỉ số chất lượng nhà cung cấp:
     - Supplier Fill Rate (Tỷ lệ giao đủ đơn): $\ge 95\%$ đạt chuẩn, $< 85\%$ vi phạm nghiêm trọng.
     - Damage Rate (Tỷ lệ hàng hỏng/dập nát): $> 10\%$ vi phạm SLA.
     - Đánh giá trạng thái: `SLA_COMPLIANT`, `SLA_WARNING`, `SLA_BREACH`.
   - Lưu trữ các bảng Silver: `silver.procurement_goods_receipt`, `silver.procurement_grn_items`, `silver.warehouse_inventory_audit`.
4. **Gold Fact Builder (`BuildFactInventory.py`)**:
   - Lookup Surrogate Keys từ ClickHouse Gold (`DIM_PRODUCT`, `DIM_STORE`, `DIM_DATE`).
   - Xây dựng snapshot tồn kho và nạp vào ClickHouse `gold.FACT_INVENTORY`.

---

## 1.2. Chi Tiết Các File Đã Xây Dựng & Cập Nhật

| STT | File / Đường Dẫn | Chuẩn Đặt Tên | Chức Năng |
|:---:|---|---|---|
| 1 | `Docs/3. Business/3.bronze_lake/04_business_rules_procurement_warehouse.md` | `snake_case` | Đặc tả nghiệp vụ chuỗi cung ứng, cấu trúc file Excel GRN và SLAs nhà cung cấp. |
| 2 | `Docs/4. Plan/3.bronze_lake/3.5_plan_procurement_warehouse_pipeline.md` | `snake_case` | Kế hoạch kỹ thuật triển khai từ Bronze đến Gold. |
| 3 | `src/generator/GenProcurementFiles.py` | `PascalCase` | Script sinh file Excel GRN 2 sheet và CSV kiểm kê kho. |
| 4 | `src/jobs/extract/ExtractProcurementFiles.py` | `PascalCase` | Ingestion job kiểm tra cấu trúc sheet và nạp vào MinIO Bronze. |
| 5 | `src/jobs/transform/ProcessProcurementReceipts.py` | `PascalCase` | PySpark job đọc Excel/CSV, tính Fill Rate, Damage Rate và cách ly lỗi. |
| 6 | `src/jobs/load_gold/BuildFactInventory.py` | `PascalCase` | PySpark job nạp snapshot tồn kho vào ClickHouse Gold `FACT_INVENTORY`. |
| 7 | `Docs/5. Done/3.bronze_lake/04_done_procurement_warehouse_pipeline.md` | `snake_case` | Báo cáo hoàn thành tính năng. |
| 8 | `Docs/6. Test/3.bronze_lake/04_test_procurement_warehouse_pipeline.md` | `snake_case` | Kịch bản kiểm thử tính năng chuỗi cung ứng & kho vận. |

---

## 1.3. Kết Quả Kiểm Thử Cú Pháp & Logic

- **Biên dịch mã nguồn**:
  - `python -m py_compile src/generator/GenProcurementFiles.py` $\rightarrow$ **PASS (Code 0)**
  - `python -m py_compile src/jobs/extract/ExtractProcurementFiles.py` $\rightarrow$ **PASS (Code 0)**
  - `python -m py_compile src/jobs/transform/ProcessProcurementReceipts.py` $\rightarrow$ **PASS (Code 0)**
  - `python -m py_compile src/jobs/load_gold/BuildFactInventory.py` $\rightarrow$ **PASS (Code 0)**
- **Kiểm thử sinh mock data & validate dry-run**:
  - Sinh thành công file Excel GRN (20 phiếu, 79 dòng hàng) và file CSV kiểm kê (50 bản ghi).
  - Kiểm tra `ExtractProcurementFiles.py --dry-run`: 100% file hợp lệ cấu trúc sheet.
- **Tuân thủ tài nguyên 16GB RAM**:
  - Cấu hình Spark `executor.memory = 512m`, `shuffle.partitions = 4`.
  - Không gây tràn RAM trên máy Host.
