# Project AI Rules & Constraints — TC MART Data Lakehouse

## 1. Documentation Preservation Rule
- **AI MUST NEVER EDIT OR MODIFY EXISTING DOCUMENTATION BY DEFAULT**:
  AI agents are strictly forbidden from modifying, overwriting, deleting, or relocating existing documentation files in the `Docs/` folder or root workspace unless the user explicitly commands it.
- **Business/Technical synchronization exception**:
  When the user explicitly requests synchronization with the current `src/` implementation,
  AI may overwrite existing documents only under `Docs/3. Business/` and `Docs/2. Technical/`.
  The updated document must reflect the current source behavior and must not invent unsupported
  requirements. Every overwrite must be recorded in the root `changelog/` folder.
- **Protected documentation areas**:
  `Docs/1. Diagram/`, `Docs/4. Plan/`, `Docs/5. Done/`, `Docs/6. Test/` and all other
  existing documentation remain protected and append-only unless the user gives a separate,
  explicit instruction.
- **Maintain Clean 6-Directory Structure**:
  To tối ưu hóa cho đồ án cá nhân, hệ thống tài liệu được chuẩn hóa thành đúng 6 thư mục chức năng (`1. Diagram`, `2. Technical`, `3. Business`, `4. Plan`, `5. Done`, `6. Test`). Đã lược bỏ tầng Review do không làm việc nhóm.
- **Append-Only Evolution**:
  Khi cập nhật tài liệu ngoài phạm vi Business/Technical overwrite được cho phép, không xóa bỏ
  các quyết định lịch sử. Giữ nguyên văn bản cũ và bổ sung nội dung điều chỉnh ở cuối văn bản.
- **Changelog bắt buộc**:
  Mọi lần ghi đè tài liệu Business hoặc Technical phải tạo/cập nhật một entry trong
  `changelog/`, ghi ngày, file bị ảnh hưởng, lý do, nguồn đối chiếu trong `src/`, nội dung
  thay đổi và tác động tương thích.

## 2. Naming Standards (Quy Chuẩn Đặt Tên Bắt Buộc)
- **Tài liệu (`Docs/`)**:
  - Tên file và thư mục: Toàn bộ chữ thường `snake_case`; file trong `0.common` dùng `0.1_*`, file trong `1.source_oltp` dùng `1.1_*` và tương tự cho các module.
  - Phân cấp module thống nhất bên trong cả 6 thư mục:
    - `0.common/`: Kiến trúc và quy định dùng chung
    - `1.source_oltp/`: CSDL nguồn bán lẻ POS
    - `2.infra/`: Hạ tầng Docker (SQL Server, MinIO, Spark, ClickHouse, Airflow)
    - `3.bronze_lake/`: Tầng dữ liệu thô Bronze
    - `4.silver_lake/`: Tầng dữ liệu sạch Silver (Star Schema Fact/Dim)
    - `5.gold_lake/`: Tầng dữ liệu phân tích Gold Marts
    - `6.pipeline/`: Điều phối Airflow DAGs & PySpark ETL
    - `7.bi_dashboard/`: Báo cáo trực quan hóa
- **Mã nguồn & Scripts (`infra/`, `src/`)**:
  - Script tuần tự: Có tiền tố số thứ tự rõ ràng (`01_init_retail_pos_schema.sql`, `02_seed_mock_data.sql`).
  - Script xử lý / PySpark / Airflow DAG: Chữ thường `snake_case` (ví dụ: `dag_pos_bronze_daily.py`, `job_clean_orders.py`).

## 3. Engineering Workflow
Mọi tác vụ triển khai kỹ thuật tuân thủ vòng lặp:
1. **Business**: Xác định quy tắc nghiệp vụ tại `Docs/3. Business/`.
2. **Plan**: Lập kế hoạch các bước chi tiết tại `Docs/4. Plan/`.
3. **Execution & Done**: Viết code/pipeline, kiểm thử và ghi log tại `Docs/5. Done/`.
4. **Diagram & Test**: Cập nhật sơ đồ tại `Docs/1. Diagram/` và viết kịch bản kiểm thử tại `Docs/6. Test/`.
