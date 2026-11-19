# 1. Technical — Airflow và phục hồi

## 1.1. Công việc

1. Khai báo dependency extract, DQ, Silver và Gold.
2. Cấu hình retry, timeout và backoff.
3. Ghi audit từng task.
4. Bảo đảm logical date rerun idempotent.

## 1.2. Kiểm thử

1. DAG import pass.
2. Task fail sau khi hết retry.
3. Rerun không tạo duplicate.
