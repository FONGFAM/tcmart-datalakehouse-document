# 1. Nhật Ký Hoàn Thành: Chuẩn Hóa Toàn Bộ File Mã Nguồn Sang PascalCase

**Tác vụ 0.2:** Đổi tên toàn bộ file code Python sang PascalCase

- **Tên task:** Refactor toàn bộ tên file code Python trong thư mục `src/` (jobs, shared utils, Airflow DAGs) từ snake_case sang PascalCase, cập nhật các đường dẫn gọi script và import nội bộ.
- **Loại task:** `refactor`
- **Người thực hiện:** Antigravity (Pair Programming with User)
- **Thời gian hoàn thành:** `2026-10-19 16:38`
- **Tham chiếu Nghiệp vụ:** `Docs/3. Business/0.common/06_multi_source_landscape.md`
- **Tham chiếu Plan:** `Docs/4. Plan/0.common/0.6_plan_multi_source_lakehouse_expansion.md`
- **Git Commit:** `refactor: chuyen doi toan bo file code python sang chuan pascal case`

---

- **Chi tiết thực hiện:**
  - `src/jobs/transform/cleanse_and_validate_data.py` $\rightarrow$ `CleanseAndValidateData.py`
  - `src/jobs/load_gold/build_dimensions.py` $\rightarrow$ `BuildDimensions.py`
  - `src/jobs/load_gold/build_dim_date.py` $\rightarrow$ `BuildDimDate.py`
  - `src/jobs/load_gold/build_fact_sales.py` $\rightarrow$ `BuildFactSales.py`
  - `src/jobs/load_gold/build_fact_cashier_shift.py` $\rightarrow$ `BuildFactCashierShift.py`
  - `src/jobs/audit/audit_cash_variance.py` $\rightarrow$ `AuditCashVariance.py`
  - `src/shared/utils_cleaning.py` $\rightarrow$ `UtilsCleaning.py`
  - `src/shared/utils_spark.py` $\rightarrow$ `UtilsSpark.py`
  - `src/orchestration/dags/dag_daily_incremental.py` $\rightarrow$ `DagDailyIncremental.py`
  - `src/orchestration/dags/dag_init_historical.py` $\rightarrow$ `DagInitHistorical.py`
  - Cập nhật import `from UtilsSpark import ...` và `from UtilsCleaning import ...` trong toàn bộ các file.
  - Cập nhật `src/shared/__init__.py` hỗ trợ cả export và alias tương thích ngược `sys.modules`.
  - Cập nhật `bash_command` gọi script trong các Airflow DAGs.
  - Cập nhật tài liệu Kế hoạch (`0.6_plan_multi_source_lakehouse_expansion.md`), Sơ đồ (`03_multi_source_architecture.mmd`) và Tiêu chuẩn đặt tên (`04_naming_and_coding_standards.md`).
  - Kiểm thử `python -m py_compile` toàn bộ 16 file Python thành công 100% (0 errors).

---

- **Rollback (Kế hoạch hoàn tác khi có sự cố):**
  - Chạy `git checkout` để khôi phục commit trước đó nếu có sự cố.
