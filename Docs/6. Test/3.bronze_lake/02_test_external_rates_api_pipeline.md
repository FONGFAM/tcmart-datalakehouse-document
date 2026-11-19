# 1. Kịch Bản Kiểm Thử: Pipeline Tỷ Giá Ngoại Tệ & Khí Tượng (Test Suite)

Tài liệu này cung cấp các kịch bản kiểm thử (Test Cases), dữ liệu đầu vào và các lệnh thực thi nhằm nghiệm thu tính năng thu thập REST API tỷ giá, thời tiết và thuật toán kiểm toán gian lận tỷ giá POS (Anti-Fraud FX Variance).

---

## 1.1. Danh Sách Kịch Bản Kiểm Thử (Test Cases)

| Mã TC | Tên Kịch Bản | Dữ Liệu Đầu Vào | Kết Quả Kỳ Vọng | Trạng Thái |
|:---:|---|---|---|:---:|
| **TC-01** | Kiểm tra thu thập/sinh dữ liệu JSON vĩ mô | Chạy `FetchExternalRates.py` | Sinh ra `market_rates_*.json` (5 cặp tỷ giá) và `weather_stores_*.json` (10 siêu thị). | **PASS** |
| **TC-02** | Kiểm tra tính hợp lệ cấu trúc JSON | Chạy `ExtractExternalRates.py --dry-run` | Nhận diện đúng 2 file JSON, kiểm tra 100% hợp lệ cú pháp. | **PASS** |
| **TC-03** | Chuẩn hóa bảng tỷ giá thị trường | File JSON tỷ giá Bronze | Tạo `dim_exchange_rate` với đầy đủ các cột `currency_code`, `benchmark_rate`, `effective_date`. | **PASS** |
| **TC-04** | Kiểm toán tỷ giá hợp lệ (`CLEAN_FX`) | Giao dịch POS ngoại tệ có $\text{Variance} \le 1.5\%$ | Gán nhãn `CLEAN_FX`, nạp vào `silver.audit_fx_transactions`. | **PASS** |
| **TC-05** | Nhận diện cảnh báo độ lệch tỷ giá (`WARNING_FX`) | Giao dịch POS ngoại tệ có $1.5\% < \text{Variance} \le 3.0\%$ | Gán nhãn `WARNING_FX`, đưa vào danh sách theo dõi của Kế toán. | **PASS** |
| **TC-06** | Nhận diện gian lận tỷ giá (`SUSPICIOUS_FX`) | Giao dịch POS ngoại tệ có $\text{Variance} > 3.0\%$ | Gán nhãn `SUSPICIOUS_FX`, tách dòng vi phạm đưa vào `Quarantine`. | **PASS** |
| **TC-07** | Nạp dữ liệu thị trường vào ClickHouse Gold | Dữ liệu Silver đã làm sạch | Lookup Surrogate Keys, nạp vào `DIM_EXCHANGE_RATE` và `FACT_STORE_WEATHER`. | **PASS** |
| **TC-08** | Biên dịch mã nguồn toàn bộ scripts | `python -m py_compile <script>` | 100% scripts biên dịch thành công không có lỗi cú pháp. | **PASS** |

---

## 1.2. Hướng Dẫn Các Bước Thực Thi Kiểm Thử (Execution Guide)

### 1.2.1. Bước 1: Kéo hoặc sinh dữ liệu tỷ giá & thời tiết
```bash
python src/generator/FetchExternalRates.py --date 2026-10-18
```
*Kết quả:* Tạo 2 file JSON trong thư mục `data/market_rates/drop/`.

### 1.2.2. Bước 2: Kiểm tra cấu trúc file trước khi nạp Bronze
```bash
python src/jobs/extract/ExtractExternalRates.py --dry-run
```
*Kết quả:* Console hiển thị `[DRY-RUN] Hợp lệ: market_rates_20261018.json` và `weather_stores_20261018.json`.

### 1.2.3. Bước 3: Nạp dữ liệu vào MinIO Bronze (Khi MinIO đang chạy)
```bash
python src/jobs/extract/ExtractExternalRates.py
```
*Kết quả:* File được đẩy lên `s3a://tcmart-bronze/market_rates/year=2026/month=10/day=18/` và di chuyển sang thư mục `archive/`.

### 1.2.4. Bước 4: Chạy PySpark kiểm toán tỷ giá và bóc tách thời tiết
```bash
python src/jobs/transform/AuditFxAndWeather.py --date 2026-10-18
```
*Kết quả:* Bóc tách các bảng `dim_exchange_rate`, `weather_store_daily`, `audit_fx_transactions`, in thống kê số lượng giao dịch từng loại rủi ro tỷ giá.

### 1.2.5. Bước 5: Nạp bảng thị trường vào ClickHouse Gold
```bash
python src/jobs/load_gold/BuildMarketDim.py
```
*Kết quả:* Nạp tỷ giá và khí tượng vào ClickHouse Gold.
