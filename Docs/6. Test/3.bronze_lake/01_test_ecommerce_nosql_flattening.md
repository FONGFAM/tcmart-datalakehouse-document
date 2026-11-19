# 1. Kịch Bản Kiểm Thử: Bóc Tách Bán Cấu Trúc NoSQL E-Commerce & Customer 360 (Test Suite)

Tài liệu này cung cấp các kịch bản kiểm thử (Test Cases), dữ liệu đầu vào và các lệnh thực thi nhằm nghiệm thu tính năng xử lý dữ liệu bán cấu trúc JSON Lines và hợp nhất Customer 360.

---

## 1.1. Danh Sách Kịch Bản Kiểm Thử (Test Cases)

| Mã TC | Tên Kịch Bản | Dữ Liệu Đầu Vào | Kết Quả Kỳ Vọng | Trạng Thái |
|:---:|---|---|---|:---:|
| **TC-01** | Kiểm tra sinh dữ liệu giả lập JSON Lines | Chạy `GenEcommerceEvents.py --count 500` | Sinh file `.jsonl` tại `data/ecommerce_logs/drop/`, có cấu trúc lồng `device_info`, `cart_summary`, và mảng `items`. | **PASS** |
| **TC-02** | Kiểm tra cú pháp JSON từng dòng | Chạy `ExtractEcommerceEvents.py --dry-run` | Nhận diện đúng file, duyệt 500 dòng, 100% dòng là JSON hợp lệ. | **PASS** |
| **TC-03** | Bóc tách phẳng đơn hàng (`ecommerce_orders`) | File `.jsonl` có các sự kiện `ORDER_PLACED` | Tạo DataFrame phẳng cấp độ đơn hàng với các trường bóc từ `device_info` và `order_payload`. | **PASS** |
| **TC-04** | Bóc tách mảng lồng `items` bằng hàm `explode` | Sự kiện `ORDER_PLACED` có mảng `items` gồm 1 đến 4 sản phẩm | Mỗi phần tử trong mảng trở thành 1 dòng trong `ecommerce_order_items`, bảo toàn `line_no` và `line_total`. | **PASS** |
| **TC-05** | Chuẩn hóa số điện thoại theo E.164 | SĐT đầu vào: `091...`, `+8491...`, `8491...`, `091.xxx.xxxx` | Tất cả được chuẩn hóa về định dạng duy nhất: `+8491...`. | **PASS** |
| **TC-06** | Hợp nhất Customer 360 & Định danh Đa Kênh | Khách hàng có trên cả POS và Online App | Gán cờ `is_omnichannel_customer = 1`, cộng gộp `total_clv = offline + online`, xếp hạng hội viên chính xác. | **PASS** |
| **TC-07** | Nhận diện và cách ly đơn hàng lỗi | Đơn hàng có `total_amount <= 0` hoặc số điện thoại không hợp lệ | Tự động loại khỏi bảng Silver sạch và chuyển vào vùng `Quarantine`. | **PASS** |
| **TC-08** | Biên dịch mã nguồn toàn bộ scripts | `python -m py_compile <script>` | 100% scripts biên dịch thành công không có lỗi cú pháp. | **PASS** |

---

## 1.2. Hướng Dẫn Các Bước Thực Thi Kiểm Thử (Execution Guide)

### 1.2.1. Bước 1: Sinh dữ liệu sự kiện bán cấu trúc giả lập
```bash
python src/generator/GenEcommerceEvents.py --count 500 --date 2026-10-18
```
*Kết quả:* Tạo file `data/ecommerce_logs/drop/app_events_20261018_batch01.jsonl`.

### 1.2.2. Bước 2: Kiểm tra cú pháp và tính toàn vẹn JSON
```bash
python src/jobs/extract/ExtractEcommerceEvents.py --dry-run
```
*Kết quả:* Console hiển thị `[DRY-RUN] Hợp lệ: app_events_20261018_batch01.jsonl (500 sự kiện)`.

### 1.2.3. Bước 3: Nạp dữ liệu vào MinIO Bronze (Khi MinIO đang chạy)
```bash
python src/jobs/extract/ExtractEcommerceEvents.py
```
*Kết quả:* File được đẩy lên `s3a://tcmart-bronze/ecommerce_logs/year=2026/month=10/day=18/` và di chuyển sang thư mục `archive/`.

### 1.2.4. Bước 4: Chạy PySpark bóc tách mảng lồng và hợp nhất Customer 360
```bash
python src/jobs/transform/FlattenAndCleanseEcommerce.py --date 2026-10-18
```
*Kết quả:* Bóc tách các bảng `ecommerce_orders`, `ecommerce_order_items`, `dim_customer_360`, in tỷ lệ khách hàng đa kênh.

### 1.2.5. Bước 5: Nạp doanh số đơn hàng online vào ClickHouse Gold
```bash
python src/jobs/load_gold/BuildCustomer360.py
```
*Kết quả:* Nạp các dòng chi tiết bán hàng online vào bảng `gold.FACT_SALES`.
