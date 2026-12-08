# Changelog — Bổ sung Tài liệu Phân tích Nghiệp vụ Chi tiết & Đặc tả Use Case Hệ thống Lakehouse

- **Ngày thực hiện**: 2026-12-09
- **Nhánh mã nguồn đối chiếu**: `tcmart_datalakehouse` `main` (`ccd1dbe` — 178/178 tests PASS)
- **Phạm vi cập nhật (Rule 0)**: Chỉ tạo mới 2 tài liệu trong `Docs/3. Business/0.common/` và ghi nhật ký tại `Docs/8.changelog/`. Không chỉnh sửa `.docx`, `Docs/6. Test/`, `Docs/4. Plan/`, `Docs/1. Diagram/`.

## Các tệp đã tạo mới

1. **`Docs/3. Business/0.common/09_phan_tich_nghiep_vu_chi_tiet_ban_le_da_kenh.md`**:
   - Phân tích tổng quan, phạm vi 3 mức (`IMPLEMENTED` / `TARGET_UPGRADE U1–U6` / `FUTURE`), danh mục 5 vai trò & ma trận phân quyền dữ liệu.
   - Phân tích chuyên sâu 6 miền nghiệp vụ cốt lõi (POS/Voucher/Split-Tender, Ca thu ngân & Balanced-Drawer Fraud, Đối soát Fintech & MDR VN/T+1, Tồn kho Semi-Additive, Customer 360 & Loyalty ASC 606, DQ Gate/Quarantine Closed-Loop/Observability) kèm 5 sơ đồ `flowchart LR` và 1 sơ đồ `stateDiagram-v2`.
   - Từ điển 29 quy tắc nghiệp vụ chuẩn hóa (`BR-POS`, `BR-SHIFT`, `BR-FIN`, `BR-INV`, `BR-LOY`, `BR-C360`, `BR-DQ`, `BR-GOLD`), Từ điển 12 KPI quản trị, Ma trận Dữ liệu–Tích hợp, Bảng Phân loại Bảo mật Dữ liệu và Danh mục Open Issues `OI-01..07` (ánh xạ `B1–B6` → `U1–U6`).

2. **`Docs/3. Business/0.common/10_dac_ta_usecase_he_thong_lakehouse.md`**:
   - Quy ước mã hóa, Sơ đồ tổng quan nhóm chức năng, Ma trận Truy vết Toàn hệ thống (`UC-001..017` ↔ `FUNC-TCM-001..007` ↔ `FEAT` ↔ `BR` ↔ `Trạng thái`) và Ma trận Phân quyền Tổng thể.
   - Đặc tả chi tiết 5 chức năng Pipeline/Batch (`FUNC-TCM-001..005`) bằng Hợp đồng dữ liệu (Input/Output Contract, CLI/Airflow, Lũy đẳng & Checkpoint) và 2 chức năng UI (`FUNC-TCM-006` Java 17 Spring Boot Data Steward `:8000` khớp 100% `index.html`/`main.js`/`QuarantineController.java`; `FUNC-TCM-007` Apache Superset `:8088` & Airflow `:8080`) kèm 10 ảnh bằng chứng nghiệm thu thật tại `../../6. Test/0.common/audit_20261209_images/`.
