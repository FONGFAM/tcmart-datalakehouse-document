# CHƯƠNG 2: PHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ HỆ THỐNG

---

## 2.1. Phân tích yêu cầu chức năng và phân quyền hệ thống

### 2.1.1. Khảo sát hiện trạng và xác định bài toán

#### a) Hiện trạng vận hành dữ liệu bán lẻ
Tại chuỗi siêu thị TC MART, dữ liệu tác nghiệp phát sinh từ nhiều kênh độc lập: hệ thống máy bán hàng POS tại điểm bán, chứng từ kho vận tiếp nhận hàng hóa từ nhà cung cấp, ứng dụng thương mại điện tử trực tuyến, sao kê từ các cổng thanh toán số (VNPay, MoMo) và tỷ giá ngoại tệ ngân hàng. Khảo sát thực tế chỉ ra bốn nút thắt kỹ thuật lớn:
* **Dữ liệu phân mảnh (Data Silos)**: Các nguồn dữ liệu được lưu trữ trên các nền tảng công nghệ dị thể (RDBMS, tệp bảng tính Excel/CSV, tệp sự kiện JSON Lines bán cấu trúc), thiếu cơ chế đồng bộ và tích hợp tập trung, gây cản trở công tác phân tích hợp nhất.
* **Thất thoát dòng tiền và khó khăn trong kiểm toán ca thu ngân**: Hoạt động bán lẻ chấp nhận đồng thời nhiều phương thức thanh toán (tiền mặt, chuyển khoản, ví điện tử, ngoại tệ). Việc kiểm đếm thủ công cuối ca thường xuyên phát sinh chênh lệch tiền mặt (Cash Variance) giữa sổ sách và tiền thực tế mà không có công cụ tự động đối soát nguyên nhân.
* **Đơn hàng treo và sai lệch đối soát cổng thanh toán**: Sự cố gián đoạn đường truyền giữa máy POS và cổng thanh toán đối tác dẫn đến hiện tượng khách hàng đã bị trừ tiền trên ví nhưng máy POS chưa in hóa đơn, hoặc ngược lại quầy thu ngân ghi nhận thành công nhưng tiền chưa về tài khoản doanh nghiệp.
* **Xử lý dữ liệu bẩn thiếu kiểm soát (Data Quality Blindspots)**: Khi gặp bản ghi lỗi (sai mã vạch, thiếu khóa ngoại, số lượng âm phi lý), các quy trình truyền thống hoặc là dừng toàn bộ hệ thống gây chậm trễ báo cáo, hoặc là bỏ qua âm thầm dẫn đến sai lệch số liệu kinh doanh.

#### b) Hướng giải quyết của hệ thống
Hệ thống **TC MART Data Lakehouse** được thiết kế nhằm gom toàn bộ các luồng dữ liệu về một kiến trúc xử lý tập trung:
* Xây dựng hồ dữ liệu theo kiến trúc Medallion (Bronze – Silver – Gold) kết hợp công nghệ điện toán phân tán Apache Spark và cơ sở dữ liệu định hướng cột hiệu năng cao ClickHouse.
* Tích hợp cổng kiểm tra chất lượng dữ liệu (Data Quality Gate) hai chặng và thiết lập **Vùng cách ly dữ liệu lỗi (Quarantine Zone)** với vòng đời xử lý hoàn chỉnh (`PENDING`, `APPROVED`/Ignore Rule, `REJECTED`, `EXPIRED`, `OUTDATED`), kết hợp giao diện chuyên trách bằng Java Spring Boot cho người vận hành (Data Steward).
* Triển khai mô hình dữ liệu đa chiều Star/Galaxy Schema bám sát phương pháp luận Kimball, hỗ trợ quản trị lịch sử thay đổi thực thể chậm (SCD Type 2) và tự động hóa điều phối qua Apache Airflow.

---

### 2.1.2. Tác nhân và mô hình phân quyền theo vai trò (RBAC)

Hệ thống phục vụ bốn vai trò người dùng (Actors) cùng một tác nhân hệ thống tự động:

1. **Kỹ sư dữ liệu (Data Engineer)**: Chịu trách nhiệm thiết lập hạ tầng, cấu hình tham số cụm tính toán Spark, định nghĩa lịch trình và cơ chế khóa tiến trình (`pipeline_lock`) trên Apache Airflow, giám sát tài nguyên Docker container và triển khai các tệp DDL tại tầng Gold (ClickHouse).
2. **Chuyên viên quản trị dữ liệu (Data Steward)**: Trực tiếp tương tác với cổng web Java Spring Boot, theo dõi các bản ghi vi phạm chất lượng dữ liệu tại vùng Quarantine, thực hiện rà soát căn cứ, chỉnh sửa thông tin, phê duyệt cho phép bỏ qua rule cảnh báo (`Ignore Rule`) hoặc đánh dấu hủy bỏ bản ghi rác.
3. **Quản lý cửa hàng và Kế toán kiểm toán (Store Manager / Auditor)**: Theo dõi báo cáo kiểm toán chênh lệch tiền mặt ca thu ngân (Cash Variance), đối soát công nợ nhà cung cấp theo chỉ số SLA giao hàng tại kho, và kiểm tra các giao dịch bất thường về tỷ giá quy đổi ngoại tệ.
4. **Nhà phân tích kinh doanh và Ban lãnh đạo (Business Analyst / Executive)**: Khai thác các bảng thông tin phân tích trực quan (Dashboards) trên Apache Superset, theo dõi các chỉ số KPI: doanh thu trên mỗi mét vuông sàn bán lẻ ($/m^2$), tốc độ luân chuyển hàng tồn kho, tỷ lệ hao hụt và phân khúc chân dung khách hàng 360 độ.
5. **Tác nhân tự động hóa (System Orchestrator - Apache Airflow & Soda Core)**: Tác nhân nền tảng tự động kích hoạt các đường ống dữ liệu, trích xuất dữ liệu thô, thực thi bộ kiểm tra chất lượng dữ liệu và kích hoạt cơ chế Staging Table Swap sang ClickHouse.

```
       ┌────────────────────────────────────────────────────────┐
       │ Tầng 1: Xác thực danh tính (Authentication)           │
       │ Kiểm tra phiên đăng nhập và định danh tài khoản hợp lệ│
       └──────────────────────────┬─────────────────────────────┘
                                  ▼
       ┌────────────────────────────────────────────────────────┐
       │ Tầng 2: Phân định phạm vi dữ liệu (Data Scope)         │
       │ Kiểm tra quyền truy cập theo chi nhánh hoặc phân hệ    │
       └──────────────────────────┬─────────────────────────────┘
                                  ▼
       ┌────────────────────────────────────────────────────────┐
       │ Tầng 3: Kiểm soát vai trò chức năng (Role Privilege)   │
       │ RBAC: Data Engineer, Data Steward, Auditor, Analyst    │
       └──────────────────────────┬─────────────────────────────┘
                                  ▼
       ┌────────────────────────────────────────────────────────┐
       │ Tầng 4: Ràng buộc trạng thái dữ liệu (State Integrity) │
       │ Chỉ cho phép sửa đổi khi trạng thái bản ghi là PENDING │
       └────────────────────────────────────────────────────────┘
```

---

### 2.1.3. Sơ đồ phân cấp chức năng (BFD - Business Function Diagram)

Hệ thống TC MART Data Lakehouse được phân rã thành năm khối chức năng nghiệp vụ trọng tâm:

```mermaid
graph TD
    ROOT["HỆ THỐNG TC MART DATA LAKEHOUSE"]

    F1["1. Thu Thập & Ingestion Đa Nguồn"]
    F2["2. Xử Lý & Làm Sạch (Silver Zone)"]
    F3["3. Quản Trị Chất Lượng & Cách Ly Lỗi"]
    F4["4. Kho Dữ Liệu Phân Tích (Gold Zone)"]
    F5["5. Điều Phối & Phục Vụ Phân Tích"]

    ROOT --> F1
    ROOT --> F2
    ROOT --> F3
    ROOT --> F4
    ROOT --> F5

    F1 --> F11["1.1 Trích xuất POS 16 bảng (Full/CDC)"]
    F1 --> F12["1.2 Thu thập chứng từ kho GRN (Excel/CSV)"]
    F1 --> F13["1.3 Nhận luồng sự kiện TMĐT (JSONL)"]
    F1 --> F14["1.4 Thu thập sao kê đối soát Fintech"]
    F1 --> F15["1.5 Gọi REST API tỷ giá & thời tiết"]

    F2 --> F21["2.1 Khử trùng lặp & ép kiểu lược đồ"]
    F2 --> F22["2.2 Chuẩn hóa số điện thoại & địa chỉ"]
    F2 --> F23["2.3 Giải nén JSON lồng đơn hàng online"]
    F2 --> F24["2.4 Đối soát chéo đơn hàng & cổng ví"]
    F2 --> F25["2.5 Tính toán SCD Type 2 bằng mã băm dòng"]

    F3 --> F31["3.1 Kiểm tra quy tắc Soda Core (DQ Gate)"]
    F3 --> F32["3.2 Phân luồng & gắn nhãn mã lỗi tự động"]
    F3 --> F33["3.3 Cổng tương tác Java Data Steward UI"]
    F3 --> F34["3.4 Phê duyệt & gán nhãn bỏ qua rule (Ignore)"]
    F3 --> F35["3.5 Tự động hết hạn (Expire) & hủy lỗi thời"]

    F4 --> F41["4.1 Quản trị 7 bảng chiều (Dims SCD2)"]
    F4 --> F42["4.2 Nạp 5 bảng sự kiện (Fact Tables)"]
    F4 --> F43["4.3 Xây dựng bảng Customer 360"]
    F4 --> F44["4.4 Cơ chế Staging Table Swap lũy đẳng"]

    F5 --> F51["5.1 Quản lý DAGs & Khóa tiến trình Airflow"]
    F5 --> F52["5.2 Khởi động hạ tầng Docker theo pha"]
    F5 --> F53["5.3 Trực quan hóa Dashboard Apache Superset"]
    F5 --> F54["5.4 Bộ sinh kịch bản demo 7 ngày liên tục"]
```

#### Hình 2.1: Sơ đồ phân cấp chức năng (BFD) của hệ thống TC MART Data Lakehouse

---

### 2.1.4. Sơ đồ Use Case tổng quát

Mô hình Use Case tổng quát thể hiện sự tương tác giữa các nhóm tác nhân với các phân hệ chính của hệ thống:

```mermaid
flowchart LR
    subgraph Actors ["Tác nhân (Actors)"]
        DE((Data Engineer))
        DS((Data Steward))
        AUD((Auditor / Accountant))
        BA((Business Analyst))
        SYS((Airflow Scheduler))
    end

    subgraph UseCases ["Các Nhóm Chức Năng Cốt Lõi"]
        UC1(["Cấu hình & Giám sát Pipelines"])
        UC2(["Kích hoạt luồng chạy tăng trưởng hàng ngày"])
        UC3(["Tra cứu & Duyệt bản ghi cách ly lỗi"])
        UC4(["Gán nhãn bỏ qua rule vi phạm (Ignore Rule)"])
        UC5(["Kiểm toán lệch két tiền mặt & chênh lệch FX"])
        UC6(["Đối soát công nợ & SLA nhà cung cấp kho"])
        UC7(["Phân tích doanh thu / m2 sàn & hiệu suất"])
        UC8(["Truy vấn hợp nhất hành vi Customer 360"])
    end

    DE --> UC1
    SYS --> UC2
    DS --> UC3
    DS --> UC4
    AUD --> UC5
    AUD --> UC6
    BA --> UC7
    BA --> UC8
```

#### Hình 2.2: Sơ đồ Use Case tổng quát của hệ thống

---

### 2.1.5. Các đặc tả Use Case nghiệp vụ trọng tâm

Nhằm làm rõ quy trình tương tác và xử lý dữ liệu, hệ thống đặc tả chi tiết bốn use case kỹ thuật tiêu biểu:

#### Bảng 2.1: Đặc tả use case UC01 – Trích xuất và nạp dữ liệu tăng trưởng hàng ngày
| Thuộc tính | Nội dung đặc tả |
| :--- | :--- |
| **Mã Use Case** | **UC01** |
| **Tên Use Case** | Trích xuất và nạp dữ liệu tăng trưởng hàng ngày (Daily Incremental Pipeline) |
| **Tác nhân** | Tác nhân hệ thống (Apache Airflow Scheduler), Kỹ sư dữ liệu (giám sát) |
| **Mô tả** | Tự động hóa việc trích xuất các giao dịch mới phát sinh trong ngày từ SQL Server POS, chuyển đổi tại Silver và nạp vào ClickHouse Gold. |
| **Tiền điều kiện** | Dịch vụ SQL Server, MinIO, ClickHouse và Airflow đang ở trạng thái hoạt động; khóa `pipeline_lock` khả dụng. |
| **Luồng sự kiện chính** | 1. Airflow Scheduler kích hoạt task theo lịch `@daily` vào lúc 01:00 sáng.<br>2. Hệ thống kiểm tra và chiếm dụng file lock độc quyền `/tmp/tcmart_pos_pipeline.lock`.<br>3. Trích xuất các bản ghi thay đổi (CDC) theo ngày `run_date` và ghi vào Bronze Zone dạng Parquet.<br>4. PySpark đọc dữ liệu Bronze, thực hiện làm sạch và chạy các quy tắc Soda Core DQ.<br>5. Các bản ghi lỗi được phân luồng sang Quarantine Store; các bản ghi đạt chuẩn được nạp vào Silver.<br>6. Xử lý cập nhật biến động SCD Type 2 cho các Dimensions và nạp Fact Sales vào bảng tạm Staging.<br>7. Thực thi hoán đổi bảng tạm (Table Swap) sang bảng Gold chính thức trên ClickHouse.<br>8. Giải phóng `pipeline_lock`, ghi nhận nhật ký hoàn thành và gửi callback thông báo. |
| **Luồng thay thế** | 2a. Khóa `pipeline_lock` đang bị chiếm bởi một tiến trình khác: Hệ thống từ chối chạy đan xen, Airflow đưa tác vụ vào hàng đợi thử lại (Retry) sau 5 phút.<br>4a. Tệp nguồn bị hỏng cấu trúc (Corrupted Parquet): Hệ thống bắn cảnh báo, ghi log lỗi và dừng tác vụ nạp. |
| **Hậu điều kiện** | Dữ liệu giao dịch ngày mới được cập nhật an toàn vào tầng Gold; không có hiện tượng trùng lặp dữ liệu (Idempotent). |

---

#### Bảng 2.2: Đặc tả use case UC02 – Đối soát chênh lệch ca thu ngân (Cash Variance Audit)
| Thuộc tính | Nội dung đặc tả |
| :--- | :--- |
| **Mã Use Case** | **UC02** |
| **Tên Use Case** | Kiểm toán chênh lệch tiền mặt ca thu ngân (Cashier Shift Variance Audit) |
| **Tác nhân** | Quản lý cửa hàng, Kế toán kiểm toán (Auditor) |
| **Mô tả** | Tự động tính toán số tiền mặt lý thuyết theo hệ thống, đối chiếu với số tiền mặt kiểm đếm thực tế của nhân viên thu ngân và gắn nhãn mức độ rủi ro thất thoát. |
| **Tiền điều kiện** | Ca thu ngân đã thực hiện đóng ca và nhập số tiền mặt kiểm đếm cuối ca vào cơ sở dữ liệu nguồn. |
| **Luồng sự kiện chính** | 1. Tiến trình kiểm toán PySpark quét bảng `CashierShift` và bảng chi tiết thanh toán `OrderPayment`.<br>2. Tính tổng tiền mặt thu vào: $Total\_Cash\_In = \sum (\text{Thanh toán tiền mặt trong ca})$.<br>3. Tính tổng tiền hoàn trả khách: $Total\_Cash\_Refund = \sum (\text{Hoàn tiền mặt trong ca})$.<br>4. Xác định tiền mặt hệ thống: $System\_Cash = Cash\_Opening + Total\_Cash\_In - Total\_Cash\_Refund$.<br>5. Tính toán chênh lệch kiểm toán: $Variance = Actual\_Cash\_Closing - System\_Cash$.<br>6. Gắn cờ phân loại: $Variance = 0$ (Cân đối); $Variance > 0$ (Thừa tiền mặt); $Variance < 0$ (Thất thoát tiền mặt).<br>7. Ghi nhận kết quả vào bảng sự kiện `FACT_CASHIER_SHIFT` phục vụ hiển thị trên Superset. |
| **Luồng thay thế** | 5a. Mức độ thiếu hụt vượt quá ngưỡng trọng yếu (> 500,000 VND): Hệ thống tự động kích hoạt cảnh báo bất thường và đẩy vào bảng theo dõi rủi ro kiểm toán nội bộ. |
| **Hậu điều kiện** | Mọi ca thu ngân đều được đối soát minh bạch; ban quản lý có đủ bằng chứng quy trách nhiệm vật chất. |

---

#### Bảng 2.3: Đặc tả use case UC03 – Xử lý và phê duyệt dữ liệu cách ly (Data Steward Remediation)
| Thuộc tính | Nội dung đặc tả |
| :--- | :--- |
| **Mã Use Case** | **UC03** |
| **Tên Use Case** | Phê duyệt và xử lý dữ liệu tại vùng cách ly (Quarantine Remediation) |
| **Tác nhân** | Chuyên viên quản trị dữ liệu (Data Steward) |
| **Mô tả** | Chuyên viên truy cập cổng Java Spring Boot để tra cứu bản ghi bị lỗi, xác minh nghiệp vụ, sửa lỗi hoặc gán cờ bỏ qua quy tắc kiểm tra để đưa bản ghi trở lại đường ống xử lý. |
| **Tiền điều kiện** | Bản ghi lỗi đang ở trạng thái `PENDING` trong kho lưu trữ `QuarantineStore`. |
| **Luồng sự kiện chính** | 1. Chuyên viên đăng nhập vào ứng dụng web Data Steward UI (`http://localhost:8000`).<br>2. Lọc danh sách bản ghi lỗi theo mã lỗi (ví dụ: `ERR_INVALID_RANGE`, `ERR_FX_ANOMALY`) hoặc theo ngày phát sinh.<br>3. Chọn xem chi tiết một bản ghi: hệ thống hiển thị dữ liệu gốc, thông điệp lỗi và mã quy tắc bị vi phạm.<br>4. Chuyên viên phân tích nghiệp vụ:<br>&nbsp;&nbsp;&nbsp;&nbsp;a) Nếu dữ liệu bị sai: Chuyên viên chỉnh sửa trực tiếp giá trị trên giao diện và bấm "Cập nhật".<br>&nbsp;&nbsp;&nbsp;&nbsp;b) Nếu dữ liệu thực tế đúng (ngoại lệ hợp lệ): Chuyên viên bấm "Duyệt & Bỏ qua rule" (`Ignore Rule`).<br>5. Hệ thống cập nhật trạng thái bản ghi thành `APPROVED`, gắn danh sách rule cần bỏ qua và đưa bản ghi vào hàng đợi tái xử lý.<br>6. Ở chu kỳ ETL tiếp theo, PySpark đọc lại bản ghi đã duyệt, bỏ qua các rule được miễn trừ và nạp vào Silver. |
| **Luồng thay thế** | 4c. Bản ghi là rác không thể khắc phục: Chuyên viên bấm "Từ chối" (`REJECTED`) kèm ghi chú lý do giải trình.<br>4d. Bản ghi trong nguồn đã được nhân viên sửa và sinh bản ghi mới: Hệ thống tự động đánh dấu bản ghi cũ trong Quarantine là `OUTDATED`.<br>4e. Bản ghi tồn tại quá 30 ngày không ai xử lý: Hệ thống tự động chuyển sang trạng thái `EXPIRED`. |
| **Hậu điều kiện** | Bản ghi lỗi được giải phóng khỏi vùng cách ly đúng quy trình; không để lọt dữ liệu bẩn vào kho dữ liệu Gold. |

---

#### Bảng 2.4: Đặc tả use case UC04 – Nạp bảng đa chiều Gold theo cơ chế Staging Swap
| Thuộc tính | Nội dung đặc tả |
| :--- | :--- |
| **Mã Use Case** | **UC04** |
| **Tên Use Case** | Nạp dữ liệu đa chiều Gold theo cơ chế Staging Table Swap |
| **Tác nhân** | Tác nhân hệ thống (Apache Spark & ClickHouse Driver) |
| **Mô tả** | Đảm bảo việc nạp dữ liệu vào các bảng Fact/Dimension của ClickHouse diễn ra an toàn, không làm gián đoạn các truy vấn báo cáo đang chạy và đảm bảo tính lũy đẳng (Idempotency). |
| **Tiền điều kiện** | Dữ liệu sạch tầng Silver đã sẵn sàng trên MinIO. |
| **Luồng sự kiện chính** | 1. Tiến trình PySpark tạo một bảng tạm `staging_fact_sales` có cùng cấu trúc với bảng đích trên ClickHouse.<br>2. Nạp toàn bộ dữ liệu đã được tính toán khóa thay thế (Surrogate Key) vào bảng tạm `staging_fact_sales`.<br>3. Kiểm tra tính toàn vẹn số lượng dòng và tổng giá trị kiểm soát (Checksum / Row Count verification).<br>4. Thực thi câu lệnh hoán đổi hoặc xóa phân vùng trùng lặp theo ngày: `ALTER TABLE fact_sales DROP PARTITION run_date`.<br>5. Nạp dữ liệu từ bảng tạm sang bảng đích chính thức `fact_sales`.<br>6. Xóa bỏ bảng tạm sau khi hoàn tất. |
| **Luồng thay thế** | 3a. Dữ liệu trên bảng tạm không khớp tổng dòng kiểm soát: Hệ thống rollback, hủy bảng tạm và giữ nguyên bảng đích cũ. |
| **Hậu điều kiện** | Bảng Gold luôn ở trạng thái nhất quán; người dùng dashboard Superset không bao giờ nhìn thấy dữ liệu dở dang. |

---

### 2.1.6. Yêu cầu phi chức năng

Hệ thống TC MART Data Lakehouse được thiết kế đáp ứng các tiêu chuẩn kỹ thuật nghiêm ngặt:
* **Tính lũy đẳng tuyệt đối (Idempotency)**: Mọi tác vụ xử lý khi được chạy lại nhiều lần với cùng một tập dữ liệu đầu vào (do sự cố mạng hoặc kích hoạt thủ công) bắt buộc phải cho ra cùng một kết quả duy nhất tại tầng Gold. Tuyệt đối không sinh ra bản ghi trùng lặp hoặc làm sai lệch số liệu doanh thu.
* **Tối ưu hóa ngân sách tài nguyên (Resource Constraint Tolerance)**: Toàn bộ hệ thống phải vận hành ổn định trên máy trạm cá nhân hoặc máy chủ ảo có dung lượng **RAM 16 GB**, trong đó hạn mức cấp phát cho Docker được kiểm soát nghiêm ngặt dưới ngưỡng **12 GB RAM**.
* **Bảo toàn dấu vết kiểm toán (Audit Trail)**: Dữ liệu thô tại Bronze Zone không bao giờ bị ghi đè hay xóa bỏ (Immutable Storage). Mọi bản ghi lỗi tại vùng Quarantine đều phải lưu vết thời điểm phát hiện, nguyên nhân vi phạm và định danh người phê duyệt.
* **Khả năng mở rộng (Scalability)**: Kiến trúc phân tầng Medallion cho phép thay thế MinIO bằng AWS S3 / Google Cloud Storage, hoặc thay thế Spark Standalone bằng cụm Dataproc / EMR phân tán trong tương lai mà không phải viết lại logic nghiệp vụ cốt lõi.

---

## 2.2. Khảo sát chi tiết 5 nguồn dữ liệu đầu vào và các bài toán nghiệp vụ

### 2.2.1. Nguồn cơ sở dữ liệu bán lẻ POS (Microsoft SQL Server)

Cơ sở dữ liệu bán lẻ tại điểm bán Microsoft SQL Server quản lý 16 bảng dữ liệu chuẩn 3NF, phân chia thành 4 phân hệ chức năng:

```mermaid
erDiagram
    STORE ||--o{ EMPLOYEES : "trực thuộc"
    STORE ||--o{ CASHIER_SHIFT : "tổ chức ca"
    STORE ||--o{ INVENTORY : "lưu trữ"
    EMPLOYEES ||--o{ CASHIER_SHIFT : "trực ca"
    EMPLOYEES ||--o{ ORDERS : "lập đơn"
    CUSTOMERS ||--o{ ORDERS : "mua hàng"
    CUSTOMERS ||--o{ LOYALTY_POINT_HISTORY : "tích điểm"
    ORDERS ||--o{ ORDER_DETAIL : "chứa dòng hàng"
    ORDERS ||--o{ ORDER_PAYMENT : "thanh toán"
    CATEGORY ||--o{ PRODUCT : "phân loại"
    SUPPLIER ||--o{ PRODUCT : "cung ứng"
    PRODUCT ||--o{ PRODUCT_BARCODE : "mã vạch"
    PRODUCT ||--o{ PRICE_BOOK : "niêm yết giá"
    PRODUCT ||--o{ INVENTORY : "tồn quầy"
    PRODUCT ||--o{ ORDER_DETAIL : "bán lẻ"
    PAYMENT_METHOD ||--o{ ORDER_PAYMENT : "phương thức"
    VOUCHER ||--o{ ORDERS : "khuyến mại"
```

#### Hình 2.3: Sơ đồ quan hệ thực thể (ERD) 16 bảng nguồn cơ sở dữ liệu bán lẻ POS

1. **Phân hệ Cửa hàng & Nhân sự**: Quản lý chi nhánh (`Store`), hồ sơ nhân viên (`Employees`) và phiên giao dịch ca làm việc bàn giao tiền mặt (`CashierShift`).
2. **Phân hệ Sản phẩm & Tồn kho**: Quản lý ngành hàng (`Category`), nhà cung cấp (`Supplier`), thông tin sản phẩm (`Product`), đa mã vạch quét quang học (`ProductBarcode`), bảng giá theo vùng (`PriceBook`) và số lượng tồn quầy thực tế (`Inventory`).
3. **Phân hệ Khách hàng & Ưu đãi**: Quản lý hồ sơ thành viên (`Customers`), nhật ký biến động điểm tích lũy (`LoyaltyPointHistory`) và danh mục phiếu giảm giá (`Voucher`).
4. **Phân hệ Bán lẻ & Thanh toán**: Lưu trữ chứng từ hóa đơn gốc (`Orders`), chi tiết từng dòng mặt hàng bán ra (`OrderDetail`), danh mục phương thức thanh toán (`PaymentMethod`) và chi tiết phân rã phương thức thanh toán đa kênh (`OrderPayment`).

---

### 2.2.2. Nguồn chứng từ kho vận và quản trị mua hàng (Excel và CSV)
* **Chứng từ Phiếu nhập kho (Good Receipt Note - GRN)**: Lưu trữ dạng sổ bảng tính Excel gồm hai trang tính liên kết logic: *Tiêu đề phiếu nhập* (mã chứng từ, ngày lập, nhà cung cấp, kho tiếp nhận) và *Dòng chi tiết phiếu nhập* (mã sản phẩm, số lượng đặt hàng, số lượng nhà cung cấp thực giao, số lượng kiểm đếm nghiệm thu đạt chuẩn, số lượng từ chối trả lại do cận hạn/hỏng vỡ, đơn giá nhập). Quy tắc cân đối bắt buộc:
  $$\text{Số lượng thực giao} = \text{Số lượng nghiệm thu} + \text{Số lượng từ chối}$$
* **Tệp bảng tính kiểm kê kho định kỳ (Physical Inventory Audit)**: Xuất định dạng CSV cuối mỗi chu kỳ kiểm toán, ghi nhận kết quả kiểm đếm vật lý độc lập tại các quầy kệ nhằm xác định số lượng chênh lệch hao hụt giữa sổ sách và thực tế.

---

### 2.2.3. Nguồn sự kiện thương mại điện tử bán cấu trúc (JSON Lines)
Dòng sự kiện phát sinh từ ứng dụng di động và website mua sắm trực tuyến được lưu trữ dưới dạng các tệp văn bản JSON Lines (`.jsonl`). Mỗi bản ghi đại diện cho một đối tượng đơn hàng trực tuyến hoàn chỉnh có cấu trúc lồng nhau phức tạp:
* Khối thông tin định danh: `order_event_id`, `timestamp`, `session_id`, `customer_id`.
* Mảng danh sách mặt hàng lồng nhau (`items` array): `item_id`, `product_id`, `qty`, `unit_price`, `item_discount`.
* Khối trạng thái giao vận: `shipping_partner`, `tracking_code`, `shipping_fee`, `delivery_status`.

---

### 2.2.4. Nguồn tệp đối soát cổng thanh toán số Fintech (MoMo, VNPay)
Các tổ chức trung gian thanh toán gửi bảng kê giao dịch định kỳ qua tệp CSV vào đầu ngày làm việc kế tiếp. Tệp đối soát chứa: mã giao dịch đối tác (`partner_trans_id`), mã đơn hàng nội bộ (`pos_order_ref`), số tiền khách hàng thanh toán thực tế, phí dịch vụ xử lý giao dịch bị khấu trừ, thời điểm hoàn tất và mã trạng thái giao dịch thành công. Đây là căn cứ độc lập duy nhất để kiểm toán dòng tiền số.

```
┌────────────────────────────────────────────────────────────────────────┐
│             CÁC NGUỒN DỮ LIỆU PHI QUAN HỆ VÀ ĐỐI SOÁT NGOÀI            │
├─────────────────────┬──────────────────────┬───────────────────────────┤
│  KHO VẬN (Excel)    │  TMĐT (JSON Lines)   │   FINTECH (CSV Sao Kê)    │
│  - Phiếu nhập GRN   │  - Nested Order JSON │   - VNPay Settlement CSV  │
│  - Audit Stock CSV  │  - User Clickstream  │   - MoMo Reconciliation   │
└─────────────────────┴──────────────────────┴───────────────────────────┘
```

#### Hình 2.4: Cấu trúc dữ liệu các nguồn phi quan hệ và tệp đối soát Fintech

---

### 2.2.5. Nguồn tỷ giá ngoại tệ thị trường (REST API)
Hệ thống tích hợp gọi định kỳ đến giao diện lập trình ứng dụng REST API của ngân hàng thương mại để lấy tỷ giá niêm yết chính thức trong ngày của các đồng ngoại tệ phổ biến (USD, EUR, JPY, CNY). Dữ liệu này đóng vai trò căn cứ tham chiếu độc lập để kiểm toán tính trung thực của tỷ giá quy đổi mà nhân viên thu ngân áp dụng cho khách nước ngoài tại quầy.

---

### 2.2.6. Đặc tả 4 bài toán nghiệp vụ trọng tâm
1. **Hạch toán thanh toán đa phương thức chia tách (Split-tender)**: Phân rã một hóa đơn thành hai chiều phân tích: đo lường doanh thu thuần theo dòng sản phẩm (`OrderDetail`) và phân bổ chính xác nguồn tiền thu được theo từng kênh tài chính (`OrderPayment`).
2. **Kiểm toán chênh lệch két tiền mặt và gian lận tỷ giá**: Đối chiếu số tiền kiểm đếm thực tế của thu ngân khi đóng ca với số tiền hệ thống tính toán, đồng thời so sánh tỷ giá thu ngân áp dụng với tỷ giá ngân hàng công bố; gắn cờ gian lận nếu mức sai lệch vượt quá ngưỡng dung sai cho phép ($> 2\%$).
3. **Quản trị tồn kho, hao hụt và chỉ số SLA nhà cung cấp**: Đo lường tỷ lệ hoàn thành đơn hàng, tỷ lệ nghiệm thu đạt chuẩn và tỷ lệ từ chối hàng lỗi của từng nhà cung cấp; theo dõi giá trị hao hụt hàng hóa qua các kỳ kiểm kê định kỳ.
4. **Đối soát chênh lệch dòng tiền giữa POS và cổng thanh toán**: Tự động phát hiện các đơn hàng treo (khách bị trừ tiền nhưng POS không in hóa đơn), đơn hàng xuất khống (thu ngân hoàn tất trên POS nhưng tiền chưa vào tài khoản đối tác) hoặc sai lệch giá trị thanh toán.

---

## 2.3. Thiết kế kiến trúc tổng thể và ngân sách tài nguyên

### 2.3.1. Sơ đồ kiến trúc tổng thể hệ thống (Architecture Blueprint)

Hệ thống TC MART Data Lakehouse được đóng gói và vận hành hoàn chỉnh trong môi trường container hóa với Docker Compose:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              DOCKER COMPOSE NETWORK                                    │
│                                                                                        │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐  │
│  │ 1. TẦNG NGUỒN (SOURCES LAYER)                                                    │  │
│  │    [SQL Server POS 16 Bảng]  [MinIO Raw Bucket (Parquet/JSONL/Excel/CSV)]        │  │
│  └──────────────────────────────────────────┬───────────────────────────────────────┘  │
│                                             │ JDBC / S3A Storage Connector             │
│                                             ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐  │
│  │ 2. TẦNG XỬ LÝ & KIỂM SOÁT (PROCESSING & SILVER LAYER)                            │  │
│  │    [Apache Spark Batch (PySpark)] ◄──► [Soda Core DQ Rules Engine]               │  │
│  │                     │                                                            │  │
│  │                     ▼ (Bản ghi lỗi)                                              │  │
│  │    [Quarantine Store (JSONL)] ◄──► [Java 17 Spring Boot Data Steward UI]         │  │
│  └──────────────────────────────────────────┬───────────────────────────────────────┘  │
│                                             │ ClickHouse Native / HTTP Protocol        │
│                                             ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐  │
│  │ 3. TẦNG KHO DỮ LIỆU & PHỤC VỤ (GOLD OLAP & SERVING LAYER)                        │  │
│  │    [ClickHouse MergeTree Engine] (Galaxy Schema: 5 Facts & 7 Dims SCD2)          │  │
│  │                     │                                                            │  │
│  │                     ▼ SQLAlchemy Driver                                          │  │
│  │    [Apache Superset BI Dashboards] (Trực quan hóa chỉ số bán lẻ)                │  │
│  └──────────────────────────────────────────────────────────────────────────────────┘  │
│                                             ▲                                          │
│  ┌──────────────────────────────────────────┴───────────────────────────────────────┐  │
│  │ 4. TẦNG ĐIỀU PHỐI (ORCHESTRATION LAYER)                                          │  │
│  │    [Apache Airflow Scheduler & Webserver] (Điều phối DAGs có cơ chế Pipeline Lock│  │
│  └──────────────────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

#### Hình 2.5: Sơ đồ kiến trúc tổng thể hệ sinh thái đa nguồn TC MART Data Lakehouse

---

### 2.3.2. Thiết kế vùng cách ly dữ liệu lỗi (Quarantine Zone) & Vòng đời bản ghi

#### a) Danh mục quy tắc kiểm soát chất lượng dữ liệu
Khi dữ liệu được trích xuất từ Bronze, bộ lọc PySpark áp dụng bộ quy tắc Soda Core. Các bản ghi vi phạm được bóc tách kèm siêu dữ liệu và đưa vào vùng cách ly:

#### Bảng 2.5: Danh mục mã lỗi và chính sách xử lý tại vùng cách ly Quarantine Zone
| Mã lỗi chuẩn | Tên lỗi nghiệp vụ | Mô tả nguyên nhân vi phạm | Chính sách phân luồng và xử lý |
| :--- | :--- | :--- | :--- |
| `ERR_SCHEMA_INVALID` | Vi phạm lược đồ | Bản ghi thiếu các cột bắt buộc hoặc sai kiểu dữ liệu | Đẩy vào cách ly, kiểm tra tệp nguồn |
| `ERR_NULL_KEY` | Thiếu khóa định danh | Khóa nghiệp vụ (`order_id`, `product_id`) rỗng | Đẩy vào cách ly, chờ bổ sung định danh |
| `ERR_INVALID_RANGE` | Giá trị ngoài khoảng | Số lượng bán, đơn giá hoặc giá trị thanh toán mang số âm | Đẩy vào cách ly, chuyển kiểm toán xác minh |
| `ERR_FK_ORPHAN` | Khóa ngoại mồ côi | Khóa tham chiếu không tồn tại trong bảng danh mục cha | Đẩy vào cách ly, chờ nạp bổ sung danh mục |
| `ERR_RECON_MISMATCH` | Lệch tiền đối soát | Tiền hóa đơn POS lệch so với sao kê cổng ví điện tử | Đẩy vào cách ly, chờ biên bản đối soát |
| `ERR_FX_ANOMALY` | Lệch tỷ giá bất thường | Tỷ giá thu ngân áp dụng lệch $> 2\%$ so với ngân hàng | Đẩy vào cảnh báo gian lận kiểm toán |

#### b) Máy trạng thái vòng đời bản ghi cách ly (Quarantine Lifecycle State Machine)
Khác với các hệ thống truyền thống chỉ có trạng thái đóng/mở đơn giản, `QuarantineStore` của đề tài thiết lập máy trạng thái 5 nấc hoàn chỉnh nhằm đáp ứng các tình huống nghiệp vụ thực tế:

```mermaid
stateDiagram-v2
    [*] --> PENDING: Phát hiện lỗi khi chạy DQ tầng Silver
    
    PENDING --> APPROVED: Data Steward duyệt trên UI (Gán cờ Ignore Rule)
    PENDING --> REJECTED: Data Steward từ chối (Dữ liệu rác không thể sửa)
    PENDING --> OUTDATED: Hệ thống phát hiện nguồn đã phát sinh bản ghi mới
    PENDING --> EXPIRED: Tồn tại quá thời hạn (30 ngày không ai xử lý)
    
    APPROVED --> RE_ENQUEUE: Đẩy vào hàng đợi nạp lại
    RE_ENQUEUE --> [*]: PySpark đọc lại, bỏ qua rule vi phạm và nạp vào Silver
    REJECTED --> [*]: Lưu trữ lịch sử kiểm toán vĩnh viễn
    OUTDATED --> [*]: Hủy bỏ không xử lý tiếp
    EXPIRED --> [*]: Chuyển vào kho lưu trữ nguội (Cold Archive)
```

#### Hình 2.6: Sơ đồ máy trạng thái vòng đời bản ghi cách ly lỗi (Quarantine State Machine)

* **Cơ chế bỏ qua lỗi (`Ignore Rule`)**: Cho phép Data Steward phê duyệt các tình huống ngoại lệ hợp lệ của doanh nghiệp (ví dụ: khách đặt hàng hộ nên 1 tài khoản có 2 SĐT khác nhau). Khi đó bản ghi được gắn nhãn `APPROVED` kèm danh sách rule được miễn trừ để lần chạy sau hệ thống tự động cho qua.
* **Cơ chế lỗi thời (`OUTDATED`)**: Nếu hôm qua bản ghi bị lỗi nằm trong Quarantine, nhưng hôm nay nhân viên cửa hàng đã sửa trực tiếp trên SQL Server nguồn sinh ra bản ghi mới, hệ thống tự động nhận diện và chuyển bản ghi cũ trong Quarantine sang `OUTDATED`, tránh xử lý đè dữ liệu.
* **Cơ chế hết hạn (`EXPIRED`)**: Bản ghi cách ly quá 30 ngày không được xử lý sẽ tự động hết hạn, tránh việc duyệt nhầm các dữ liệu quá cũ làm sai lệch báo cáo tài chính hiện tại.

---

### 2.3.3. Bảng phân bổ hạn mức tài nguyên bộ nhớ cho máy trạm 16GB RAM

Hệ thống được thiết lập vận hành tối ưu trong môi trường Docker với tổng hạn mức RAM thực tế được kiểm soát chặt chẽ:

#### Bảng 2.6: Bảng phân bổ hạn mức tài nguyên bộ nhớ Docker Containers
| Tên dịch vụ Docker | Vai trò chức năng trong kiến trúc | Hạn mức RAM tối đa (`mem_limit`) | Mức RAM cam kết (`mem_reservation`) | Ghi chú vận hành và tối ưu hóa |
| :--- | :--- | :--- | :--- | :--- |
| `mssql-source` | Cơ sở dữ liệu nguồn bán lẻ POS (16 bảng) | 1.5 GB | 1.0 GB | Cấu hình giới hạn bộ nhớ đệm Buffer Pool |
| `minio` | Kho lưu trữ thô và sạch đối tượng S3 | 512 MB | 256 MB | Lưu trữ dữ liệu dạng tệp nhị phân trên ổ đĩa |
| `clickhouse` | Cơ sở dữ liệu phân tích cột Gold Zone | 1.5 GB | 1.0 GB | Giới hạn bộ nhớ truy vấn và luồng xử lý nền |
| `airflow` | Bộ điều phối luồng dữ liệu & Spark Batch | 2.5 GB | 1.5 GB | Thực thi PySpark dưới dạng local process |
| `steward-app` | Cổng web Java Spring Boot quản trị dữ liệu | 512 MB | 256 MB | Tối ưu hóa bộ nhớ JVM (`-Xmx384m`) |
| `superset` | Nền tảng trực quan hóa báo cáo BI | 768 MB | 512 MB | Kết nối trực tiếp ClickHouse, tắt cache nặng |
| **Tổng cộng các dịch vụ** | **Toàn bộ hệ thống hoàn chỉnh** | **7.28 GB** | **4.52 GB** | **Nằm an toàn trong trần 12.0 GB RAM Docker** |

---

## 2.4. Thiết kế mô hình dữ liệu đa chiều tầng Gold (Galaxy Schema)

Tầng Gold trên ClickHouse được tổ chức theo cấu trúc Star/Galaxy Schema bám sát phương pháp luận Kimball:

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_SALES : "theo ngày"
    DIM_STORE ||--o{ FACT_SALES : "tại cửa hàng"
    DIM_PRODUCT ||--o{ FACT_SALES : "mặt hàng"
    DIM_CUSTOMER ||--o{ FACT_SALES : "khách hàng"
    DIM_EMPLOYEE ||--o{ FACT_SALES : "nhân viên bán"
    DIM_VOUCHER ||--o{ FACT_SALES : "áp dụng ưu đãi"

    DIM_DATE ||--o{ FACT_PAYMENT : "theo ngày"
    DIM_STORE ||--o{ FACT_PAYMENT : "tại cửa hàng"
    DIM_CUSTOMER ||--o{ FACT_PAYMENT : "khách trả tiền"
    DIM_PAYMENT_METHOD ||--o{ FACT_PAYMENT : "kênh thanh toán"

    DIM_DATE ||--o{ FACT_CASHIER_SHIFT : "ngày làm việc"
    DIM_STORE ||--o{ FACT_CASHIER_SHIFT : "tại cửa hàng"
    DIM_EMPLOYEE ||--o{ FACT_CASHIER_SHIFT : "thu ngân trực"

    DIM_DATE ||--o{ FACT_INVENTORY : "ảnh chụp ngày"
    DIM_STORE ||--o{ FACT_INVENTORY : "tại kho/quầy"
    DIM_PRODUCT ||--o{ FACT_INVENTORY : "sản phẩm tồn"
```

#### Hình 2.7: Sơ đồ quan hệ thực thể mô hình dữ liệu đa chiều Galaxy Schema tầng Gold

### 2.4.1. Đặc tả 7 bảng chiều (Dimensions) hỗ trợ SCD Type 2

Mọi bảng chiều áp dụng SCD Type 2 đều tuân thủ cấu trúc chuẩn: khóa thay thế nhân tạo (`_sk`), khóa nghiệp vụ (`_code`), các thuộc tính mô tả, `effective_from`, `effective_to`, cờ `is_current` và mã băm dòng `row_hash` (MD5/SHA256) phục vụ so sánh phát hiện biến động tự động.

#### Bảng 2.7: Đặc tả chi tiết 7 bảng chiều trong mô hình dữ liệu đa chiều
| Tên bảng chiều | Khóa thay thế | Khóa nghiệp vụ | Các thuộc tính mô tả chính | Cơ chế quản trị lịch sử |
| :--- | :--- | :--- | :--- | :--- |
| `DIM_DATE` | `date_key` | `date_actual` | Ngày, tháng, năm, quý, thứ, cờ cuối tuần, cờ ngày lễ | Chiều tĩnh (Static Dim), tạo lập sẵn |
| `DIM_STORE` | `store_sk` | `store_code` | Tên cửa hàng, địa chỉ, quận huyện, diện tích sàn $m^2$ | SCD Type 2 (Lưu vết thay đổi mặt bằng, quản lý) |
| `DIM_PRODUCT` | `product_sk` | `product_code` | Tên sản phẩm, barcode, ngành hàng, quy cách bao bì | SCD Type 2 (Lưu vết thay đổi phân loại, quy cách) |
| `DIM_CUSTOMER` | `customer_sk` | `customer_code` | Họ tên, SĐT chuẩn hóa, ngày đăng ký, hạng thẻ thành viên | SCD Type 2 (Lưu vết lịch sử thăng hạng thẻ) |
| `DIM_EMPLOYEE` | `employee_sk` | `employee_code` | Họ tên nhân viên, chức danh công việc, cửa hàng trực thuộc | SCD Type 2 (Lưu vết lịch sử điều chuyển chi nhánh) |
| `DIM_PAYMENT_METHOD` | `payment_method_sk`| `payment_code` | Tên hình thức, nhóm phương thức (tiền mặt, thẻ, ví) | SCD Type 1 (Cập nhật ghi đè mô tả) |
| `DIM_VOUCHER` | `voucher_sk` | `voucher_code` | Tên chương trình ưu đãi, hình thức giảm giá, giá trị giảm | SCD Type 1 (Cập nhật thông tin khuyến mại) |

---

### 2.4.2. Đặc tả 5 bảng sự kiện (Facts) và bảng hợp nhất Customer 360

#### Bảng 2.8: Đặc tả chi tiết 5 bảng sự kiện (Fact Tables)
| Tên bảng sự kiện | Mức độ hạt (Grain) | Danh sách khóa ngoại liên kết | Các chỉ số đo lường số lượng (Measures) | Loại chỉ số |
| :--- | :--- | :--- | :--- | :--- |
| `FACT_SALES` | Từng dòng mặt hàng trên hóa đơn bán lẻ | `date_key`, `store_sk`, `product_sk`, `customer_sk`, `employee_sk`, `voucher_sk` | Số lượng bán, đơn giá, doanh thu gộp, tiền giảm giá dòng, tiền giảm giá đơn, doanh thu thuần | Cộng dồn hoàn toàn (Fully Additive) |
| `FACT_PAYMENT` | Từng lượt thanh toán chi tiết trên hóa đơn | `date_key`, `store_sk`, `customer_sk`, `payment_method_sk` | Số tiền thanh toán thực tế, tỷ giá giao dịch, số tiền quy đổi VND | Cộng dồn hoàn toàn (Fully Additive) |
| `FACT_INVENTORY` | Ảnh chụp một sản phẩm tại một cửa hàng theo ngày | `date_key`, `store_sk`, `product_sk` | Tồn đầu kỳ, số lượng nhập, số lượng xuất bán, số lượng hao hụt kiểm kê, tồn cuối kỳ | Bán cộng dồn (Semi-Additive) |
| `FACT_CASHIER_SHIFT` | Một phiên ca làm việc của nhân viên thu ngân | `date_key`, `store_sk`, `employee_sk` | Tiền mặt đầu ca, doanh thu tiền mặt, hoàn tiền mặt, tiền mặt hệ thống, tiền mặt thực tế, tiền lệch ca | Cộng dồn hoàn toàn (Fully Additive) |
| `DIM_MARKET` | Tỷ giá và thời tiết theo khu vực theo ngày | `date_key`, `region_code` | Tỷ giá mua tiền mặt, tỷ giá bán tiền mặt, nhiệt độ, lượng mưa | Chiều biến thiên thị trường |

* **Bảng hợp nhất chân dung khách hàng đa kênh (`CUSTOMER_360`)**:
  Được xây dựng bằng cách hợp nhất lịch sử đơn hàng tại quầy POS và sự kiện mua sắm trực tuyến TMĐT. Bảng sử dụng `customer_sk` làm khóa chính, tổng hợp các chỉ số: tổng chi tiêu tích lũy trọn đời (CLV), tổng số đơn hàng thành công, giá trị đơn hàng trung bình (AOV), ngành hàng mua nhiều nhất, tỷ lệ mua hàng tại quầy vs mua online, và phân nhóm trạng thái khách hàng (Active, At-Risk, Inactive).

---

## 2.5. Thiết kế luồng xử lý dữ liệu và kịch bản tuần tự (Sequence Diagrams)

Nhằm đảm bảo tính chính xác và an toàn tuyệt đối khi vận hành đường ống dữ liệu, hệ thống mô hình hóa chi tiết hai kịch bản tuần tự trọng yếu:

### 2.5.1. Sơ đồ tuần tự Pipeline nạp dữ liệu Idempotent hàng ngày

```mermaid
sequenceDiagram
    autonumber
    actor Scheduler as Airflow Scheduler
    participant Lock as Shared Pipeline Lock
    participant Extractor as Extractor Job
    participant MinIO as MinIO Bronze Zone
    participant Spark as Spark Cleansing & DQ Engine
    participant QStore as Quarantine Store
    participant ClickHouse as ClickHouse Gold Layer

    Scheduler->>Lock: Yêu cầu chiếm dụng khóa độc quyền (/tmp/tcmart_pos_pipeline.lock)
    alt Khóa đang bị tiến trình khác chiếm dụng
        Lock-->>Scheduler: Ném ngoại lệ BlockingIOError
        Scheduler-->>Scheduler: Đưa tác vụ vào hàng đợi Retry sau 5 phút
    else Chiếm khóa thành công
        Lock-->>Scheduler: Cấp quyền thực thi
        Scheduler->>Extractor: Kích hoạt ExtractPosIncremental.py (--run-date)
        Extractor->>MinIO: Ghi nhận dữ liệu thô CDC dạng Parquet
        MinIO-->>Extractor: Xác nhận lưu trữ an toàn

        Scheduler->>Spark: Kích hoạt CleanseAndValidateData.py
        Spark->>MinIO: Đọc dữ liệu thô Parquet
        Spark->>Spark: Kiểm tra quy tắc Soda Core DQ

        alt Bản ghi vi phạm quy tắc DQ
            Spark->>QStore: Phân luồng ghi nhận bản ghi lỗi (kèm mã lỗi)
        else Bản ghi đạt chuẩn
            Spark->>MinIO: Ghi nhận dữ liệu sạch vào Silver Zone
        end

        Scheduler->>Spark: Kích hoạt BuildDimensions.py & BuildFactSales.py
        Spark->>ClickHouse: Tạo bảng tạm staging_fact_sales và nạp dữ liệu
        Spark->>ClickHouse: Thực thi xóa phân vùng trùng lặp (DROP PARTITION run_date)
        Spark->>ClickHouse: Hoán đổi dữ liệu từ staging sang bảng chính fact_sales
        ClickHouse-->>Spark: Xác nhận nạp dữ liệu lũy đẳng thành công

        Scheduler->>Lock: Giải phóng khóa tiến trình
        Lock-->>Scheduler: Khóa khả dụng cho chu kỳ tiếp theo
    end
```

#### Hình 2.8: Sơ đồ tuần tự quy trình nạp dữ liệu tăng trưởng Idempotent có khóa an toàn

---

### 2.5.2. Sơ đồ tuần tự quy trình đối soát chéo liên nguồn và kiểm toán tài chính

```mermaid
sequenceDiagram
    autonumber
    actor AuditService as PySpark Audit Engine
    participant POS_Store as Silver POS OrderPayment
    participant Fintech_Store as Silver Fintech Settlement
    participant Gold_Fact as ClickHouse Fact Payment
    participant Alert as Notification / Audit Log

    AuditService->>POS_Store: Đọc danh sách thanh toán ví điện tử theo ngày
    AuditService->>Fintech_Store: Đọc tệp sao kê giao dịch từ đối tác MoMo / VNPay
    AuditService->>AuditService: Thực hiện Full Outer Join theo [pos_order_ref == partner_trans_id]

    alt Khớp mã và khớp đúng số tiền thanh toán
        AuditService->>Gold_Fact: Nạp bản ghi với trạng thái RECON_MATCHED
    else Giao dịch treo (Fintech có tiền, POS không có đơn)
        AuditService->>Gold_Fact: Nạp bản ghi với trạng thái ERR_UNMATCHED_FINTECH
        AuditService->>Alert: Bắn cảnh báo đơn hàng treo cần hoàn tiền
    else Giao dịch xuất khống (POS có đơn, Fintech không có tiền)
        AuditService->>Gold_Fact: Nạp bản ghi với trạng thái ERR_UNMATCHED_POS
        AuditService->>Alert: Bắn cảnh báo thất thoát tiền hàng tại quầy
    else Lệch số tiền thanh toán
        AuditService->>Gold_Fact: Nạp bản ghi với trạng thái ERR_AMOUNT_MISMATCH
        AuditService->>Alert: Gắn cờ chênh lệch tài chính gửi Kế toán
    end
```

#### Hình 2.9: Sơ đồ tuần tự quy trình đối soát chéo liên nguồn POS và Fintech

---

## Tóm tắt chương 2

Chương 2 đã hoàn thành toàn diện công tác phân tích nghiệp vụ và thiết kế kiến trúc hệ thống cho đề tài **TC MART Data Lakehouse** bám sát các tiêu chuẩn kỹ thuật phần mềm và kỹ thuật dữ liệu doanh nghiệp:
1. **Phân tích yêu cầu và phân quyền**: Khảo sát hiện trạng, phân tích 4 vai trò người dùng (Data Engineer, Data Steward, Auditor, Analyst), xây dựng sơ đồ phân cấp chức năng (BFD) 5 nhánh, sơ đồ Use Case tổng quát và 4 bảng kịch bản đặc tả nghiệp vụ chi tiết.
2. **Khảo sát dữ liệu đa nguồn**: Định nghĩa chi tiết cấu trúc 5 luồng dữ liệu (SQL Server 16 bảng, GRN Excel kho vận, JSONL TMĐT, CSV đối soát Fintech, REST API tỷ giá) và giải quyết 4 bài toán kinh doanh then chốt (Split-tender, Cash Variance, SLA kho, Đối soát chéo).
3. **Thiết kế kiến trúc và kiểm soát lỗi**: Thiết lập kiến trúc tổng thể Medallion 3 tầng tích hợp Vùng cách ly dữ liệu lỗi Quarantine Zone với máy trạng thái 5 nấc hoàn chỉnh, có sự tham gia tương tác của ứng dụng web Java Spring Boot Data Steward; thiết lập ngân sách tài nguyên bộ nhớ tối ưu cho máy trạm 16GB RAM với hạn mức an toàn 7.28 GB RAM Docker.
4. **Mô hình hóa dữ liệu đa chiều tầng Gold**: Thiết kế hoàn chỉnh lược đồ Galaxy Schema trên ClickHouse gồm 7 bảng chiều quản trị lịch sử biến động SCD Type 2, 5 bảng sự kiện phản ánh đầy đủ các quy trình kinh doanh và bảng hợp nhất chân dung khách hàng Customer 360.
5. **Mô hình hóa kịch bản tuần tự**: Xây dựng 2 sơ đồ Sequence Diagram mô tả chính xác cơ chế khóa tiến trình lũy đẳng (Idempotent Pipeline Lock) và giải thuật đối soát chéo liên nguồn.

Toàn bộ các thiết kế kiến trúc, mô hình dữ liệu và giải thuật trong Chương 2 là kim chỉ nam trực tiếp để triển khai mã nguồn và thiết lập các đường ống dữ liệu tại Chương 3.
