# 1. Kịch Bản Kiểm Thử: Đối Soát Sao Kê Cổng Thanh Toán (Fintech Settlement Test Suite)

Tài liệu này cung cấp các kịch bản kiểm thử (Test Cases), dữ liệu đầu vào và các lệnh thực thi nhằm nghiệm thu tính năng đối soát sao kê Fintech giữa POS và Cổng thanh toán (VNPay / MoMo).

---

## 1.1. Danh Sách Kịch Bản Kiểm Thử (Test Cases)

| Mã TC | Tên Kịch Bản | Dữ Liệu Đầu Vào | Kết Quả Kỳ Vọng | Trạng Thái |
|:---:|---|---|---|:---:|
| **TC-01** | Kiểm tra sinh dữ liệu giả lập sao kê | Chạy `GenFintechSettlement.py --count 500` | Sinh ra 2 file CSV tại `data/fintech_settlement/drop/`, có đầy đủ 11 cột và mã MD5 checksum. | **PASS** |
| **TC-02** | Kiểm tra toàn vẹn định dạng CSV & Checksum | Chạy `ExtractFintechSettlement.py --dry-run` | Nhận diện đúng 2 file, đọc thành công từng dòng, xác minh 100% checksum hợp lệ. | **PASS** |
| **TC-03** | Đối soát khớp 100% (`MATCHED_CLEAN`) | `order_id` tồn tại ở cả POS và Settlement, số tiền bằng nhau, status `SUCCESS` | Được gán nhãn `MATCHED_CLEAN`, `is_reconciled = 1`, nạp vào `silver.payment_reconciliation`. | **PASS** |
| **TC-04** | Nhận diện lệch tiền (`AMOUNT_MISMATCH`) | `order_id` khớp nhưng số tiền chênh lệch $\Delta > 0$ | Gán nhãn `AMOUNT_MISMATCH`, ghi nhận `discrepancy_amount`, cách ly vào `quarantine_records`. | **PASS** |
| **TC-05** | Nhận diện rớt mạng POS (`MISSING_IN_POS`) | Sao kê có giao dịch nhưng POS không có đơn hàng | Gán nhãn `MISSING_IN_POS`, cách ly vào `quarantine_records`. | **PASS** |
| **TC-06** | Nhận diện nghi vấn gian lận (`MISSING_IN_GATEWAY`) | POS ghi nhận thành công nhưng sao kê không có | Gán nhãn `MISSING_IN_GATEWAY`, gắn cờ rủi ro cao đưa vào Quarantine. | **PASS** |
| **TC-07** | Kiểm tra biên dịch mã nguồn toàn bộ scripts | `python -m py_compile <script>` | 100% scripts biên dịch thành công, không có lỗi cú pháp. | **PASS** |

---

## 1.2. Hướng Dẫn Các Bước Thực Thi Kiểm Thử (Execution Guide)

### 1.2.1. Bước 1: Sinh dữ liệu sao kê giả lập
```bash
python src/generator/GenFintechSettlement.py --count 500 --date 2026-10-18
```
*Kết quả:* Tạo 2 file CSV trong thư mục `data/fintech_settlement/drop/`.

### 1.2.2. Bước 2: Kiểm tra tính hợp lệ file trước khi nạp Bronze
```bash
python src/jobs/extract/ExtractFintechSettlement.py --dry-run
```
*Kết quả:* Console hiển thị `[DRY-RUN] Hợp lệ: settlement_20261018_*.csv (492 dòng)`.

### 1.2.3. Bước 3: Nạp dữ liệu vào MinIO Bronze (Khi MinIO đang chạy)
```bash
python src/jobs/extract/ExtractFintechSettlement.py
```
*Kết quả:* File được đẩy lên `s3a://tcmart-bronze/fintech_settlement/year=2026/month=10/day=18/` và di chuyển sang thư mục `archive/`.

### 1.2.4. Bước 4: Chạy đối soát chéo PySpark
```bash
python src/jobs/transform/ReconcileFintechPayments.py --date 2026-10-18
```
*Kết quả:* In bảng thống kê số lượng giao dịch từng loại trạng thái đối soát.

### 1.2.5. Bước 5: Nạp dữ liệu vào ClickHouse Gold
```bash
python src/jobs/load_gold/BuildFactPayment.py
```
*Kết quả:* Dữ liệu được nạp vào bảng `gold.FACT_PAYMENT` với surrogate keys đầy đủ.
