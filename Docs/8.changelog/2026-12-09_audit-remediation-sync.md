# Changelog — Đồng bộ Tài liệu Chương 2 sau Khắc phục Audit (T8.1)

- **Ngày thực hiện**: 2026-12-09
- **Nhánh mã nguồn đối chiếu**: `tcmart_datalakehouse` (`fix/audit-remediation`, đến commit `5984faa`)
- **Tài liệu cập nhật**: `Docs/7.Tài liệu báo cáo/02_chuong_2_nghiep_vu_va_thiet_ke_he_thong.md`
- **Tài liệu bảo vệ (không chỉnh sửa)**: Toàn bộ tệp `.docx`, `Docs/6. Test/0.common/audit_kiem_tra_cheo_20261206.md` và các thư mục lịch sử khác.

## Các điểm đã đồng bộ khớp 100% mã nguồn & kết quả kiểm chứng thực tế

1. **Bảng 2.11 (Phân bổ tài nguyên Docker trên máy 16 GB RAM)**:
   - Cập nhật từ 8 container giả định cũ (`lakehouse-spark-worker`, tách Airflow 2.8.1 webserver/scheduler) sang đúng **7 container thực tế** vận hành theo 3 pha (`tcmart-mssql` `1.5g`, `tcmart-minio` `512m`, `tcmart-clickhouse` `1.5g`, `tcmart-airflow-db` `256m`, `tcmart-airflow` Airflow 2.9.3 `2.5g` chạy Spark `local[2]` offline JAR `/opt/spark-jars`, `tcmart-steward` `512m`, `tcmart-superset` `768m`).
2. **Quarantine Lifecycle & Data Steward (UC03 — Bảng 2.7 & Mục 2.3.2)**:
   - Đồng bộ trạng thái thực tế: `OPEN`, `EDITED_PENDING_RECHECK`, `RESOLVED`, `EXPIRED` (sau **30 ngày**, bỏ khẳng định sai "90 ngày / Cold Archive"), `OUTDATED` (khi Silver có phiên bản hợp lệ mới hơn) — chạy tự động cuối DAG `tcmart_daily_incremental` qua `MaintainQuarantineLifecycle.py`.
   - Đồng bộ nhãn nút `"Phê duyệt ngoại lệ"` (`ignore`), yêu cầu `reason` bắt buộc, nhật ký kiểm toán bất biến append-only `steward_decisions/<sha256>/<epoch_ms>.json` kèm `decided_by` & `decided_at`, và xác thực Spring Security HTTP Basic (`401` khi chưa đăng nhập, `/health` công khai). Làm rõ thao tác `ignore` không tự ý đưa bản ghi vi phạm vượt rào vào Silver.
3. **Ca thu ngân (`UC02` — Bảng 2.6, Bảng 2.9 & Bảng 2.13)**:
   - Đồng bộ đúng 13 cột thực tế của `gold.FACT_CASHIER_SHIFT` gồm `cash_sales_gross`, `expected_cash`, `closing_cash`, `variance_amount`, `audit_status` (`RISK_HIGH_SHORTAGE` khi `< -500.000`, `SHORTAGE`, `BALANCED`, `SURPLUS`).
4. **Atomic Staging Swap, 7 DIM SCD Type 2 & 5 FACT (UC01, UC04, Mục 2.3.4, Bảng 2.12, Bảng 2.13)**:
   - Sửa tên bảng tạm từ `gold_staging.*` sang `gold.<bảng>__stage_<uuid>`, bổ sung tệp dấu commit Bronze `_BATCH_COMMITTED`.
   - Khớp 100% tên cột, kiểu dữ liệu (`Int64` Surrogate Key, `DIM_DATE` 4.018 dòng gồm 60 ngày lễ dương lịch & âm lịch VN) và khóa `ORDER BY` theo DDL `infra/lakehouse/clickhouse/01_tao_bang_kho_du_lieu_gold.sql`.
   - Bổ sung cơ chế xử lý Kimball Quarantined Dimension Member cho `DIM_CUSTOMER` trong `UtilsSpark.lookup_dim_key`.
5. **Trung thực học thuật & Phân định 4 mức trạng thái (Mục 2.2.6 & Bảng 2.14 mới)**:
   - Bổ sung **Bảng 2.14** phân định rõ 4 mức (`Đã kiểm thử` / `Đã triển khai` / `Đã thiết kế` / `Đề xuất`) theo quy tắc `ACADEMIC_REPORT_RULES.md`: hạ khẳng định rõ ràng cho Split-tender đa phương thức trên nguồn POS, Tỷ giá FX (USD/EUR) qua Open Exchange Rates API thật, Procurement Gold (`FACT_GOODS_RECEIPT`) và tích hợp tự động E-commerce/Customer360.

## Bổ sung nghiệm thu cuối cùng (T8.2 — 09/12/2026)

- **Báo cáo kiểm tra chéo sau khắc phục (append-only)**: tạo mới `Docs/6. Test/0.common/audit_kiem_tra_cheo_20261209_sau_khac_phuc.md` tổng hợp bảng so sánh Trước/Sau, kết quả **178/178 tests PASS** (`145` Python unit + `8` Live integration + `25` Java Steward), bằng chứng lũy đẳng 100% trên 12/12 bảng Gold (`Run A == Run B v2`), giải trình `FACT_PAYMENT` vs `FACT_SALES` khớp 0,00 ₫, đối chiếu 10/10 KPI Superset vs ClickHouse và 4 lỗi thực chiến đã khắc phục (`4e08fc0`, `5fcff16`, `2eedf2c`, `c8645fa`).
- **Bộ 15 ảnh bằng chứng Chương 4**: lưu trọn vẹn tại `Docs/6. Test/0.common/audit_20261209_images/` phủ đủ 5 giao diện thật (Superset 4 dashboard, ClickHouse Play, Airflow, MinIO, Java Data Steward).
