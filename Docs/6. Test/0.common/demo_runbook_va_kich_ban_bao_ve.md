# Kịch Bản Trình Diễn Thực Chiến & Cẩm Nang Bảo Vệ Đồ Án Tốt Nghiệp (Demo Runbook)

> **Dự án**: TC MART Data Lakehouse  
> **Cơ sở xây dựng**: Kế hoạch [`7.1_plan_bi_dashboard_and_defense_evidence.md`](file:///f:/Docs/study/DATN/tcmart_datalakehouse/docs/4.%20Plan/7.bi_dashboard/7.1_plan_bi_dashboard_and_defense_evidence.md), [`0.4_plan_follow_up_after_supervisor_review.md`](file:///f:/Docs/study/DATN/tcmart_datalakehouse/docs/4.%20Plan/0.common/0.4_plan_follow_up_after_supervisor_review.md) và biên bản góp ý [`review-3.11.md`](file:///f:/Docs/study/DATN/tcmart_datalakehouse/review-3.11.md).  
> **Bộ dữ liệu demo**: Sinh tự động từ [`GenerateDemo7Days.py`](file:///f:/Docs/study/DATN/tcmart_datalakehouse/src/generator/GenerateDemo7Days.py) với manifest tại `data/demo_manifest_7days.json`.

---

## I. TỔNG QUAN KỊCH BẢN DEMO 7 NGÀY LIÊN TỤC

Hệ thống được chuẩn bị sẵn một chuỗi dữ liệu lịch sử **7 ngày liên tiếp (2026-10-15 đến 2026-10-21)** bao phủ toàn bộ 5 nguồn dữ liệu, tích hợp sẵn các tình huống thực tế để chứng minh năng lực kỹ thuật:

| Ngày | Kịch Bản & Điểm Nhấn Nghiệp Vụ | Dữ Liệu Phát Sinh | Dị Biệt Được Cấy & Kiểm Chứng |
|---|---|---|---|
| **15/10/2026** | **Golden Baseline Clean** | 7 files (POS, Fintech, Ecom, Kho, Tỷ giá) | Dữ liệu sạch 100%, tất cả đơn hàng khớp hoàn hảo. |
| **16/10/2026** | **Tăng trưởng bán lẻ cuối tuần** | 7 files (Lưu lượng giao dịch tăng 25%) | Kiểm tra khả năng chịu tải và tính lũy đẳng (Idempotency). |
| **17/10/2026** | **Lệch đối soát Fintech** | 2 file CSV sao kê VNPay/MoMo | Bắt lỗi `AMOUNT_MISMATCH` khi đơn POS và cổng thanh toán lệch tiền. |
| **18/10/2026** | **Mất cân bằng kho vận** | File Excel GRN 2-sheet + CSV kiểm kê | Bắt lỗi toán học `delivered != accepted + rejected` và cảnh báo hàng tươi dập nát. |
| **19/10/2026** | **Chuẩn hóa SĐT E.164 & MDM** | File JSON Lines App clickstream | Chuyển đổi đầu số 11 số cũ (0168 $\rightarrow$ 038), lọc blacklist và hợp nhất Customer 360. |
| **20/10/2026** | **Kiểm toán gian lận tỷ giá POS** | File JSON SBV Rates + Weather | Phát hiện thu ngân nhập tỷ giá USD lệch > 3.5% so với tỷ giá chính thức (`POS_FX_FRAUD_ALERT`). |
| **21/10/2026** | **Vòng đời Quarantine Live** | 1 bản ghi lỗi sửa trên UI + 1 bản ghi Outdated | Trình diễn Data Steward UI: Duyệt ngoại lệ (`APPROVED_WITH_EXCEPTION`) và ghi đè (`OUTDATED`). |

---

## II. CHIẾN LƯỢC VẬN HÀNH DOCKER TRÊN MÁY GIỚI HẠN TÀI NGUYÊN (16GB RAM)

> [!CAUTION]
> Tuyệt đối **KHÔNG** chạy lệnh `docker compose up -d` bật toàn bộ các service cùng một lúc vì sẽ gây tràn RAM (OOM) và treo máy. Hãy khởi động theo phân đoạn (Profiles) như sau:

```bash
# BƯỚC 1: Khởi động CSDL nguồn SQL Server (khi sinh và seed dữ liệu)
docker compose --profile sources up -d

# BƯỚC 2: Khởi động tầng Lakehouse (MinIO, Spark Master, Spark Worker, ClickHouse)
docker compose --profile lakehouse up -d

# BƯỚC 3: Khởi động ứng dụng quản trị Data Steward Console
docker compose --profile steward up -d

# BƯỚC 4: Khởi động Apache Superset (CHỈ BẬT khi bắt đầu trình chiếu BI Dashboard)
# Trước khi bật Superset, hãy tắt bớt Spark Worker nếu RAM khả dụng < 3GB:
# docker compose stop spark-worker
docker compose --profile bi up -d
```

---

## III. KỊCH BẢN THAO TÁC TỪNG BƯỚC TRƯỚC HỘI ĐỒNG (STEP-BY-STEP RUNBOOK)

### Pha 1: Trình bày Dữ liệu Lịch sử & Dải xanh Airflow (Historical Traceability)
1. Mở giao diện **Apache Airflow** tại `http://localhost:8080/`.
2. Trình chiếu DAG [`DagDailyIncremental`](file:///f:/Docs/study/DATN/tcmart_datalakehouse/src/orchestration/dags/DagDailyIncremental.py) với 7 runs liên tiếp màu xanh lá cây (`Success`), thể hiện:
   - Tính ổn định theo thời gian.
   - Cơ chế nạp gia tăng (Incremental Batch) không bị nhân bản dữ liệu khi chạy lại.
3. Mở MinIO Console `http://localhost:9001/` cho Hội đồng thấy dữ liệu được phân vùng chuẩn Medallion:
   - `s3a://tcmart-bronze/fintech_settlement/year=2026/month=10/day=15/`
   - `s3a://tcmart-bronze/ecommerce_logs/`
   - `s3a://tcmart-bronze/procurement/`

### Pha 2: Trình diễn Bắt Lỗi Tự Động & Cách Ly Dữ Liệu Bẩn (Data Quality & Quarantine)
1. Chạy generator sinh dữ liệu ngày mới có cấy lỗi cố ý:
   ```bash
   python src/generator/GenEcommerceEvents.py --date 2026-10-22 --records 100
   ```
2. Kích hoạt Airflow chạy job kiểm tra chất lượng dữ liệu:
   - PySpark áp dụng bộ luật từ [`config_data_quality.yml`](file:///f:/Docs/study/DATN/tcmart_datalakehouse/src/shared/config_data_quality.yml).
   - Bản ghi lỗi lập tức bị tách khỏi luồng chính và đẩy vào Iceberg ledger `quarantine_records`.
3. Mở **Data Steward Console (Spring Boot)** tại `http://localhost:8085/`:
   - Chỉ cho Hội đồng thấy số lượng bản ghi lỗi mới xuất hiện ở trạng thái `OPEN`.
   - Xem chi tiết bản ghi: Bảng nguồn, Mã lỗi DQ, Thời điểm phát hiện, và Giá trị thô JSON.

### Pha 3: Trình diễn Xử Lý Lỗi (Human-in-the-Loop) Chuẩn Nghiệp Vụ
1. **Tình huống 1 — Sửa lỗi dữ liệu (`/api/edit`)**:
   - Nhân viên bấm nút "Sửa" trên UI, điều chỉnh số tiền hoặc SĐT thành giá trị đúng.
   - Nhấn "Lưu & Gửi Re-check": Trạng thái chuyển thành `EDITED_PENDING_RECHECK`.
   - **Nhấn mạnh với Thầy**: Bản ghi **không được ghi đè trực tiếp sang Gold**, mà được đưa vào hàng đợi chờ Spark kiểm tra lại ở chu kỳ tiếp theo để tránh lọt lỗi thứ hai.
2. **Tình huống 2 — Duyệt cho qua có điều kiện (`/api/approve`)**:
   - Đối với đơn hàng có 2 SĐT nhận hàng (con đặt hộ mẹ), bấm "Duyệt cho qua".
   - Trạng thái chuyển thành `APPROVED_WITH_EXCEPTION`. Bản ghi được gắn cờ bỏ qua rule đó và lưu audit trail đầy đủ.
3. **Tình huống 3 — Bản ghi lỗi thời (`OUTDATED`)**:
   - Chứng minh: Khi ngày hôm sau CSDL nguồn cập nhật bản ghi mới, bản ghi cũ trong Quarantine tự động chuyển sang trạng thái `OUTDATED` và huỷ bỏ.

### Pha 4: Trình diễn Xuất Bản An Toàn Sang ClickHouse Gold Zone (Atomic Exchange)
1. Cho Hội đồng xem mã nguồn [`GoldPublish.py`](file:///f:/Docs/study/DATN/tcmart_datalakehouse/src/shared/GoldPublish.py):
   - Kỹ thuật **Atomic Table Exchange**: Dữ liệu sạch được nạp vào bảng tạm `staging`, kiểm tra count và null-key.
   - Thực thi lệnh `EXCHANGE TABLES live AND stage` trong tích tắc (Zero Downtime).
   - Nếu validation thất bại $\rightarrow$ Hủy bảng staging, bảng Gold đang phục vụ báo cáo **hoàn toàn không bị ảnh hưởng hay mất dữ liệu**.

### Pha 5: Trực Quan Hóa Trên ClickHouse & Apache Superset
1. Mở terminal ClickHouse client và thực thi các câu truy vấn KPI mẫu (Xem Phần IV).
2. Mở giao diện **Apache Superset** tại `http://localhost:8088/` trình diễn 4 màn hình Dashboard:
   - **Doanh thu đa kênh (Omni-channel Sales)**: Phân tách doanh số siêu thị POS vs Mobile App online.
   - **Kiểm toán Tiền mặt ca thu ngân (Cash Discrepancy)**: Lọc các ca thu ngân có chênh lệch két `> 50,000 VND`.
   - **Hiệu suất Giao hàng Chuỗi Cung ứng**: Tỷ lệ Fill Rate % và Damage Rate % của các nhà cung cấp (Vinamilk, Masan, CP).
   - **Chỉ số Sức khỏe Dữ liệu (Data Quality Health)**: Biểu đồ số lỗi theo Rule và tỷ lệ giải phóng Quarantine.

---

## IV. BỘ CÂU TRUY VẤN MẪU KIỂM CHỨNG TRÊN CLICKHOUSE GOLD MARTS

### 1. Truy vấn Doanh số bán lẻ theo Cửa hàng và Kênh bán (Omni-channel Revenue)
```sql
SELECT 
    s.store_name AS CuaHang,
    f.channel AS KenhBan,
    count() AS TongSoDon,
    sum(f.gross_amount) AS DoanhThuGop,
    sum(f.discount_amount) AS TongChietKhau,
    sum(f.net_amount) AS DoanhThuThuan
FROM gold.FACT_SALES f
JOIN gold.DIM_STORE s ON f.store_key = s.store_key
GROUP BY s.store_name, f.channel
ORDER BY DoanhThuThuan DESC;
```

### 2. Kiểm toán Lệch két ca thu ngân (Cash Discrepancy Audit)
```sql
SELECT 
    shift_id,
    employee_key,
    store_key,
    cash_opening_balance AS TienDauCa,
    cash_system_expected AS TienHeThong,
    cash_actual_counted AS TienThucDem,
    cash_variance AS TienLech,
    opened_at
FROM gold.FACT_CASHIER_SHIFT
WHERE abs(cash_variance) > 50000
ORDER BY abs(cash_variance) DESC;
```

### 3. Đánh giá SLA Giao hàng & Tỷ lệ Hàng hư hỏng Nhà cung cấp (Procurement SLA)
```sql
SELECT 
    sup.supplier_name AS NhaCungCap,
    count() AS SoPhieuGiao,
    sum(f.quantity_ordered) AS DatHang,
    sum(f.quantity_delivered) AS GiaoHang,
    sum(f.quantity_accepted) AS ChapNhan,
    sum(f.quantity_rejected) AS TuChoi,
    round(sum(f.quantity_delivered) * 100.0 / sum(f.quantity_ordered), 2) AS FillRate_Pct,
    round(sum(f.quantity_rejected) * 100.0 / sum(f.quantity_delivered), 2) AS DamageRate_Pct
FROM gold.FACT_INVENTORY f
JOIN gold.DIM_SUPPLIER sup ON f.supplier_key = sup.supplier_key
GROUP BY sup.supplier_name
ORDER BY DamageRate_Pct DESC;
```

---

## V. CẨM NANG TRẢ LỜI CÁC CÂU HỎI PHẢN BIỆN CỦA HỘI ĐỒNG

### Câu hỏi 1: *"Tại sao hệ thống bắt buộc phải đi qua MinIO Bronze mà không cho dữ liệu sạch đi tắt thẳng từ SQL Server sang ClickHouse?"*
* **Trả lời**:
  1. **Bảo tồn tính nguyên bản (Raw Immutability & Replayability)**: MinIO Bronze lưu trữ bản chụp chính xác dữ liệu gốc tại thời điểm giao dịch phát sinh. Nếu DB nguồn bị drop bảng, nhân viên sửa sai hay hacker tấn công, Lakehouse vẫn có khả năng Replay lại toàn bộ lịch sử từ đầu.
  2. **Tách biệt Lưu trữ và Tính toán (Decoupled Compute & Storage)**: Kéo trực tiếp từ SQL Server sang ClickHouse sẽ biến SQL Server thành điểm nghẽn hiệu năng (bottleneck), gây nghẽn quầy thu ngân đang bán hàng ngoài siêu thị. MinIO cho phép trích xuất nhanh một lần rồi tính toán ngoài hạ tầng OLTP.
  3. **Đa dạng hóa định dạng**: SQL Server chỉ xử lý dữ liệu quan hệ, không thể lưu trữ tự nhiên các tệp Excel hay JSON clickstream lớn từ Mobile App như Object Storage.

### Câu hỏi 2: *"Khi nhân viên sửa dữ liệu trên Data Steward UI, tại sao không gọi lệnh update thẳng vào bảng Silver hoặc Gold?"*
* **Trả lời**:
  - Nếu bản ghi vi phạm cùng lúc 2 lỗi (ví dụ: vừa sai định dạng SĐT vừa sai loại tiền tệ), người dùng trên UI mới sửa xong lỗi SĐT mà đẩy thẳng vào Silver thì dữ liệu vẫn còn lỗi tiền tệ, gây rò rỉ dữ liệu bẩn vào kho phân tích.
  - Do đó, quy trình chuẩn mực là chuyển bản ghi sang trạng thái `EDITED_PENDING_RECHECK` để đẩy quay trở lại hàng đợi. Ở chu kỳ tiếp theo, PySpark sẽ tự động áp dụng toàn bộ bộ luật DQ để kiểm tra lại toàn diện trước khi cấp phép vào Silver.

### Câu hỏi 3: *"Nếu dữ liệu lỗi nằm trong Quarantine quá lâu mà không có ai xử lý thì hệ thống giải quyết ra sao?"*
* **Trả lời**:
  - Hệ thống áp dụng cơ chế tự động **Hết hạn (EXPIRED)**: Các bản ghi tồn tại trong Quarantine quá thời hạn SLA (mặc định 30 ngày) sẽ tự động bị đóng và khóa lại, tránh việc vài tháng sau có người bấm duyệt làm sai lệch báo cáo tài chính quá khứ.
  - Đồng thời áp dụng cơ chế **Lỗi thời (OUTDATED)**: Nếu chi nhánh siêu thị đã cập nhật bản ghi mới sửa lỗi trên hệ thống POS gốc, khi bản ghi mới nạp vào hệ thống, bản ghi cũ trong Quarantine sẽ tự động chuyển trạng thái `OUTDATED` và huỷ bỏ.

### Câu hỏi 4: *"Hệ thống kiểm soát chất lượng dữ liệu (Data Quality) trong đồ án có gì khác biệt so với các giải pháp như Soda Core hay Great Expectations?"*
* **Trả lời**:
  - Đồ án thiết kế mô hình **Hybrid Data Quality Gate**:
    + Về mặt cấu hình: Sử dụng cú pháp khai báo tường minh qua YAML ([`config_data_quality.yml`](file:///f:/Docs/study/DATN/tcmart_datalakehouse/src/shared/config_data_quality.yml)), tương đồng với triết lý của Soda Core và Great Expectations.
    + Về mặt thực thi: Tích hợp trực tiếp động cơ PySpark trên nền Apache Iceberg, cho phép kiểm tra song song trên các tập dữ liệu lớn mà không tốn chi phí bản quyền thương mại.
    + Về mặt xử lý ngoại lệ: Không chỉ dừng lại ở việc báo cáo (reporting) như các công cụ thuần túy, đồ án xây dựng hoàn chỉnh **Vùng cách ly (Quarantine Store)** và giao diện xử lý can thiệp của con người (Data Steward Console).
