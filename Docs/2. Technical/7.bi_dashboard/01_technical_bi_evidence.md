# 1. Technical — BI và bằng chứng bảo vệ

## 1.1. Công việc

1. Tạo query ClickHouse cho từng chỉ số.
2. Gắn run ID và thời điểm dữ liệu.
3. Hiển thị DQ counts, quarantine status và pipeline duration.
4. Lưu bằng chứng Airflow/Superset theo runbook.

## 1.2. Kiểm thử

1. Query trả dữ liệu đúng ngày.
2. Dashboard phân biệt POS và nguồn bổ sung.
3. Số liệu đối chiếu được với audit log.
