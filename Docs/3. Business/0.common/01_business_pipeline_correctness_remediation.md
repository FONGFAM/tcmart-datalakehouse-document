# 1. Đặc tả sửa tính đúng đắn pipeline

- Ngày: 2026-10-21.
- Phạm vi: POS, Procurement, Gold, Data Steward và khả năng kiểm thử/tái lập.
- Đây là bổ sung cho các quyết định trước; không thay thế hoặc xóa tài liệu lịch sử.

## 1.1. Quy tắc nghiệm thu

1. Tên bảng JDBC phải khớp DDL SQL Server. Lỗi nguồn/đích bắt buộc làm job thất bại.
2. `line_total = quantity * unit_price - discount_amount`; giảm giá đầu phiếu là tổng giảm giá dòng. Vì vậy `total_amount = SUM(line_total)`, không trừ giảm giá lần thứ hai.
3. Chỉ đơn hoàn thành và thanh toán thành công được tính doanh thu; dữ liệu thiếu/null không được biến mất khỏi cả Silver và quarantine.
4. Chạy lại cùng dữ liệu không tăng số dòng hoặc tổng tiền Gold. Chỉ công bố bảng mới sau khi ghi và kiểm tra staging thành công; giữ bảng đang phục vụ nếu bước chuẩn bị lỗi.
5. Mỗi phiên bản SCD2 có surrogate key riêng. Fact tra phiên bản có hiệu lực theo thời điểm nghiệp vụ; phiên bản đầu tiên bao phủ lịch sử ban đầu.
6. Bronze giữ các batch theo ngày thay vì ghi đè tất cả lịch sử. Incremental phải tiếp nhận thay đổi đơn cũ và ca đóng muộn.
7. Iceberg là dữ liệu DQ chuẩn. Data Steward đọc snapshot JSONL xuất từ Iceberg; quyết định sửa/bỏ qua lưu riêng theo khóa `(source_table, source_id, rule_code)`, không sửa trực tiếp file dữ liệu Iceberg. Sửa được kiểm tra lại bởi pipeline trước khi vào Silver; bỏ qua không đồng nghĩa chấp nhận vào Silver.
8. Lỗi kết nối không được tự thay bằng dữ liệu mẫu gắn nhãn Live.
9. Procurement chọn đúng ngày, xử lý tất cả batch và upsert theo grain. Không coi warehouse là store khi chưa có ánh xạ nghiệp vụ rõ ràng.

## 1.2. Giới hạn phạm vi

- Không bổ sung nguồn mới, ML, Kafka hoặc dashboard mới trong đợt sửa lỗi này.
- Không chạy lại hoặc xóa dữ liệu thật để thử nghiệm. Integration sử dụng namespace thử nghiệm riêng và dọn đúng tài nguyên vừa tạo.
- Chưa tuyên bố nghiệm thu dữ liệu POS thực tế nếu SQL Server nguồn chưa sẵn sàng.
