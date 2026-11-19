# 1. Đặc Tả Nghiệp Vụ: Chuẩn Hóa Pipeline Bán Lẻ & Xử Lý Sự Cố Nhánh Retail Source

> **Mã tài liệu**: `BUS-RETAIL-002`  
> **Phân hệ**: `0.common` & `1.source_oltp`  
> **Mục tiêu**: Xác lập rõ quy tắc nghiệp vụ cho kiểm toán ca thu ngân, tính lũy đẳng trong nạp kho dữ liệu Gold, và cơ chế giám sát thực thi DAGs trước khi xử lý kỹ thuật.

---

## 1.1. Nghiệp Vụ Kiểm Toán Ca Thu Ngân & Độ Lệch Két (Cashier Shift Reconciliation)

### 1.1.1. Bài toán nghiệp vụ
- Tại siêu thị bán lẻ TC MART, mỗi ca làm việc của thu ngân (`CASHIER_SHIFT`) bắt đầu với một lượng tiền lẻ ban đầu (`opening_cash`) và kết thúc bằng việc kiểm đếm tiền mặt thực tế trong két (`closing_cash`).
- Trong ca, toàn bộ đơn hàng phát sinh bằng tiền mặt hoặc các phương thức khác được ghi nhận trong bảng `ORDERS` gắn với `shift_id`.

### 1.1.2. Quy tắc tính toán độ lệch két (Variance Calculation)
- **Doanh số thực ghi nhận trên hệ thống theo ca (`system_sales`)**:
  $$\text{system\_sales} = \sum_{\text{order} \in \text{shift}} \text{total\_amount}$$
- **Độ lệch két (`variance_amount`)**:
  $$\text{variance\_amount} = \text{closing\_cash} - (\text{opening\_cash} + \text{system\_sales})$$
- **Quy tắc phân loại trạng thái lệch két**:
  - `variance_amount == 0`: Khớp chuẩn 100% (Balanced).
  - `variance_amount > 0`: Thừa tiền mặt (Overage - có thể do thu ngân thối thiếu tiền cho khách).
  - `variance_amount < 0`: Thất thoát / Thiếu tiền mặt (Shortage - có thể do thối nhầm tiền hoặc gian lận).
  - Nếu `abs(variance_amount) > 50,000 VND`: Kích hoạt cờ cảnh báo kiểm toán thu ngân (`AUDIT_ALERT`).

---

## 1.2. Nghiệp Vụ Tính Lũy Đẳng (Idempotency) Trong Nạp Kho Dữ Liệu Gold (ClickHouse)

### 1.2.1. Luồng Khởi Tạo Toàn Bộ (Initial Historical Full Load)
- **Mục tiêu**: Chạy duy nhất một lần khi triển khai hoặc nạp lại toàn bộ kho dữ liệu từ đầu.
- **Quy tắc**:
  1. Trích xuất toàn bộ dữ liệu lịch sử từ SQL Server sang MinIO Bronze.
  2. Xóa sạch dữ liệu cũ trong các bảng Fact trên ClickHouse (`TRUNCATE TABLE gold.FACT_SALES`, `TRUNCATE TABLE gold.FACT_CASHIER_SHIFT`).
  3. Quét Data Quality và nạp vào Silver Zone (Iceberg).
  4. Nạp lại toàn bộ Dimensions (với Surrogate Key và SCD Type 2).
  5. Nạp lại toàn bộ Facts: Bắt buộc phải có cả `FACT_SALES` và `FACT_CASHIER_SHIFT`.

### 1.2.2. Luồng Tải Tăng Dần Hàng Ngày (Daily Incremental Load)
- **Mục tiêu**: Tự động chạy mỗi ngày lúc nửa đêm, nạp dữ liệu ngày hôm trước mà không gây trùng lặp.
- **Quy tắc xóa phân vùng (Partition Purge)**:
  - Trước khi nạp ngày `YYYY-MM-DD` (`date_key = YYYYMMDD`), bắt buộc phải xóa phân vùng của ngày đó trong ClickHouse:
    - `ALTER TABLE gold.FACT_SALES DELETE WHERE date_key = {date_key}`
    - `ALTER TABLE gold.FACT_CASHIER_SHIFT DELETE WHERE date_key = {date_key}`
  - Sau khi xóa sạch dữ liệu ngày chạy, tiến hành nạp bù lại bằng Append. Đảm bảo dù DAG có chạy lại 10 lần thì dữ liệu ngày đó vẫn giữ nguyên tính chính xác (Idempotent).

---

## 1.3. Nghiệp Vụ Giám Sát Thực Thi & Cảnh Báo Thất Bại (Execution Auditing)

- Khi bất kỳ task nào trong DAG bị `FAILED`:
  - Ghi nhật ký vào file kiểm toán chuyên dụng `tcmart_dag_audit.log` với cấu trúc JSON có cấu trúc (`timestamp`, `dag_id`, `task_id`, `status`, `message`).
  - Tự động gắn nhãn ghi chú (Task Note) trực tiếp trên giao diện Airflow Web UI với biểu tượng `❌ FAILED: {lỗi}` để kỹ sư trực vận hành nhận biết tức thì.
- Khi task hoàn thành `SUCCESS`:
  - Ghi nhận trạng thái hoàn thành và gắn nhãn `✅ Task ran successfully.` trên giao diện.

---

## 1.4. Quy Chuẩn Đặt Tên & Tương Thích Kiến Trúc Đa Nguồn

- Nhánh `retail-source` phải đồng bộ hoàn toàn với quy chuẩn tên file Python PascalCase (`BuildFactSales.py`, `BuildDimensions.py`, `BuildFactCashierShift.py`, `DagDailyIncremental.py`, `DagInitHistorical.py`).
- Đảm bảo tính tương thích ngược trong `src/shared/__init__.py` để các module cũ hoặc script phụ trợ import `utils_spark`, `utils_cleaning` không bị lỗi đứt gãy.

