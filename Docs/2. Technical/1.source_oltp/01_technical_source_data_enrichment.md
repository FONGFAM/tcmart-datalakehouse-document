# 1. Technical — Làm giàu nguồn dữ liệu

## 1.1. Công việc

1. Chốt schema, business key, partition và checksum.
2. Chuẩn hóa generator/push data độc lập với Airflow.
3. Tạo manifest số file, số bản ghi và checksum.
4. Bổ sung fixture lỗi cho file rỗng, truncate, sai schema và duplicate.

## 1.2. Kiểm thử

1. Ingest thành công dữ liệu hợp lệ.
2. Retry không tạo duplicate.
3. Lỗi input trả trạng thái fail rõ ràng.
