# 1. Nhật Ký Hoàn Thành: Thiết Lập Tài Liệu Nghiệp Vụ Tổng Quan Toàn Dự Án

**Tác vụ 0.3:** Xây dựng tài liệu đặc tả nghiệp vụ tổng quan toàn dự án (Master Business Specification)

- **Tên task:** Hoàn thành tài liệu đặc tả nghiệp vụ chi tiết toàn diện cho toàn bộ hệ sinh thái TC MART Data Lakehouse, bao quát cả SQL (SQL Server, PostgreSQL, Oracle), NoSQL (MongoDB, JSON Documents, Clickstream), Files (Excel, XML, CSV) và REST API.
- **Loại task:** `tài liệu`
- **Người thực hiện:** Antigravity (Pair Programming with User)
- **Thời gian hoàn thành:** `2026-10-19 17:25`
- **Tham chiếu Nghiệp vụ:** `Docs/3. Business/0.common/07_tong_quan_nghiep_vu_toan_du_an.md`
- **Tham chiếu Plan:** `Docs/4. Plan/0.common/0.6_plan_multi_source_lakehouse_expansion.md`
- **Git Commit:** `docs: thiet lap tai lieu dac ta nghiep vu tong quan toan du an master business spec`

---

- **Chi tiết thực hiện:**
  - Nghiên cứu và phân tích sâu toàn bộ 7 file Word (`.docx`), 2 file Excel (`.xlsx`), các sơ đồ và scripts SQL trong 2 thư mục gốc `DataLakehouse/` và `DWH/`.
  - Tạo mới file `Docs/3. Business/0.common/07_tong_quan_nghiep_vu_toan_du_an.md` gồm 7 chương chi tiết:
    1. Bối cảnh chuỗi bán lẻ đa kênh TC MART và các "nỗi đau" vận hành.
    2. Hệ sinh thái 3 nhóm nguồn dữ liệu: SQL (SQL Server, Postgres, Oracle), NoSQL (MongoDB, JSONL Clickstream), Tập tin nghiệp vụ (Excel, XML, CSV) và Dịch vụ công (REST APIs).
    3. 4 mẫu hình Ingestion kinh điển (JDBC Batch, CDC, Event-Driven, API Polling) hội tụ về Raw Bronze MinIO Append-only.
    4. Quản trị Data Quality 2 cấp (Auto-cleanse & Quarantine Data Steward Portal) và 4 bộ quy tắc đối soát chéo (Cross-Source Reconciliation).
    5. Mô hình hóa Core DWH Galaxy Schema (7 Conformed Dims, 5 Facts hạt nhân, 4 Data Marts).
    6. Mô hình Machine Learning Prophet / SARIMA dự báo nhu cầu hàng hóa kết hợp chu kỳ Lịch Âm Việt Nam và Thời tiết.
    7. Chiến lược triển khai phân nhánh tính năng độc lập (Modular Feature Branching) và tối ưu hóa ngân sách RAM 16GB.

---

- **Rollback (Kế hoạch hoàn tác khi có sự cố):**
  - Chạy `git checkout` để hoàn tác nếu cần.
