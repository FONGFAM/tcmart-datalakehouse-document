may

# Kịch bản Demo & Bảo vệ Đồ án Tốt nghiệp — TC MART Data Lakehouse

Tài liệu hướng dẫn chi tiết từng thao tác, lời thoại, lệnh chạy và phương án xử lý câu hỏi phản biện khi đứng trước hội đồng bảo vệ trên máy **macOS 16 GB RAM**.

---

## 1. Chuẩn bị trước khi vào phòng bảo vệ (15–20 phút trước giờ G)

### 1.1. Tối ưu máy 16 GB RAM

- Đóng các ứng dụng không cần thiết (IDE thừa, Slack, Docker container khác, các tab trình duyệt không dùng).
- Mở sẵn **1 Terminal** tại thư mục mã nguồn `tcmart_datalakehouse` và **1 cửa sổ Chrome** với 5 tab bookmark sẵn:
  1. MinIO Console: `http://localhost:9001`
  2. Data Steward UI: `http://localhost:8000`
  3. Apache Airflow: `http://localhost:8080`
  4. ClickHouse Play: `http://localhost:8123/play`
  5. Apache Superset: `http://localhost:8088`
- Mở sẵn thư mục dự phòng chứa 15 ảnh bằng chứng thật:
  `document/Docs/6. Test/0.common/audit_20261209_images/`

### 1.2. Chiến lược bật sẵn dịch vụ (tiết kiệm thời gian trước hội đồng)

Mỗi hội đồng thường chỉ cho **10–15 phút** (gồm trình bày slide + demo). Không nên để hội đồng ngồi đợi `make up-lakehouse` hay `superset init` mất 3–6 phút.

- **Trước khi đến lượt mình ~10 phút**:
  1. Chạy Pha 1 & Pha 2 trước:
     ```bash
     make up-sources
     make up-lakehouse
     ```
  2. Vào thử `http://localhost:8000` một lần để Java Data Steward nạp sẵn cache 30s (phản hồi `< 0.5s`).
  3. Chạy `make ram-check` để chắc chắn RAM ổn định.

---

## 2. Kịch bản Demo Trực tiếp (Timeline 10–12 phút)

### Giai đoạn 1 (Phút 0–2): Giới thiệu bài toán & Tầng Nguồn / Bronze (Pha 1)

- **Thông điệp nói với hội đồng**:
  > *"Hệ thống TC MART Data Lakehouse giải quyết bài toán hợp nhất dữ liệu bán lẻ 10 cửa hàng theo kiến trúc Medallion (Bronze → Silver → Gold), tập trung vào 3 bài toán cốt lõi: (1) Doanh thu thực & phân bổ Voucher, (2) Kiểm toán chênh lệch két ca thu ngân, và (3) Đối soát chéo thanh toán Fintech – Tồn kho – Điểm Loyalty."*
  >
- **Thao tác trên màn hình**:
  1. Mở **MinIO Console (`http://localhost:9001`)**:
     - Cho xem bucket `tcmart-bronze`: đủ 16 thư mục chuẩn CamelCase của nguồn POS + thư mục `_commits` chứa dấu `_BATCH_COMMITTED` chống đọc lô dở dang.
     - Cho xem bucket `tcmart-quarantine`: các tệp `.jsonl` tách riêng bản ghi lỗi để Data Steward xử lý.

### Giai đoạn 2 (Phút 2–5): Điều phối Airflow & Duyệt dữ liệu lỗi Data Steward (Pha 2)

- **Thao tác 1 — Apache Airflow (`http://localhost:8080`)**:
  - Mở giao diện chính cho thấy 2 DAG chính: `tcmart_init_historical` (Full Load) và `tcmart_daily_incremental` (Incremental hằng ngày gồm 4 task tuần tự).
  - Mở Grid View của `tcmart_daily_incremental`: chỉ ra các lượt chạy `manual_inc_runA_20261206` và `manual_inc_runB_v2_20261206` đều **4/4 task `success`** liên tiếp — minh chứng cho cơ chế khóa `RunLock` và tính lũy đẳng.
- **Thao tác 2 — Java Data Steward UI (`http://localhost:8000`)**:
  - Mở thẳng URL `http://localhost:8000` (trình bày: hệ thống vào thẳng giao diện nghiệp vụ phục vụ demo nhanh, không qua màn hình đăng nhập).
  - Chỉ vào **4 thẻ KPI tổng hợp ở server-side** (tổng bản ghi cách ly, lỗi đối soát, chờ kiểm tra lại, số bảng ảnh hưởng) và **phân trang 20 dòng/trang** (tải `< 0.5s`, dung lượng ~`106 KB` thay vì render 50k+ dòng làm treo trình duyệt).
  - Thử lọc theo 1 bảng (ví dụ `ORDERS` hoặc `CUSTOMERS`), bấm mở modal **Phê duyệt ngoại lệ** hoặc **Sửa** để hội đồng thấy:
    - Hệ thống **bắt buộc nhập lý do (`reason`)** và ghi nhận người xử lý.
    - Mọi quyết định được lưu **append-only** thành file JSON dưới `steward_decisions/` trên MinIO kèm `decided_by` và `decided_at`.
    - **Nhấn mạnh nguyên tắc an toàn**: Khi sửa xong, bản ghi chuyển sang trạng thái chờ kiểm tra lại (`EDITED_PENDING_RECHECK`), bắt buộc phải qua lại vòng kiểm tra chất lượng của pipeline mới được vào Silver; thao tác `Phê duyệt ngoại lệ` không cho phép dữ liệu bẩn vượt rào vào Gold.

### Giai đoạn 3 (Phút 5–7): Kiểm chứng Tầng Gold trên ClickHouse (`http://localhost:8123/play`)

- **Thao tác trên màn hình**: Mở ClickHouse Play và chạy lần lượt 3 câu truy vấn ngắn đã chuẩn bị sẵn:
  1. **Kiểm tra đủ 12 bảng Gold (7 DIM + 5 FACT)**:
     ```sql
     SELECT table, total_rows
     FROM system.tables
     WHERE database = 'gold'
     ORDER BY table;
     ```

     *(Kết quả: `FACT_SALES = 123,319`, `FACT_PAYMENT = 43,069` (gồm `873` đơn Split-Tender), `FACT_LOYALTY = 45,000`, `FACT_CASHIER_SHIFT = 5,000`, `FACT_INVENTORY = 19,600` (2 ngày snapshot), cùng 7 bảng DIM).*
  2. **Kiểm tra làm sạch bảo toàn tên cửa hàng (`DIM_STORE`)**:
     ```sql
     SELECT store_id, store_name FROM gold.DIM_STORE ORDER BY store_id;
     ```

     *(Chứng minh quy tắc chuẩn hóa giữ nguyên số quận: `TC Mart Quận 1`... không bị cắt mất số).*
  3. **Kiểm tra đối soát `FACT_SALES` và `FACT_PAYMENT`**:
     ```sql
     SELECT
       (SELECT sum(net_amount) FROM gold.FACT_SALES) AS fact_sales_net,
       (SELECT sum(payment_amount) FROM gold.FACT_PAYMENT) AS fact_payment_total;
     ```

     *(Giải thích sẵn nếu thầy hỏi phần chênh `637.87 triệu` — xem Câu 5 ở Mục 4).*

### Giai đoạn 4 (Phút 7–11): Chuyển Pha 3 (Giải phóng RAM) & Trình diễn BI Superset (`http://localhost:8088`)

- **Thao tác chuyển pha ngay trước hội đồng** *(thể hiện tư duy kỹ sư tối ưu tài nguyên 16 GB RAM)*:
  ```bash
  docker stop tcmart-airflow tcmart-airflow-db tcmart-mssql
  make up-bi
  ```

  > *"Do máy cấu hình giới hạn 16 GB RAM, em áp dụng chiến lược tắt các service xử lý batch (Airflow, SQL Server, Steward) trước khi bật lớp BI để tổng RAM toàn cụm chỉ quanh mức ~1.1 GB, tránh OOM."*
  >
- **Mở Apache Superset (`http://localhost:8088`)** và trình diễn **4 Dashboard (`published`, 21 Charts)**:
  1. **TC-MART-DASHBOARD**: Tổng quan doanh thu thuần (`31.79 tỷ`), tiền bán gốc (`31.87 tỷ`), giảm giá (`74.04 triệu`), số hóa đơn (`41,375`), số lượng bán (`678,509`).
  2. **Báo cáo doanh thu**: Xu hướng doanh thu theo thời gian và cơ cấu theo cửa hàng/kênh.
  3. **Phân Tích Sản Phẩm**: Top sản phẩm, nhóm hàng đóng góp doanh thu & số lượng.
  4. **Đối Soát & Kiểm Toán Nghiệp Vụ**: Tổng chênh lệch két ca thu ngân (`-66.16 triệu`, phân bố chuẩn `4,444 BALANCED (88.9%) / 398 SHORTAGE / 106 SURPLUS / 52 RISK_HIGH_SHORTAGE`), biến động điểm Loyalty (`34.07 triệu` điểm trên đủ 4 hạng `MEMBER/SILVER/GOLD/PLATINUM`) và tồn kho bán cộng ngày mới nhất (`202.40 triệu` đơn vị).

---

## 3. Phương án dự phòng (Plan B) khi có sự cố kỹ thuật

Nếu phòng bảo vệ mất mạng, Docker khởi động chậm hoặc trình duyệt lag:

1. Mở ngay file [audit_kiem_tra_cheo_20261209_sau_khac_phuc.md](<file:///Users/macos/Document/Đồ%20án/document/Docs/6.%20Test/0.common/audit_kiem_tra_cheo_20261209_sau_khac_phuc.md>) để trình chiếu bảng đối chiếu 12 bảng Gold (`Run A == Run B v2`) và bảng đối chiếu 10/10 KPI Superset vs ClickHouse (sai lệch `0`).
2. Mở bộ **15 ảnh chụp thật** trong [audit_20261209_images](<file:///Users/macos/Document/Đồ%20án/document/Docs/6.%20Test/0.common/audit_20261209_images>) (phủ đủ 4 dashboard Superset, ClickHouse, Airflow, MinIO, Data Steward).
3. Chạy nhanh `make test` hoặc `mvn verify` trên terminal để chứng minh **185/185 test cases tự động (154 Python + 8 Live Integration + 23 Java) đang PASS 100%** không phụ thuộc mạng.

---

## 4. Bộ Câu hỏi Phản biện Trọng tâm & Cách Trả lời

### Câu 1: Tại sao lại dùng kiến trúc Medallion (MinIO → Iceberg → ClickHouse) mà không query thẳng từ SQL Server?

- **Trả lời**: SQL Server là hệ OLTP tối ưu cho ghi giao dịch nhỏ, nếu chạy truy vấn phân tích tổng hợp lớn (OLAP) trực tiếp sẽ gây lock bảng và chậm máy thu ngân. Kiến trúc Medallion tách biệt hoàn toàn: **Bronze (MinIO)** lưu nguyên trạng bất biến để có thể replay khi sai logic; **Silver (Apache Iceberg)** lưu Parquet có ACID/time-travel và làm sạch + lọc lỗi DQ; **Gold (ClickHouse MergeTree)** tối ưu lưu trữ dạng cột để Superset truy vấn hàng trăm nghìn dòng dưới 1 giây.

### Câu 2: Làm sao đảm bảo chạy lại pipeline nhiều lần không bị nhân đôi dữ liệu (Idempotency)?

- **Trả lời**: Hệ thống kiểm soát ở 3 lớp:
  1. **Airflow**: Dùng khóa `RunLock` chặn 2 DAG chạy đè lên nhau và dùng dấu `_BATCH_COMMITTED` ở Bronze.
  2. **Silver**: Iceberg merge/overwrite theo partition nghiệp vụ.
  3. **Gold (ClickHouse)**: Áp dụng **Atomic Staging Swap** — ghi toàn bộ kết quả vào bảng tạm `gold.<bảng>__stage_<uuid>`, kiểm tra hợp lệ xong mới hoán đổi sang bảng chính, nên nếu lỗi giữa chừng bảng chính vẫn an toàn. Em đã kiểm chứng bằng 2 lần chạy liên tiếp `Run A` và `Run B v2`, tổng số dòng và tổng tiền của cả 12/12 bảng Gold lệch `0`.

### Câu 3: Khi người dùng bấm "Phê duyệt ngoại lệ" hoặc "Sửa" trên Data Steward UI, dữ liệu có nhảy thẳng vào Gold không?

- **Trả lời**: **Không.** Để đảm bảo tính toàn vẹn, mọi thao tác trên Data Steward UI chỉ ghi nhận quyết định kiểm toán bất biến (`append-only`) vào `steward_decisions/` trên MinIO. Dữ liệu đã sửa được chuyển sang trạng thái chờ kiểm tra lại (`EDITED_PENDING_RECHECK`) và phải đi qua lại bước kiểm tra chất lượng (DQ Gate) của pipeline ở lần chạy kế tiếp mới được nạp vào Silver và Gold.

### Câu 4: Tại sao `SUM(FACT_PAYMENT)` (`32.43 tỷ`) lại lớn hơn `SUM(FACT_SALES)` (`31.79 tỷ`) khoảng `637.87 triệu`? Có phải pipeline bị sai không?

- **Trả lời**: **Không sai**, đây là đặc trưng đúng của Galaxy Schema ở 2 grain khác nhau:
  - `FACT_SALES` chỉ ghi nhận các đơn hàng hoàn tất (`COMPLETED` + `SUCCESS`), tổng `41,375` đơn = `31,792,812,611.20 ₫`.
  - `FACT_PAYMENT` ghi nhận toàn bộ lịch sử giao dịch thanh toán (`42,290` dòng), bao gồm thêm `915` giao dịch hợp lệ về mặt dòng tiền nhưng không nằm trong doanh thu bán hàng (`500` giao dịch `SUCCESS` của đơn `PENDING` = `414.91 triệu` và `415` giao dịch `FAILED` của đơn `CANCELLED`/`COMPLETED` = `222.96 triệu`). Khi lọc đúng `41,375` đơn hoàn tất thì hai bảng khớp nhau **sai lệch `0,00 ₫`**.

### Câu 5: Trong đồ án này, những phần nào đã chạy hoàn chỉnh E2E, những phần nào mới dừng ở thiết kế / đề xuất?

- **Trả lời trung thực** *(bám sát Bảng 2.14 Chương 2)*:
  - **Đã triển khai & kiểm chứng E2E**: Toàn bộ luồng POS 16 bảng nguồn → Bronze → Silver Iceberg → Gold 12 bảng ClickHouse (7 DIM SCD2 + 5 FACT) → Airflow 2 DAG → Java Data Steward UI → 4 Dashboard Superset (21 charts), cùng các bộ unit/integration test tự động.
  - **Mức thiết kế / đề xuất hướng mở rộng**: Đã có sẵn `873` đơn Split-Tender (40% Tiền mặt + 60% Ví/QR) chạy E2E trên POS → Silver → Gold; hướng mở rộng tiếp theo là lấy tỷ giá FX (USD/EUR) qua API thời gian thực, tự động hóa luồng E-commerce Customer 360 lên Airflow DAG, và mở rộng thêm bảng `FACT_GOODS_RECEIPT` ở tầng Gold.

---

## 5. Kịch bản Demo Live: Thêm Dữ liệu Mới & Chạy Từng Bước Pipeline (Bronze → Silver → Gold)

Dùng phần này khi thầy phản biện yêu cầu: *"Thử thêm dữ liệu mới vào nguồn rồi chạy từng bước cho tôi xem dữ liệu sạch đi vào Lakehouse và dữ liệu lỗi bị chặn lại như thế nào?"*

### Bước 0: Ghi nhận mốc trước khi chạy

Mở ClickHouse Play (`http://localhost:8123/play`) chạy:

```sql
SELECT count() AS fact_sales_before FROM gold.FACT_SALES;
SELECT count() AS dim_customer_before FROM gold.DIM_CUSTOMER;
```

### Bước 1: Thêm dữ liệu mới vào nguồn SQL Server (`retail_pos_db`)

Chèn **1 bản ghi sạch** (đơn hàng hợp lệ) và **1 bản ghi lỗi** (khách hàng có `loyalty_points = 999999` vi phạm `DQ_CUST_02` hoặc dòng hàng `quantity = -1` vi phạm `DQ_ORD_01`) vào `tcmart-mssql` với ngày mới (ví dụ `2026-12-14`):

```bash
docker exec -i tcmart-mssql /opt/mssql-tools18/bin/sqlcmd \
  -S localhost -U sa -P "$SA_PASSWORD" -C -d retail_pos_db -Q "
-- 1. Thêm 1 khách hàng lỗi (điểm tích lũy vượt ngưỡng DQ_CUST_02)
INSERT INTO dbo.Customers (customer_code, full_name, phone, loyalty_point_balance, status, created_at, updated_at)
VALUES ('CUST_DEMO_ERR', N'Khách Demo Lỗi', '0909123456', 999999, 'ACTIVE', '2026-12-14 09:00:00', '2026-12-14 09:00:00');

-- 2. Thêm 1 đơn hàng sạch hoàn tất
DECLARE @sid BIGINT = (SELECT TOP 1 shift_id FROM dbo.CashierShift ORDER BY shift_id);
INSERT INTO dbo.Orders (order_code, customer_id, employee_id, store_id, shift_id, order_date, subtotal, discount_amount, total_amount, status, created_at, updated_at)
VALUES ('ORD_DEMO_20261214', 1, 1, 1, @sid, '2026-12-14 09:05:00', 500000, 0, 500000, 'COMPLETED', '2026-12-14 09:05:00', '2026-12-14 09:05:00');

DECLARE @oid BIGINT = SCOPE_IDENTITY();
INSERT INTO dbo.OrderDetail (order_id, product_id, quantity, unit_price, discount_amount, line_total)
VALUES (@oid, 1, 2, 250000, 0, 500000);

INSERT INTO dbo.OrderPayment (order_id, payment_method_id, transaction_code, payment_time, status, created_at, currency_code, exchange_rate, tender_amount_original, tender_amount_vnd)
VALUES (@oid, 1, 'TXN_DEMO_20261214', '2026-12-14 09:05:30', 'SUCCESS', '2026-12-14 09:05:30', 'VND', 1.0000, 500000, 500000);
"
```

*(Ghi chú: kiểm tra lại biến `$SA_PASSWORD` trong `infra/.env` nếu chạy trực tiếp trên shell).*

### Bước 2: Chạy từng bước Pipeline để hội đồng quan sát

> Có 2 cách: (A) Trigger DAG `tcmart_daily_incremental` trên Airflow UI (`:8080`), hoặc (B) Chạy từng lệnh trong container `tcmart-airflow` để chỉ rõ từng tầng Bronze → Silver → Quarantine → Gold:

1. **Tầng 1 — Extract Incremental lên Bronze (MinIO)**:

   ```bash
   docker exec tcmart-airflow python /opt/airflow/src/jobs/extract/ExtractPosIncremental.py --run_date 2026-12-14
   ```

   - *Cho hội đồng xem*: Mở MinIO (`:9001`) → `tcmart-bronze` có batch mới ngày `2026-12-14` kèm dấu `_BATCH_COMMITTED`.
2. **Tầng 2 — Làm sạch & Kiểm tra chất lượng (Silver Iceberg + Quarantine)**:

   ```bash
   docker exec tcmart-airflow python /opt/airflow/src/jobs/transform/CleanseAndValidateData.py
   docker exec tcmart-airflow python /opt/airflow/src/jobs/audit/MaintainQuarantineLifecycle.py --max-expiry-days 30
   ```

   - *Giải thích*: Đơn hàng `ORD_DEMO_20261214` hợp lệ đi vào **Silver (Apache Iceberg)**; khách hàng lỗi `CUST_DEMO_ERR` bị **DQ Gate chặn lại** và đẩy sang **Quarantine**.
   - *Cho hội đồng xem*: Mở **Data Steward UI (`http://localhost:8000`)**, tìm `CUST_DEMO_ERR` — bản ghi lỗi đã hiện ngay trên giao diện duyệt lỗi!
3. **Tầng 3 — Nạp vào Gold (ClickHouse Atomic Staging Swap)**:

   ```bash
   docker exec tcmart-airflow python /opt/airflow/src/jobs/load_gold/BuildDimensions.py
   docker exec tcmart-airflow python /opt/airflow/src/jobs/load_gold/BuildDimDate.py
   docker exec tcmart-airflow python /opt/airflow/src/jobs/load_gold/BuildFactSales.py
   docker exec tcmart-airflow python /opt/airflow/src/jobs/load_gold/BuildFactPayment.py
   ```

   *(Hoặc chạy 1 lệnh tổng hợp `RunPosPipeline.py --mode incremental --run-date 2026-12-14` để chạy đủ toàn bộ DIM + 5 FACT).*

### Bước 3: Kiểm chứng kết quả dữ liệu sạch trên Lakehouse

Mở **ClickHouse Play (`http://localhost:8123/play`)** chạy lại:

```sql
-- 1. Số dòng FACT_SALES tăng đúng +1 dòng sạch từ đơn ORD_DEMO_20261214
SELECT count() AS fact_sales_after FROM gold.FACT_SALES;

-- 2. Khách hàng lỗi CUST_DEMO_ERR KHÔNG được nạp vào DIM_CUSTOMER
SELECT * FROM gold.DIM_CUSTOMER WHERE customer_code = 'CUST_DEMO_ERR';
```

- **Kết quả mong đợi**:
  - `FACT_SALES` tăng thêm đúng `+1` dòng sạch (`500,000 ₫`), cập nhật ngay lên Superset khi chuyển sang Pha 3 và nhấn Refresh.
  - `DIM_CUSTOMER` trả về `0` dòng cho `CUST_DEMO_ERR` — chứng minh dữ liệu bẩn bị chặn hoàn toàn trước khi vào Gold.


---

## 6. Demo Khép Kín Nhanh Trên Data Steward UI (`make steward-revalidate`)

1. Mở `http://192.168.0.105:8000`, chọn bộ lọc bảng `CUSTOMERS`, bấm **Sửa** trên 1 khách hàng vi phạm `DQ_CUST_02` (ví dụ hạ `loyalty_point_balance` về `1500`), nhập lý do bắt buộc và bấm **Lưu**.
2. Chạy lệnh tái kiểm định nhanh trong 1 phiên Spark duy nhất (hoặc bấm Trigger DAG `tcmart_steward_fast_revalidate` trên Airflow):
   ```bash
   make steward-revalidate TABLES=CUSTOMERS
   ```
3. Tải lại Data Steward UI (số bản ghi `OPEN` của `CUSTOMERS` giảm đi 1) và truy vấn ClickHouse `gold.DIM_CUSTOMER` để xác nhận khách hàng vừa sửa đã xuất hiện với `is_current = 1` và `loyalty_tier = 'GOLD'`.
