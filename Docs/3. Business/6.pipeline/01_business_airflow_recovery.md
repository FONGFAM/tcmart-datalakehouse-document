# 1. Business — Airflow và phục hồi

## 1.1. Quy tắc

1. Push data và ETL là hai hoạt động độc lập.
2. Historical và Daily Incremental có lịch riêng.
3. Task lỗi không được tạo success giả.

## 1.2. Nghiệm thu

1. Có lịch sử chạy 7 ngày.
2. Có kịch bản retry và recovery.
