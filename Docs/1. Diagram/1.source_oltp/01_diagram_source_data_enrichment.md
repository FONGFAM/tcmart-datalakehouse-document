# 1. Diagram — Làm giàu nguồn dữ liệu

## 1.1. Sơ đồ cần cập nhật

1. POS SQL Server và nguồn bổ sung.
2. Generator/push data tách khỏi Airflow.
3. Luồng source contract, manifest và Bronze.

## 1.2. Quy tắc biểu diễn

1. Đánh dấu nguồn `IMPLEMENTED`, `PARTIAL` hoặc `PLANNED`.
2. Không nối trực tiếp generator vào Gold.
3. Ghi rõ điểm kiểm tra checksum và schema.
