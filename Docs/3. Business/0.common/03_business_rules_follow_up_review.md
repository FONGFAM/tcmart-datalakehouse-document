# 1. Quy tắc Business — Theo dõi góp ý review

## 1.1. Quarantine

1. Bản ghi sửa trên UI phải quay lại hàng đợi recheck.
2. Approve chỉ áp dụng cho rule được chỉ định.
3. Bản ghi quá hạn chuyển `EXPIRED`.
4. Bản ghi cũ khi nguồn có version mới chuyển `OUTDATED`.

## 1.2. Đa nguồn

1. DQ Bronze kiểm tra lỗi từng bản ghi.
2. DQ Silver kiểm tra đồng nhất, đối soát và liên kết dimension.
3. Gold chỉ nhận dữ liệu đã đạt DQ hoặc có exception được audit.
