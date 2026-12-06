# Đánh giá kiểm tra chéo dự án TC MART Data Lakehouse

**Thời điểm:** 06/12/2026. **Phương pháp:** 2 auditor độc lập (A: Code & Test, B: DevOps & Runtime), sau đó mỗi bên soát lại báo cáo của bên kia; cuối cùng kiểm tra trực quan bằng Chrome trên 5 giao diện đang chạy (mục 6). Mọi kết luận đều có bằng chứng (output lệnh thật hoặc `file:dòng`). Không sửa code, không xóa dữ liệu.

> [!CAUTION]
> **Kết luận chung: chưa có thành phần nào đạt ỔN.** Code hiện tại *chưa từng chạy thành công end-to-end một lần nào* trên môi trường thật. Dashboard và bảng Gold đang hiển thị dữ liệu cũ (từ 09–10/2026), bị trùng lặp làm doanh thu phóng đại ~1,8 lần.

---

## 1. Bảng nhãn cuối cùng (đã thống nhất sau kiểm tra chéo)

| Thành phần | Nhãn | Bằng chứng chính |
|---|---|---|
| Build Java Data Steward | 🟢 **ỔN** (chỉ phần build) | `mvn verify`: 18 test, 0 lỗi, BUILD SUCCESS |
| Bộ test Python | 🟡 **KHÔNG ỔN** | `103 passed` (chạy 2 lần, 2 người). Nhưng **40/103 test tự viết lại hàm trong file test**, không import `src/` (vd `test_reconciliation_logic.py:19,39`). Không có test cho Fintech, Ecommerce, FX, FactPayment, Customer360 |
| Compose / Makefile | 🟡 **KHÔNG ỔN** | `compose-check` qua. Nhưng `up-lakehouse` báo xong khi Airflow còn `starting` rồi `unhealthy`; Steward không có healthcheck; Spark tải 318 MB JAR mỗi lần chạy |
| SQL Server nguồn | 🟡 **KHÔNG ỔN** | 16 bảng có dữ liệu, nhưng **tên bảng UPPER_SNAKE (schema cũ) ≠ code CamelCase**. `01_init_sources.py:16-23` bỏ qua seed khi DB tồn tại nên không bao giờ tự sửa. ORDER_PAYMENT **trùng 2×** (50.000 đơn × 2 dòng cùng `TXN`, cùng số tiền) |
| MinIO | 🟡 **KHÔNG ỔN** | Đủ bucket. Bronze lẫn 2 bộ thư mục cũ/mới, không có commit marker; Silver ORDERS snapshot hiện tại 0 dòng |
| Spark | 🔴 **TỆ** | Không có container Spark như tài liệu; chạy `local[2]` bên trong Airflow 1,5 GB → chạm 98% RAM, webserver chết, container restart |
| Airflow (dịch vụ) | 🟡 **KHÔNG ỔN** | DAG import 0 lỗi. Nhưng container `unhealthy`, `No response from gunicorn master`, `Callbacks.py:45,65` lỗi `KeyError: 'dag_id'` |
| **Pipeline end-to-end** | 🔴 **TỆ** | `Invalid object name 'dbo.ProductBarcode'` → chết ở bước 1/8. Task hiện tại: **0 lần thành công**. Lịch sử: 19 fail / 2 success (2 success là code cũ, 21/10) |
| Extract POS | 🔴 **TỆ** (runtime) | Fail 2/2 lần chạy thật; ghi 9/16 bảng rồi mới fail (không nguyên tử) |
| DQ Gate + Quarantine | 🟡 **KHÔNG ỔN** | Code cũ từng chạy: 63.679 bản ghi reject, nhưng chỉ 30.321 bản duy nhất (lặp tới 8 lần), không có cột `status`. `clean_full_name` làm hỏng tên: "TC Mart" → "Tc Mart" (thấy thật trong `DIM_STORE`) |
| Vòng đời Quarantine (EXPIRED/OUTDATED) | 🔴 **TỆ** | Code chết, không ai gọi |
| SCD Type 2 (BuildDimensions) | 🟡 **KHÔNG ỔN** | Logic test tốt nhưng chưa chạy được với code hiện tại |
| Staging + EXCHANGE TABLES | 🟡 **KHÔNG ỔN** | Logic đúng (`GoldPublish.py:105-128`), nhưng `query_log`: **0 lần EXCHANGE trên Gold thật**, chỉ chạy trên `test_gold_*` |
| Dữ liệu ClickHouse Gold | 🔴 **TỆ** | FACT_SALES 577.593 dòng / 294.516 key duy nhất; FACT_CASHIER_SHIFT trùng ×7; FACT_INVENTORY 100 dòng (nguồn 20.000); **FACT_PAYMENT = 0, FACT_LOYALTY = 0**. Doanh thu 140,4 tỷ vs 78,1 tỷ sau khử trùng |
| Lũy đẳng (Idempotency) | 🔴 **TỆ** | Dữ liệu hiện có trùng ×7 do code cũ append. Code mới có chặn trùng nhưng chưa từng chạy |
| FACT_PAYMENT / FACT_LOYALTY | 🔴 **TỆ** | Không job nào trong DAG gọi; FACT_LOYALTY không có code nạp; BuildFactPayment nuốt lỗi, tự bịa surrogate key (`:139-142`) |
| Đối soát Fintech | 🔴 **TỆ** | Sinh 2.599 dòng POS giả khi lỗi (`:266-288`); không lọc phương thức điện tử nên mọi CASH thành `MISSING_IN_GATEWAY`; không có trong DAG |
| Ecommerce + Customer360 | 🔴 **TỆ** | Crash vì cột `total_pos_spend` không tồn tại (xác nhận trên DB thật); fallback 200 khách giả; SĐT lệch chuẩn `0…` vs `+84…`; **BuildCustomer360 ghi vào FACT_SALES bằng EXCHANGE → sẽ xóa toàn bộ doanh thu POS** |
| Kiểm toán tỷ giá FX | 🔴 **TỆ** | Dùng tỷ giá giả; bỏ qua `--date`; dữ liệu nguồn 100% VND (exchange_rate = 1.0000) nên không có gì để kiểm toán |
| Kho vận (Procurement) | 🟡 **KHÔNG ỔN** | Test tốt, nhưng không có trong DAG, không có bảng Gold, không có SLA đúng hạn |
| Đối soát ca thu ngân | 🟡 **KHÔNG ỔN** | Không có nhãn `RISK_*`, không có cột `expected_cash` như tài liệu |
| Data Steward (chạy thật) | 🟡 **KHÔNG ỔN** | Lên được (HTTP 200), nhưng không đăng nhập, không lưu người duyệt/lý do, chỉ hiện 3 dòng JSONL tạo tay; Approve/Ignore không đưa dữ liệu vào Silver |
| Superset | 🟡 **KHÔNG ỔN** | Healthy, 3 dashboard, 11 chart, nhưng truy vấn ra 577.593 dòng trùng; dashboard không export vào git |
| RAM | 🟡 **KHÔNG ỔN** | Idle ≈ 2,49 GiB; không OOMKilled, nhưng Airflow chạm trần khi chạy Spark |
| **Tài liệu báo cáo vs thực tế** | 🔴 **TỆ** | Xem mục 3 |

---

## 2. Năm vấn đề nghiêm trọng nhất

1. **Pipeline chưa từng chạy được.** Schema DB nguồn bị đổi tên ở commit `fae9b02` (13/10) mà không có migration. Code đúng với init script, nhưng database đang dùng là bản cũ.
2. **Dữ liệu giả trong code production.** 3 job (Fintech, Ecommerce, FX) tự sinh dữ liệu mô phỏng khi lỗi, kèm 6 job nuốt exception, nên task vẫn báo "thành công" dù hỏng.
3. **BuildCustomer360 sẽ xóa sạch FACT_SALES.** `UtilsSpark.py:81-88` bỏ qua `mode="append"` và luôn thay toàn bảng. *Chưa xảy ra* chỉ vì job này chưa bao giờ được chạy.
4. **Gold và dashboard đang hiển thị số sai.** Trùng ×2 đến ×7 do code cũ; 2/5 bảng Fact rỗng. Dữ liệu Gold bẩn còn có thể chặn pipeline mới (`BuildFactInventory.py:68-70`).
5. **4/5 nguồn dữ liệu không nằm trong luồng tự động.** DAG chỉ có 1 task POS; Fintech, Ecommerce, FX, Procurement, FactPayment, Customer360 có 0 tham chiếu trong `src/orchestration`.

---

## 3. Tài liệu Chương 2 đang khẳng định sai so với thực tế

> [!WARNING]
> Đây là rủi ro lớn khi bảo vệ: Hội đồng mở code hoặc demo sẽ thấy ngay.

| Tài liệu ghi | Thực tế |
|---|---|
| 5 Fact đầy đủ, lũy đẳng tuyệt đối | 2 Fact rỗng; dữ liệu trùng ×7 |
| Spark worker 2,5 GB; tách Airflow scheduler/webserver; Airflow 2.8.1 (Bảng 2.11) | Không có Spark worker; 1 container Airflow 1,5 GB; Airflow 2.9.3; có thêm Superset |
| Ignore Rule đưa bản ghi vào Silver; trạng thái `RE_VALIDATE_PENDING`, `REMEDIATED_CLEAN` | Không tồn tại; Java ghi rõ "không được chấp nhận vào Silver" |
| EXPIRED sau 90 ngày, chuyển Cold Archive | Code chết, dùng 30 ngày |
| Lưu người duyệt + lý do (Audit Trail) | Không lưu |
| Nhãn `RISK_HIGH_SHORTAGE`, `expected_cash` | Không có trong code/DDL |
| Ví dụ split-tender (tiền mặt + MoMo) | Dữ liệu nguồn không có đơn nào đa phương thức; chỉ có thanh toán trùng 2× |
| Kiểm toán tỷ giá USD/EUR qua Open Exchange Rates API | 100% VND; không gọi API thật |
| Staging `gold_staging.*` | `gold.<bảng>__stage_<uuid>` |
| README: DQ dùng Soda Core | 0 dòng code dùng Soda |

---

## 4. Thay đổi chưa commit cần xử lý

`infra/bi/docker-compose.yml`, `infra/bi/superset-init.sh`, `infra/lakehouse/docker-compose.yml`: đổi `CHANGE_ME` thành mật khẩu cứng (`tcmart2026`, `admin/admin`, `minioadmin2026`), và thêm `|| true` sau `set_database_uri`. Hậu quả: vô hiệu hóa cơ chế fail-fast và che lỗi kết nối ClickHouse.

---

## 5. Thứ tự sửa đề xuất

| # | Việc | Ghi chú |
|---|---|---|
| 1 | Tạo lại DB nguồn từ init script hiện tại | **Phải xóa volume SQL Server**, cần bạn đồng ý |
| 2 | Dọn Gold (truncate các bảng FACT/DIM) | Xóa dữ liệu trùng cũ |
| 3 | Chạy pipeline POS end-to-end 1 lần thành công, sau đó chạy lại lần 2 để chứng minh không nhân đôi | Đây là bằng chứng quan trọng nhất cho Chương 4 |
| 4 | Bỏ toàn bộ fallback dữ liệu giả và `except: pass` | Fintech, Ecommerce, FX, FactPayment… |
| 5 | Sửa BuildCustomer360 không ghi đè FACT_SALES | Nguy cơ mất dữ liệu |
| 6 | Hoặc đưa các nguồn còn lại vào DAG, hoặc hạ khẳng định trong tài liệu xuống "đề xuất" | Theo nguyên tắc 4 trạng thái |
| 7 | Hoàn tác mật khẩu cứng và `|| true` | |
| 8 | Sửa Chương 2 cho khớp thực tế | Bảng 2.11, Quarantine, ca thu ngân, split-tender, FX |

---

## 6. Kiểm tra trực quan trên giao diện thật (Chrome)

Mọi kết luận của hai auditor đều **khớp với những gì hiển thị trên màn hình**; không có điểm mâu thuẫn.

| Giao diện | Nhãn | Thấy gì trên màn hình |
|---|---|---|
| Airflow `:8080` | 🔴 **TỆ** (pipeline) | `tcmart_daily_incremental`: 2 success / 20 failed, đúng 1 task. Log: `Invalid object name 'dbo.ProductBarcode'` và 6 bảng khác. `tcmart_init_historical_load` có 1 run "running" treo từ 30/09 |
| Superset `:8088` | 🟡 **KHÔNG ỔN** | KPI doanh thu **140.397.011.332 ₫** (bằng đúng tổng tính cả dòng trùng). Card "Tổng Doanh Thu Toàn Hệ Thống" lại hiện 317M. 1 chart "No results", 1 dashboard trống, trục quý hiện số 0–10. Tổng bán − giảm giá lệch KPI ~137,6 triệu |
| Data Steward `:8000` | 🟡 **KHÔNG ỔN** (sát TỆ) | Không đăng nhập; chỉ 2 dòng tạo tay (`PRD-MIGOI-11`, `PAY-9921`); nút "Bỏ qua" gọi `/api/approve`; không có ô nhập lý do. ~19 file lỗi do pipeline sinh trong `rejected_records/` không được hiển thị |
| MinIO `:9001` | 🟡 **KHÔNG ỔN** | Bronze 8,2 MiB, thư mục trùng 2 kiểu tên (`ORDERS/` và `Orders/`); **bucket `tcmart-gold` rỗng** |
| ClickHouse `:8123/play` | 🟡 **KHÔNG ỔN** (UI tốt, số liệu sai) | FACT_SALES 577.593 / 294.516 key, khử trùng còn **78,1 tỷ**; có key lặp 3 lần. FACT_CASHIER_SHIFT 35.000 / 5.000. DIM_STORE có "Tc Mart Quận" (mất số quận) |

````carousel
![Airflow – 2 success / 20 failed](audit_20261206_images/airflow_grid.png)
<!-- slide -->
![Airflow – log lỗi dbo.ProductBarcode](audit_20261206_images/airflow_log_error.png)
<!-- slide -->
![Airflow – DAG chỉ 1 task](audit_20261206_images/airflow_graph.png)
<!-- slide -->
![Superset – Báo cáo doanh thu 140 tỷ](audit_20261206_images/superset_dash2.png)
<!-- slide -->
![Superset – TC-MART-DASHBOARD](audit_20261206_images/superset_dash1.png)
<!-- slide -->
![Data Steward – 2 dòng tạo tay, không đăng nhập](audit_20261206_images/steward.png)
<!-- slide -->
![MinIO – rejected_records không hiển thị trên Steward](audit_20261206_images/minio_rejected.png)
<!-- slide -->
![ClickHouse – 577593 dòng / 294516 key](audit_20261206_images/clickhouse_fact_sales.png)
<!-- slide -->
![ClickHouse – tên cửa hàng "Tc Mart"](audit_20261206_images/clickhouse_dim_store.png)
````

---

## 7. Chưa xác minh được

- Pipeline chạy trên DB tạo mới từ init script (cần xóa volume).
- Lũy đẳng thực tế của code staged-publish hiện tại.
- Các bước Cleanse/Build*/Audit của code hiện tại (pipeline chưa từng chạy tới).
- Thao tác Approve/Reject của Steward (không POST để tránh ghi dữ liệu).

