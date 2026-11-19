# 1. Technical — Silver DQ và đối soát

## 1.1. Công việc

1. Tách validation record-level và cross-table.
2. Tạo quarantine Silver -> Gold.
3. Tối ưu Spark theo batch/partition.
4. Trả exit code khác 0 khi DQ hoặc hạ tầng thất bại.

## 1.2. Kiểm thử

1. Historical và incremental idempotent.
2. Missing key và duplicate business key bị bắt.
3. Spark hoàn thành trong resource budget.
