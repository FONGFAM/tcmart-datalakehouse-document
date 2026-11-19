# 1. Báo Cáo Hoàn Thành: Nâng Cấp Vòng Đời Quarantine & Bộ Sinh Dữ Liệu Demo 7 Ngày

**Tác vụ 1.1:** Hoàn thiện vòng đời Quarantine Store, Data Steward UI và bộ sinh 7 ngày dữ liệu liên tục kèm kịch bản bảo vệ

- **Tên task:** Hiện thực hóa các yêu cầu còn thiếu trong kế hoạch hậu review 03/11 (`0.4_plan_follow_up_after_supervisor_review.md`, `3.1_plan`, `7.1_plan`): mở rộng 6 trạng thái vòng đời Quarantine (`OPEN`, `EDITED_PENDING_RECHECK`, `APPROVED_WITH_EXCEPTION`, `EXPIRED`, `OUTDATED`, `RESOLVED`), cơ chế phát hiện bản ghi hết hạn (SLA 30 ngày), cơ chế phát hiện bản ghi lỗi thời khi nguồn cập nhật, bộ sinh dữ liệu tự động 7 ngày cho 5 nguồn (`GenerateDemo7Days.py`), và tài liệu Demo Runbook bảo vệ ĐATN.
- **Loại task:** `feature` / `làm mới`
- **Người thực hiện:** Senior Data Engineer (Antigravity)
- **Thời gian hoàn thành:** `2026-11-12 10:40`
- **Tham chiếu Nghiệp vụ:** `Docs/3. Business/0.common/` & `review-3.11.md`
- **Tham chiếu Plan:** `Docs/4. Plan/0.common/0.4_plan_follow_up_after_supervisor_review.md`, `Docs/4. Plan/3.bronze_lake/3.1_plan_bronze_ingestion_and_quarantine.md`, `Docs/4. Plan/7.bi_dashboard/7.1_plan_bi_dashboard_and_defense_evidence.md`
- **Git Commit:** `feat: nang cap quarantine lifecycle bo sinh 7 ngay demo va runbook bao ve`

---

### Chi tiết thực hiện:

1. **Nâng cấp `src/shared/QuarantineStore.py`**:
   - Định nghĩa bộ hằng số trạng thái: `STATUS_OPEN`, `STATUS_EDITED_PENDING_RECHECK`, `STATUS_APPROVED_WITH_EXCEPTION`, `STATUS_EXPIRED`, `STATUS_OUTDATED`, `STATUS_RESOLVED`.
   - Bổ sung hàm `evaluate_record_lifecycle()`: Xử lý chuyển đổi trạng thái bản ghi lỗi theo thời gian (quá 30 ngày $\rightarrow$ `EXPIRED`), theo cập nhật nguồn ($\rightarrow$ `OUTDATED`), theo hành động duyệt ngoại lệ ($\rightarrow$ `APPROVED_WITH_EXCEPTION`), và theo kết quả chạy lại kiểm thử ($\rightarrow$ `RESOLVED`).
   - Bổ sung hàm `identify_outdated_quarantine_keys()` và `identify_expired_quarantine_keys()` phục vụ lọc tự động.
   - Định nghĩa các chặng phân loại lỗi: `STAGE_BRONZE_TO_SILVER` và `STAGE_SILVER_TO_GOLD`.

2. **Xây dựng bộ điều phối sinh dữ liệu 7 ngày `src/generator/GenerateDemo7Days.py`**:
   - Sinh tự động dữ liệu 7 ngày liên tục (2026-10-15 đến 2026-10-21) cho toàn bộ 5 nguồn dữ liệu (Fintech, Ecom, Kho vận, Tỷ giá SBV, Thời tiết).
   - Tích hợp các kịch bản dị biệt có chủ đích theo từng ngày để phục vụ demo trước hội đồng.
   - Xuất file manifest `data/demo_manifest_7days.json` tổng hợp 49 file dữ liệu đầu ra và các ca kiểm thử tương ứng.

3. **Biên soạn Cẩm nang Demo Runbook `Docs/6. Test/0.common/demo_runbook_va_kich_ban_bao_ve.md`**:
   - Lộ trình 5 pha trình diễn thực tế từ Airflow, MinIO, Data Steward Console đến ClickHouse Gold Marts và Apache Superset.
   - Cẩm nang trả lời 4 câu hỏi phản biện cốt lõi mà Thầy hướng dẫn đã nhấn mạnh.
   - Cung cấp các câu truy vấn SQL mẫu trên ClickHouse phục vụ kiểm chứng trực tiếp.

4. **Xây dựng bộ kiểm thử tự động hóa mới**:
   - `tests/unit/test_quarantine_lifecycle.py`: 9 test cases kiểm thử toàn bộ các chuyển đổi trạng thái và tính bất biến của trạng thái kết thúc (100% PASS).
   - `tests/unit/test_demo_generator_7days.py`: Kiểm thử tính liên tục và toàn vẹn của 49 files trong dataset 7 ngày (100% PASS).
   - Tổng cộng toàn bộ test suite non-spark đạt **69/69 test cases PASS (100%)**.

---

### Rollback (Kế hoạch hoàn tác khi có sự cố):

- Revert commit trên nhánh `feature/quarantine-lifecycle-and-demo`:
  ```bash
  git checkout main
  git branch -D feature/quarantine-lifecycle-and-demo
  ```
- Xóa các file mới tạo nếu muốn phục hồi trạng thái cũ:
  ```bash
  rm src/generator/GenerateDemo7Days.py
  rm tests/unit/test_quarantine_lifecycle.py
  rm tests/unit/test_demo_generator_7days.py
  rm Docs/6.\ Test/0.common/demo_runbook_va_kich_ban_bao_ve.md
  ```
