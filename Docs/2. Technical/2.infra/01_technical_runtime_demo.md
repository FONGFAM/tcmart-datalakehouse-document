# 1. Technical — Hạ tầng runtime và demo

## 1.1. Công việc

1. Bootstrap MinIO buckets tự động.
2. Bootstrap SQL Server schema/seed có thể chạy lặp.
3. Kiểm tra healthcheck, network, volume và resource limit.
4. Chuẩn hóa secret injection và Airflow startup cross-platform.

## 1.2. Kiểm thử

1. Source và Lakehouse khởi động độc lập.
2. Service unhealthy chặn bước phụ thuộc.
3. Không cần thao tác thủ công để tạo bucket hoặc user.
