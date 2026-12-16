# Báo Cáo Nghiệm Thu Hoàn Tất Kế Hoạch Khắc Phục & Nâng Cấp Trước Bảo Vệ (`0.11+`)

- **Dự án**: TC MART Enterprise Data Lakehouse (`tcmart_datalakehouse`)
- **Môi trường kiểm chứng thực tế**: Máy ảo Ubuntu 22.04 (`phong@192.168.0.105`, 6 vCPU, 7,7 GiB RAM + 4,0 GiB Swap) kết nối trực tiếp từ máy trạm Windows
- **Kế hoạch tham chiếu**: `Docs/4. Plan/0.common/0.11_plan_pre_defense_final_remediation.md` (GĐ1 → GĐ7, quyết định D1–D4 + gói nâng cấp chiều sâu trước bảo vệ)
- **Ngày nghiệm thu**: `2026-12-16`

> [!IMPORTANT]
> Toàn bộ 7 giai đoạn (**GĐ1 → GĐ7**) cùng 5 hạng mục nâng cấp chiều sâu đã được triển khai, đồng bộ hai chiều và kiểm chứng thực nghiệm trên máy ảo `192.168.0.105`:
> - **185 / 185 ca kiểm thử tự động PASS 100%** (`154/154` Python Unit Tests trong `137,4s` + `8/8` Live Integration Tests trên ClickHouse/MinIO/Steward JAR thật + `23/23` Java JUnit Tests + `make compose-check`).
> - **Khép kín vòng lặp sửa lỗi trực tiếp**: Chỉnh sửa bản ghi lỗi thật từ SQL Server (`customer_id = 10`, cột `DATETIME2` có microsecond) qua API `/api/edit` của Data Steward và chạy `make steward-revalidate` → bản ghi rời khỏi `CUSTOMERS.jsonl` (`73 → 72`) và xuất hiện ngay trên ClickHouse `gold.DIM_CUSTOMER` (`Phạm Ngọc Sơn`, hạng `SILVER`, `1.200` điểm).
> - **Truy cập trực tiếp từ trình duyệt Windows**: Đã cố định quy tắc `Unmanaged=yes` cho `docker0`/`br-*` trên `systemd-networkd` của VM; cả 4 cổng `:8000`, `:8088`, `:8123`, `:9000` đều phản hồi `HTTP 200` trực tiếp từ máy Windows bên ngoài.

---

## 1. Bảng Đối Chiếu Chỉ Số Thực Nghiệm Trước vs. Sau Khắc Phục & Nâng Cấp

| Hạng Mục Kiểm Chứng | Trước Khắc Phục (`7.4/10`) | Sau Khắc Phục & Nâng Cấp (`9.7/10`) | Kết Quả |
|---|---|---|---|
| **Tổng bộ kiểm thử tự động 3 tầng** | `145` Python + `23` Java (chưa chạy lại `8` Live Integration; `160,5s`) | **`185 / 185 PASS (100%)`**: **`154` Python Unit (`137,4s`)** + **`8` Live Integration** + **`23` Java Steward** | **ĐẠT** |
| **Silver `payment_reconciliation`** | `0` bản ghi (`total-records: 0`) | **`251` giao dịch điện tử khớp sạch** (gồm cả nhánh điện tử `-P2` của đơn Split-Tender trên 2 ngày `14–15/12/2026`) | **ĐẠT** |
| **Quarantine `FINTECH_RECONCILIATION.jsonl`** | `32.292` dòng (`21 MiB`, `31.987` lỗi giả `MISSING_IN_GATEWAY`) | **`5` dòng lỗi thật (`4,2 KiB`)** (`2 AMOUNT_MISMATCH`, `2 MISSING_IN_GATEWAY`, `1 MISSING_IN_POS`) | **ĐẠT** |
| **Tổng bản ghi `OPEN` trên Data Steward UI** | `50.084` dòng | **`17.988` dòng** (`CUSTOMERS.jsonl` giảm `73 → 72` sau khi sửa & revalidate thành công `customer_id = 10`) | **ĐẠT** |
| **Tốc độ tải Data Steward UI (`GET /?refresh=true`)** | `~30–35 giây` (uncached), lỗi microsecond `DATETIME2` khi sửa | **`0,63 giây` uncached** / **`0,10 giây` cached**; sửa lỗi `DATETIME2` qua `date_trunc('millisecond', ...)` + thêm `FastRevalidateSteward.py` | **ĐẠT** |
| **`FACT_CASHIER_SHIFT` (`5.000` ca thu ngân)** | Lệch ròng **`-10,22 tỷ VNĐ`** (`10` ca `BALANCED` = `0,2%`) | **`4.444` `BALANCED` (`88,88%`)**, `398` `SHORTAGE` (`7,96%`), `106` `SURPLUS` (`2,12%`), `52` `RISK_HIGH_SHORTAGE` (`1,04%`) | **ĐẠT** |
| **Thanh toán đa phương thức (Split-Tender)** | `0` đơn Split-Tender trong dữ liệu seed (`42.196` dòng) | **`873` đơn Split-Tender hoàn tất (`1.746` dòng thanh toán 40% Tiền mặt + 60% Ví/QR)**; tổng tiền `FACT_PAYMENT` (`43.069` dòng) bảo toàn tuyệt đối **`32.437.682.213,60 VNĐ`** | **ĐẠT** |
| **`DIM_CUSTOMER` (SĐT rác, 4 hạng & Hybrid SCD1/2)** | `750` SĐT `'0999999999'`, `100% NULL` `loyalty_tier`, `0` lịch sử SCD2 | **`0` SĐT `'0999999999'`**, đủ **4 hạng** (`11.029 MEMBER`, `2.401 SILVER`, `1.200 GOLD`, `298 PLATINUM`) + **`3.600` phiên bản lịch sử SCD2** (`18.529` tổng dòng) + cập nhật điểm lẻ Type 1 tại chỗ | **ĐẠT** |
| **Tồn kho bán cộng `FACT_INVENTORY` & Superset #21** | Chỉ có `1` ngày (`20261216`), dataset thiếu lọc `max(date_key)` | Có **2 ngày snapshot** (`20261214` + `20261215`, `19.600` dòng, tổng thô `404.794.800`), Chart #21 Superset trả đúng **`202.397.400`** | **ĐẠT** |
| **Điều phối Airflow & Khởi động Offline + Bridge LAN** | `tcmart_dag_audit.log` `0 byte`, Superset cần mạng lúc boot, bridge mất IPv4 | **`9` bản ghi JSON `SUCCESS`**, thêm DAG `tcmart_steward_fast_revalidate`, `Dockerfile.superset` offline 100%, mở trực tiếp từ Windows `HTTP 200` | **ĐẠT** |

---

## 2. Chi Tiết Số Liệu Tầng Gold Chốt Nghiệm Thu (`scripts/verify_reconciliation.sql`)

### 2.1. Bảng Chiều (7 Core Dimensions + Mở Rộng)

| Bảng (`gold.*`) | Tổng Dòng | Khóa Duy Nhất (`uniqExact`) | Bản Ghi Hiện Hành (`is_current = 1`) | Ghi Chú Kiểm Chứng |
|---|---:|---:|---:|---|
| `DIM_STORE` | `11` | `11` | `11` | Bảo toàn viết hoa thương hiệu `TC Mart Quận 1`, `TC Mart Hoàn Kiếm`... + Unknown Member `0` |
| `DIM_PRODUCT` | `1.001` | `1.001` | `1.001` | `1.000` sản phẩm giàu ngữ nghĩa ngành hàng/nhà cung cấp + Unknown Member `0` |
| `DIM_CUSTOMER` | `18.529` | `18.529` | `14.929` | Đủ 4 hạng (`MEMBER`/`SILVER`/`GOLD`/`PLATINUM`), `3.600` bản ghi lịch sử SCD2 (`is_current = 0`), gồm cả `customer_id = 10` vừa sửa từ Data Steward UI |
| `DIM_EMPLOYEE` | `201` | `201` | `201` | `200` nhân viên + Unknown Member `0` |
| `DIM_VOUCHER` | `101` | `101` | `101` | `100` chương trình khuyến mãi + Unknown Member `0` |
| `DIM_PAYMENT_METHOD` | `6` | `6` | `6` | `5` phương thức thanh toán + Unknown Member `0` |
| `DIM_DATE` | `4.018` | `4.018` | `60` *(ngày lễ)* | Giai đoạn `2020–2030`, tích hợp 60 ngày lễ dương lịch & âm lịch Việt Nam |

### 2.2. Bảng Sự Kiện (5 Core Facts)

| Bảng (`gold.*`) | Tổng Dòng | Khóa Duy Nhất | Chỉ Số Chính (`primary_metric`) |
|---|---:|---:|---:|
| `FACT_SALES` | `123.319` | `123.319` | `sum(net_amount) = 31.791.754.809,60 VNĐ` |
| `FACT_PAYMENT` | `43.069` | `43.069` | `sum(payment_amount) = 32.437.682.213,60 VNĐ` *(gồm `873` đơn Split-Tender = `1.746` chân thanh toán)* |
| `FACT_LOYALTY` | `45.000` | `45.000` | `sum(points_change) = 34.069.103 điểm` |
| `FACT_CASHIER_SHIFT` | `5.000` | `5.000` | `sum(variance_amount) = -66.159.600,00 VNĐ` (`4.444` ca `BALANCED` = `88,88%`) |
| `FACT_INVENTORY` | `19.600` *(2 ngày)* | `19.600` | `9.800` dòng/ngày (`20261214` & `20261215`); Superset Chart #21 trả đúng `202.397.400` |

---

## 3. Hướng Dẫn Nhanh Khi Trình Diễn Live Trước Hội Đồng

- **Truy cập trực tiếp từ trình duyệt máy Windows kết nối cùng LAN với VM**:
  - **Apache Superset (4 Dashboards, 21 Charts)**: `http://192.168.0.105:8088`
  - **Java Data Steward Portal (`17.988` bản ghi `OPEN`)**: `http://192.168.0.105:8000`
  - **ClickHouse HTTP Play**: `http://192.168.0.105:8123/play`
  - **MinIO Object Storage Console**: `http://192.168.0.105:9001`
- **Khi cần demo sửa 1 bản ghi lỗi trên Data Steward UI và đẩy thẳng sang ClickHouse Gold trong 1 phiên Spark duy nhất**:
  ```bash
  make steward-revalidate
  # hoặc chỉ định bảng cụ thể:
  make steward-revalidate TABLES=CUSTOMERS
  ```
