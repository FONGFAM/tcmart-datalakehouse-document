# Changelog — Bổ sung Tài liệu Tham chiếu Chuẩn ngành Bán lẻ Đa kênh & Đồng bộ Quy tắc Nghiệp vụ

- **Ngày thực hiện**: 2026-12-09
- **Nhánh mã nguồn đối chiếu**: `tcmart_datalakehouse` `main` (`ccd1dbe` — 178/178 tests PASS)
- **Phạm vi cập nhật (Rule 0)**: Chỉ tạo/cập nhật trong `Docs/3. Business/0.common/` và ghi nhật ký tại `Docs/8.changelog/`. Không chỉnh sửa `.docx`, `Docs/6. Test/`, `Docs/4. Plan/`, `Docs/1. Diagram/`.

## Các tệp đã tạo / cập nhật

1. **Tạo mới `Docs/3. Business/0.common/08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md`**:
   - Tổng hợp 8 kiến trúc/dự án Data Lakehouse bán lẻ thực tế (Walmart, Target "The Ledger", Kroger/84.51°, Decathlon, Carrefour, Instacart/Shopee ClickHouse, Databricks Retail/ORDM, Iceberg+ClickHouse OSS) cùng 6 mẫu hình hội tụ đối chiếu trực tiếp với stack TC MART.
   - Hệ thống hóa chuẩn Kimball (#95, #133, #135, #142, #156, #166, #167), chuẩn kế toán ASC 606 / IFRS 15 cho điểm Loyalty và bộ ngưỡng KPI ngành siêu thị (FMI, NRF).
   - Tổng hợp bối cảnh bán lẻ & thanh toán Việt Nam 2024–2025 (SBV/NAPAS, WinCommerce, Bách Hóa Xanh), biểu phí MDR thực tế, luật quyết toán T+1, 6 mã ngoại lệ đối soát Fintech (STP 95%–99%) và kiểm soát ca thu ngân (Blind Close, 1 thu ngân = 1 két, Balanced-Drawer Fraud).
   - Chuẩn hóa Quarantine Closed-Loop 4 giai đoạn, Customer 360 Identity Resolution, phân biệt SCD Type 2 vs Iceberg Time-Travel và 5 trụ cột Data Observability.
   - Lập bảng phân tích khoảng cách nghiệp vụ (**Gap Analysis B1–B6**) trên `main/ccd1dbe` ánh xạ sang lộ trình nâng cấp **`TARGET_UPGRADE (U1–U6)`**.

2. **Cập nhật `Docs/3. Business/0.common/02_business_rules_common.md`**:
   - Cập nhật đối chiếu `main (ccd1dbe)` (178/178 tests), dẫn chiếu sang `08_tham_chieu_nganh_ban_le_da_kenh_va_lakehouse.md`.
   - Sửa lỗi cũ `Unknown Member = -1` thành **`Unknown Member = 0`** khớp `UtilsSpark.py` & `BuildDimensions.py`.
   - Nâng cấp đầy đủ các quy tắc Split-Tender & cấm Fan-Trap (Drill Across), SCD2 vs giá bán giao dịch, phân bổ Voucher theo Largest Remainder Method, Loyalty & ASC 606, Inventory Semi-Additive + **`DQ_INV_03 (<= 50,000)`**, kiểm toán ca thu ngân 13 cột (`RISK_HIGH_SHORTAGE < -500,000 VND`), đối soát Fintech (loại bỏ `CASH`, MDR VN, T+1), Java 17 Spring Boot Data Steward (HTTP Basic, `reason` bắt buộc, append-only history, phân trang server-side) và bảng Mapping Mục 1.9 tách bạch `IMPLEMENTED` / `TARGET_UPGRADE (U1–U6)` / `FUTURE`.

3. **Cập nhật `Docs/3. Business/0.common/07_tong_quan_nghiep_vu_toan_du_an.md`**:
   - Cập nhật header & Mục 1.2.1 phản ánh đúng hiện trạng `main/ccd1dbe` (12 bảng Gold, Java 17 Spring Boot Data Steward thay cho `FastAPI Web App` cũ, 178/178 tests PASS, 4 dashboards Superset 21 charts), gắn nhãn trung thực `IMPLEMENTED` / `TARGET_UPGRADE (U1–U6)` / `PLANNED/FUTURE`.
   - Đồng bộ tên 13 cột `FACT_CASHIER_SHIFT` theo DDL thực tế.
