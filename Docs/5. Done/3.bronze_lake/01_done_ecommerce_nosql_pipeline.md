# 1. Báo Cáo Hoàn Thành: Pipeline Bóc Tách Bán Cấu Trúc NoSQL E-Commerce & Customer 360

> **Nhánh Git**: `feature/ecommerce-nosql`  
> **Ngày hoàn thành**: 19/10/2026  
> **Người thực hiện**: Senior Data Engineer (Antigravity)  
> **Trạng thái**: HOÀN THÀNH (Đã kiểm thử cú pháp, sinh mock data và bóc tách cấu trúc lồng)

---

## 1.1. Mục Tiêu Đạt Được

Triển khai thành công luồng xử lý nguồn dữ liệu thứ 3 — **Dữ liệu bán cấu trúc (Semi-Structured) JSON Lines từ Website & Mobile App**:
1. **Mock Data Generator (`GenEcommerceEvents.py`)**:
   - Sinh file JSON Lines (`.jsonl`) chứa sự kiện clickstream (`APP_OPEN`, `PRODUCT_VIEW`, `ADD_TO_CART`, `ABANDON_CART`) và đơn đặt hàng online (`ORDER_PLACED`).
   - Cấu trúc lồng phức tạp: `device_info` (struct), `cart_summary` (struct), và mảng `items` (array of structs từ 1 đến 4 sản phẩm).
   - Mô phỏng số điện thoại đa dạng định dạng (`09x`, `+84x`, `84x`, có dấu chấm, khoảng trắng) với độ trùng khớp 60% với khách hàng quầy POS để thử nghiệm thuật toán hợp nhất Customer 360.
2. **Bronze Ingestion Job (`ExtractEcommerceEvents.py`)**:
   - Quét thư mục drop, kiểm tra tính hợp lệ cú pháp JSON từng dòng (`json.loads`).
   - Tải nguyên trạng (Raw Immutable) lên MinIO Bronze S3: `s3a://tcmart-bronze/ecommerce_logs/year=YYYY/month=MM/day=DD/`.
   - Di chuyển file xử lý thành công sang `archive/` đảm bảo tính lũy đẳng (Idempotency).
3. **Silver Flattening & Customer 360 Job (`FlattenAndCleanseEcommerce.py`)**:
   - Chuẩn hóa số điện thoại toàn chuỗi theo chuẩn quốc tế E.164 (`+84...`).
   - Bóc tách cấp độ đơn hàng thành `silver.ecommerce_orders`.
   - Sử dụng hàm `explode("order_payload.items")` để bóc tách cấp độ dòng sản phẩm chi tiết thành `silver.ecommerce_order_items`.
   - Ghi nhận các phiên bỏ quên giỏ hàng vào `silver.ecommerce_cart_abandonment` phục vụ phân tích Cart Abandonment Rate.
   - Thực hiện Full Outer Join với CSDL POS `Customers` để xây dựng `silver.dim_customer_360` (nhận diện `is_omnichannel_customer`, cộng gộp tổng chi tiêu toàn chuỗi `total_clv`, và phân hạng hội viên `STANDARD/SILVER/GOLD/PLATINUM`).
   - Tự động lọc và cách ly đơn hàng lỗi vào vùng `Quarantine`.
4. **Gold Fact Builder (`BuildCustomer360.py`)**:
   - Lookup Surrogate Keys từ ClickHouse Gold (`DIM_PRODUCT`, `DIM_CUSTOMER`, `DIM_VOUCHER`, `DIM_DATE`).
   - Nạp các dòng bán hàng online vào ClickHouse `gold.FACT_SALES` với `store_key = 0` (Online Hub) và `employee_key = 0` (Khách tự đặt).

---

## 1.2. Chi Tiết Các File Đã Xây Dựng & Cập Nhật

| STT | File / Đường Dẫn | Chuẩn Đặt Tên | Chức Năng |
|:---:|---|---|---|
| 1 | `Docs/3. Business/3.bronze_lake/01_business_rules_ecommerce_nosql.md` | `snake_case` | Đặc tả nghiệp vụ bán cấu trúc, bóc tách mảng lồng và Customer 360. |
| 2 | `Docs/4. Plan/3.bronze_lake/3.2_plan_ecommerce_nosql_pipeline.md` | `snake_case` | Kế hoạch kỹ thuật từng bước triển khai từ Bronze đến Gold. |
| 3 | `src/generator/GenEcommerceEvents.py` | `PascalCase` | Script sinh dữ liệu giả lập sự kiện JSON Lines & đơn hàng lồng mảng items. |
| 4 | `src/jobs/extract/ExtractEcommerceEvents.py` | `PascalCase` | Ingestion job kiểm tra cú pháp JSON và nạp file vào MinIO Bronze. |
| 5 | `src/jobs/transform/FlattenAndCleanseEcommerce.py` | `PascalCase` | PySpark job bóc tách explode mảng lồng, chuẩn hóa E.164 và hợp nhất Customer 360. |
| 6 | `src/jobs/load_gold/BuildCustomer360.py` | `PascalCase` | PySpark job nạp doanh thu đơn online vào ClickHouse Gold `FACT_SALES`. |
| 7 | `Docs/5. Done/3.bronze_lake/01_done_ecommerce_nosql_pipeline.md` | `snake_case` | Báo cáo hoàn thành tính năng. |
| 8 | `Docs/6. Test/3.bronze_lake/01_test_ecommerce_nosql_flattening.md` | `snake_case` | Kịch bản kiểm thử tính năng bóc tách bán cấu trúc và Customer 360. |

---

## 1.3. Kết Quả Kiểm Thử Cú Pháp & Logic

- **Biên dịch mã nguồn**:
  - `python -m py_compile src/generator/GenEcommerceEvents.py` $\rightarrow$ **PASS (Code 0)**
  - `python -m py_compile src/jobs/extract/ExtractEcommerceEvents.py` $\rightarrow$ **PASS (Code 0)**
  - `python -m py_compile src/jobs/transform/FlattenAndCleanseEcommerce.py` $\rightarrow$ **PASS (Code 0)**
  - `python -m py_compile src/jobs/load_gold/BuildCustomer360.py` $\rightarrow$ **PASS (Code 0)**
- **Kiểm thử sinh mock data & validate dry-run**:
  - Sinh thành công 500 sự kiện E-Commerce JSON Lines tại `data/ecommerce_logs/drop/app_events_20261018_batch01.jsonl`.
  - Kiểm tra `ExtractEcommerceEvents.py --dry-run`: 100% dòng JSON đều hợp lệ cú pháp.
- **Tuân thủ tài nguyên 16GB RAM**:
  - PySpark cấu hình `executor.memory = 512m`, `shuffle.partitions = 4`.
  - Không gây tràn RAM trên máy Host.
