# 1. Đặc Tả Nghiệp Vụ: Dịch Vụ Công & Ngoại Cảnh — Tỷ Giá Ngoại Tệ & Khí Tượng (External REST APIs)

> Status: IMPLEMENTED/PARTIAL
> Verified against: integration/lakehouse-baseline/6b14d52
> Last verified: 2026-11-03

> **Implementation boundary:** Generator, extractor và audit job đã có trong
> baseline. Việc thu thập production theo lịch, dữ liệu thời tiết đầy đủ và
> live quarantine/BI validation vẫn cần runtime evidence trước khi đánh dấu
> `IMPLEMENTED` hoàn toàn.

Tài liệu này quy định chi tiết nghiệp vụ thu thập dữ liệu vĩ mô bên ngoài (External Public REST APIs) gồm Tỷ giá hối đoái ngoại tệ và Dữ liệu thời tiết theo tọa độ siêu thị, cùng thuật toán kiểm toán chênh lệch tỷ giá chống gian lận thu ngân (Anti-Fraud FX Variance Engine) của chuỗi siêu thị TC MART.

---

## 1.1. Bối Cảnh Nghiệp Vụ & Động Lực

Tại các chi nhánh siêu thị TC MART đặt tại khu du lịch, trung tâm thương mại lớn (Flagship Quận 1 TP.HCM, Hoàn Kiếm Hà Nội, Sơn Trà Đà Nẵng), lượng khách du lịch quốc tế thanh toán trực tiếp bằng ngoại tệ tiền mặt (USD, EUR, CNY) chiếm khoảng 3-5% tổng số giao dịch tiền mặt.

### 1.1.1. Rủi ro nghiệp vụ thực tế:
1. **Gian lận tỷ giá thu ngân (FX Exchange Fraud)**:
   - Thu ngân tại quầy tự tay nhập tỷ giá quy đổi ngoại tệ sang VND trên phần mềm POS khi khách thanh toán.
   - Nếu thu ngân cố tình nhập tỷ giá thấp hơn tỷ giá thực tế (VD: Tỷ giá thực tế 1 USD = 25,400 VND nhưng thu ngân gõ 23,000 VND), khách sẽ phải trả nhiều USD hơn. Khoản chênh lệch ngoại tệ có nguy cơ bị chiếm dụng ngoài sổ sách.
2. **Tác động của thời tiết đến sức mua (Weather Demand Correlation)**:
   - Thời tiết (Mưa bão, nắng nóng gay gắt, nhiệt độ cao) ảnh hưởng trực tiếp đến lưu lượng khách ghé siêu thị và hành vi tiêu dùng các nhóm hàng: Nước giải khát, kem tươi, rau củ quả, áo mưa, thực phẩm ăn liền.
   - Dữ liệu khí tượng là biến ngoại sinh (Exogenous Variable) quan trọng cho mô hình Machine Learning dự báo nhu cầu hàng hóa.

Do đó, **Data Lakehouse định kỳ kéo dữ liệu API tỷ giá và thời tiết chính thức** để làm "Thước đo chuẩn (Benchmark)", tự động kiểm toán mọi giao dịch thanh toán ngoại tệ tại quầy POS.

---

## 1.2. Đặc Tả Dữ Liệu Các Luồng REST API

### 1.2.1. Luồng 1: Tỷ Giá Hối Đoái (Exchange Rates API)
- **Tần suất thu thập**: Định kỳ 08:00 AM hàng ngày (sau khi Ngân hàng Nhà nước và các NHTM công bố tỷ giá đầu ngày).
- **Cấu trúc JSON (`market_rates_YYYYMMDD.json`)**:
```json
{
  "base_currency": "VND",
  "effective_date": "2026-10-18",
  "fetched_at": "2026-10-18T08:05:00Z",
  "provider": "State Bank of Vietnam / ExchangeRate-API",
  "rates": {
    "USD": 25450.00,
    "EUR": 27620.50,
    "CNY": 3580.20,
    "JPY": 168.45,
    "KRW": 18.75
  }
}
```

---

### 1.2.2. Luồng 2: Dữ Liệu Thời Tiết Siêu Thị (Weather API - Open-Meteo)
- **Tần suất thu thập**: 06:00 AM hàng ngày theo tọa độ GPS của từng siêu thị.
- **Cấu trúc JSON (`weather_stores_YYYYMMDD.json`)**:
```json
{
  "date": "2026-10-18",
  "stores": [
    {
      "store_id": 1,
      "store_name": "TC Mart Hoàn Kiếm",
      "city": "Hà Nội",
      "latitude": 21.0285,
      "longitude": 105.8542,
      "temperature_avg_c": 28.5,
      "temperature_max_c": 32.0,
      "precipitation_mm": 15.2,
      "weather_condition": "RAINY",
      "humidity_pct": 82
    },
    {
      "store_id": 3,
      "store_name": "TC Mart Quận 1",
      "city": "Hồ Chí Minh",
      "latitude": 10.7769,
      "longitude": 106.7009,
      "temperature_avg_c": 33.2,
      "temperature_max_c": 36.5,
      "precipitation_mm": 0.0,
      "weather_condition": "SUNNY",
      "humidity_pct": 65
    }
  ]
}
```

---

## 1.3. Thuật Toán Kiểm Toán Chênh Lệch Tỷ Giá (Anti-Fraud FX Variance Engine)

Tại tầng **Silver Zone**, PySpark đọc các giao dịch trong bảng `OrderPayment` có `currency_code != 'VND'` và đối chiếu với bảng tỷ giá chính thức ngày hôm đó:

### 1.3.1. Công Thức Tính Độ Lệch Tỷ Giá (FX Variance Formula)
$$\text{Variance}_{\text{FX}} = \left| \frac{\text{POS Exchange Rate} - \text{Official Benchmark Rate}}{\text{Official Benchmark Rate}} \right| \times 100\%$$

### 1.3.2. Tiêu Chuẩn Phân Loại Rủi Ro (Risk Thresholds)
| Biên Độ Lệch ($\text{Variance}_{\text{FX}}$) | Nhãn Nghiệp Vụ | Ý Nghĩa & Hành Động |
|:---:|---|---|
| $\le 1.5\%$ | **`CLEAN_FX`** | Tỷ giá hợp lệ, nằm trong biên độ mua/bán ngoại tệ cho phép của siêu thị. |
| $1.5\% < \text{Variance} \le 3.0\%$ | **`WARNING_FX`** | Cảnh báo: Tỷ giá có độ lệch cao hơn thông thường, đưa vào danh sách theo dõi của Kế toán. |
| $> 3.0\%$ | **`SUSPICIOUS_FX`** | **Nghi vấn gian lận nghiêm trọng**: Tỷ giá thu ngân gõ lệch quá 3% so với thị trường $\rightarrow$ Cách ly giao dịch vào **Quarantine** để gửi phòng Thanh tra nội bộ. |

---

## 1.4. Tích Hợp Tầng Lakehouse & Báo Cáo BI

1. **Bronze Zone**: `s3a://tcmart-bronze/market_rates/year=YYYY/month=MM/day=DD/*.json`
2. **Silver Zone**:
   - `silver.dim_exchange_rate`: Bảng lịch sử tỷ giá chính thức theo ngày.
   - `silver.weather_store_daily`: Bảng lịch sử thời tiết theo siêu thị và ngày.
   - `silver.audit_fx_transactions`: Kết quả kiểm toán tỷ giá của tất cả hóa đơn thanh toán ngoại tệ.
   - `quarantine_records`: Các hóa đơn có nhãn `SUSPICIOUS_FX`.
3. **Gold Zone (ClickHouse)**:
   - `gold.DIM_EXCHANGE_RATE`: Phục vụ quy đổi tiền tệ động trên BI Superset.
   - `gold.FACT_SALES`: Kết hợp với thời tiết phục vụ phân tích tương quan doanh số và Machine Learning Prophet.

Các bảng và mart nêu trong mục này là contract nghiệp vụ; chỉ các object có
DDL/job/test tương ứng trong baseline mới được xem là current runtime. Prophet
và các phân tích dự báo là `FUTURE`.
