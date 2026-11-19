# 1. Thiết kế Technical — Theo dõi góp ý review

## 1.1. Các lớp xử lý

1. Source contract và manifest.
2. Bronze immutable batch.
3. Silver validation và reconciliation.
4. Gold staging/exchange.
5. Airflow retry, timeout và audit.

## 1.2. Trạng thái kỹ thuật

1. `IMPLEMENTED`: POS baseline, MinIO, Spark, ClickHouse và Airflow DAG.
2. `PARTIAL`: quarantine đa chặng, Data Steward và live end-to-end.
3. `PLANNED`: expire, outdated, ignore rule và nguồn bổ sung.
