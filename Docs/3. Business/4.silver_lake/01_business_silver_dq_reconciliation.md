# 1. Business — Silver DQ và đối soát

## 1.1. Quy tắc

1. DQ Silver kiểm tra lỗi liên bảng và liên nguồn.
2. Order/detail/payment phải cân bằng.
3. Missing dimension key là lỗi trước Gold.
4. Lỗi critical phải vào quarantine.

## 1.2. Nghiệm thu

1. Lỗi reconciliation bị chặn.
2. Bản ghi đạt mới được chuyển tiếp.
