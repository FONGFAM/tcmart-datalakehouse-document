# CHƯƠNG 2: PHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ HỆ THỐNG

---

## 2.1. Phân tích yêu cầu chức năng và phân quyền hệ thống

### 2.1.1. Khảo sát hiện trạng và xác định bài toán

#### a) Hiện trạng vận hành dữ liệu bán lẻ
Tại chuỗi siêu thị TC MART, dữ liệu tác nghiệp phát sinh liên tục từ nhiều kênh phân tán: hệ thống máy bán hàng POS tại điểm bán, chứng từ giao nhận kho vận, ứng dụng thương mại điện tử, tệp sao kê từ các cổng thanh toán số (VNPay, MoMo) và tỷ giá ngoại tệ ngân hàng. Khảo sát thực tế chỉ ra bốn nút thắt kỹ thuật lớn:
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
4. **Nhà phân tích kinh doanh và Ban lãnh đạo (Business Analyst / Executive)**: Khai thác các bảng thông tin phân tích trực quan (Dashboards) trên Apache Superset, theo dõi các chỉ số KPI: doanh thu trên mỗi mét vuông sàn bán lẻ, tốc độ luân chuyển hàng tồn kho, tỷ lệ hao hụt và phân khúc chân dung khách hàng 360 độ.
5. **Tác nhân tự động hóa (System Orchestrator - Apache Airflow & Soda Core)**: Tác nhân nền tảng tự động kích hoạt các đường ống dữ liệu, trích xuất dữ liệu thô, thực thi bộ kiểm tra chất lượng dữ liệu và kích hoạt cơ chế Staging Table Swap sang ClickHouse.

```mermaid
flowchart TD
    subgraph SecurityFramework ["MÔ HÌNH PHÂN QUYỀN 4 TẦNG (RBAC & DATA SCOPE)"]
        L1["Tầng 1: Xác thực Danh tính (Authentication)\nKiểm tra mã định danh và phiên làm việc hợp lệ"]
        L2["Tầng 2: Phân định Phạm vi Dữ liệu (Data Scope)\nKiểm tra quyền truy cập theo chi nhánh hoặc phân hệ"]
        L3["Tầng 3: Kiểm soát Vai trò Chức năng (Role Privileges)\nRBAC: Data Engineer, Data Steward, Auditor, Analyst"]
        L4["Tầng 4: Ràng buộc Trạng thái Dữ liệu (State Integrity)\nChỉ cho phép sửa/duyệt khi bản ghi ở trạng thái PENDING"]
        
        L1 --> L2 --> L3 --> L4
    end
```

#### Hình 2.1: Sơ đồ kiểm soát phân quyền hệ thống 4 tầng

---

### 2.1.3. Sơ đồ phân cấp chức năng (BFD - Business Function Diagram)

Toàn bộ hệ thống TC MART Data Lakehouse được phân rã thành năm khối chức năng nghiệp vụ trọng tâm:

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

#### Hình 2.2: Sơ đồ phân cấp chức năng (BFD) của hệ thống TC MART Data Lakehouse

---

### 2.1.4. Sơ đồ Use Case tổng quát và các sơ đồ phân hệ chi tiết

#### a) Sơ đồ Use Case tổng quát

```mermaid
flowchart LR
    subgraph Actors ["Tác nhân (Actors)"]
        DE((Data Engineer))
        DS((Data Steward))
        AUD((Auditor / Accountant))
        BA((Business Analyst))
        SYS((Airflow Scheduler))
    end

    subgraph CoreUC ["Hệ Thống Chức Năng Cốt Lõi"]
        UC_PIPE(["Quản lý & Giám sát Pipelines"])
        UC_RUN(["Kích hoạt luồng chạy tăng trưởng hàng ngày"])
        UC_DQ(["Tra cứu & Xử lý bản ghi cách ly lỗi"])
        UC_IGNORE(["Phê duyệt & Gán cờ bỏ qua rule vi phạm"])
        UC_CASH(["Kiểm toán lệch két tiền mặt ca thu ngân"])
        UC_RECON(["Đối soát chéo liên nguồn POS và Fintech"])
        UC_SLA(["Đánh giá chỉ số SLA kho vận nhà cung cấp"])
        UC_BI(["Khai thác Dashboard chỉ số kinh doanh"])
        UC_C360(["Truy vấn hợp nhất chân dung Customer 360"])
    end

    DE --> UC_PIPE
    SYS --> UC_RUN
    DS --> UC_DQ
    DS --> UC_IGNORE
    AUD --> UC_CASH
    AUD --> UC_RECON
    AUD --> UC_SLA
    BA --> UC_BI
    BA --> UC_C360
```

#### Hình 2.3: Sơ đồ Use Case tổng quát của hệ thống

---

#### b) Sơ đồ Use Case chi tiết: Phân hệ Ingestion & Vận hành dữ liệu

```mermaid
flowchart LR
    subgraph IngestionActors ["Tác nhân"]
        SYS((Airflow Scheduler))
        DE((Data Engineer))
    end

    subgraph IngestionUC ["Use Cases Phân Hệ Ingestion"]
        UC101(["Trích xuất SQL Server POS (16 bảng)"])
        UC102(["Thu thập chứng từ GRN kho vận"])
        UC103(["Ingest sự kiện TMĐT JSONL"])
        UC104(["Kéo sao kê đối soát Fintech"])
        UC105(["Gọi REST API tỷ giá ngoại tệ"])
        UC106(["Kiểm tra Checksum tệp nguồn"])
        UC107(["Ghi nhận Raw Parquet vào MinIO"])
        
        UC101 -.->|<<include>>| UC107
        UC102 -.->|<<include>>| UC106
        UC102 -.->|<<include>>| UC107
        UC103 -.->|<<include>>| UC107
        UC104 -.->|<<include>>| UC107
        UC105 -.->|<<include>>| UC107
    end

    SYS --> UC101
    SYS --> UC102
    SYS --> UC103
    SYS --> UC104
    SYS --> UC105
    DE --> UC106
```

#### Hình 2.4: Sơ đồ Use Case chi tiết: Phân hệ Ingestion & Vận hành dữ liệu

---

#### c) Sơ đồ Use Case chi tiết: Phân hệ Quản trị chất lượng & Cách ly lỗi (Data Steward)

```mermaid
flowchart LR
    subgraph StewardActors ["Tác nhân"]
        DS((Data Steward))
        SPARK((PySpark DQ Engine))
    end

    subgraph StewardUC ["Use Cases Phân Hệ Data Quality & Quarantine"]
        UC201(["Quét quy tắc Soda Core"])
        UC202(["Bóc tách bản ghi vi phạm sang Quarantine"])
        UC203(["Tra cứu & lọc bản ghi theo mã lỗi"])
        UC204(["Chỉnh sửa dữ liệu trực tiếp trên UI"])
        UC205(["Phê duyệt & Gán nhãn Ignore Rule"])
        UC206(["Từ chối & Đánh dấu bản ghi rác"])
        UC207(["Tự động chuyển OUTDATED khi nguồn có bản ghi mới"])
        UC208(["Tự động chuyển EXPIRED sau 30 ngày"])
        UC209(["Đẩy lại bản ghi vào hàng đợi nạp lại"])

        UC204 -.->|<<include>>| UC205
        UC205 -.->|<<include>>| UC209
    end

    SPARK --> UC201
    UC201 -.->|<<extend>>| UC202
    SPARK --> UC207
    SPARK --> UC208
    DS --> UC203
    DS --> UC204
    DS --> UC205
    DS --> UC206
```

#### Hình 2.5: Sơ đồ Use Case chi tiết: Phân hệ Quản trị chất lượng & Cách ly lỗi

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
    STORE ||--o{ EMPLOYEES : "thuoc_ve"
    STORE ||--o{ CASHIER_SHIFT : "to_chuc_ca"
    STORE ||--o{ INVENTORY : "chua_hang"
    EMPLOYEES ||--o{ CASHIER_SHIFT : "truc_ca"
    EMPLOYEES ||--o{ ORDERS : "lap_hoa_don"
    CUSTOMERS ||--o{ ORDERS : "mua_hang"
    CUSTOMERS ||--o{ LOYALTY_POINT_HISTORY : "tich_diem"
    ORDERS ||--o{ ORDER_DETAIL : "chua_dong_hang"
    ORDERS ||--o{ ORDER_PAYMENT : "thanh_toan"
    CATEGORY ||--o{ PRODUCT : "phan_loai"
    SUPPLIER ||--o{ PRODUCT : "cung_ung"
    PRODUCT ||--o{ PRODUCT_BARCODE : "co_ma_vach"
    PRODUCT ||--o{ PRICE_BOOK : "niem_yet_gia"
    PRODUCT ||--o{ INVENTORY : "ton_kho"
    PRODUCT ||--o{ ORDER_DETAIL : "ban_ra"
    PAYMENT_METHOD ||--o{ ORDER_PAYMENT : "ap_dung"
    VOUCHER ||--o{ ORDERS : "giam_gia"

    STORE {
        int store_id PK
        string store_code
        string store_name
        decimal floor_area_sqm
        string region
    }
    EMPLOYEES {
        int employee_id PK
        int store_id FK
        string employee_name
        string role_title
    }
    CASHIER_SHIFT {
        int shift_id PK
        int employee_id FK
        int store_id FK
        decimal cash_opening
        decimal cash_closing_actual
    }
    CUSTOMERS {
        int customer_id PK
        string customer_code
        string phone_number
        string loyalty_tier
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        int store_id FK
        int employee_id FK
        datetime order_date
        decimal total_amount
    }
    ORDER_DETAIL {
        int order_detail_id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
        decimal discount_amount
    }
    ORDER_PAYMENT {
        int payment_id PK
        int order_id FK
        int payment_method_id FK
        decimal payment_amount
        string currency_code
    }
    PRODUCT {
        int product_id PK
        int category_id FK
        int supplier_id FK
        string product_code
        string product_name
    }
    PRODUCT_BARCODE {
        int barcode_id PK
        int product_id FK
        string barcode
        boolean is_primary
    }
    PRICE_BOOK {
        int price_id PK
        int product_id FK
        int store_id FK
        decimal retail_price
    }
    INVENTORY {
        int inventory_id PK
        int product_id FK
        int store_id FK
        int quantity_on_hand
    }
    CATEGORY {
        int category_id PK
        string category_name
    }
    SUPPLIER {
        int supplier_id PK
        string supplier_name
    }
    PAYMENT_METHOD {
        int payment_method_id PK
        string method_name
    }
    VOUCHER {
        int voucher_id PK
        string voucher_code
        decimal discount_value
    }
    LOYALTY_POINT_HISTORY {
        int point_id PK
        int customer_id FK
        int points_changed
    }
```

#### Hình 2.6: Sơ đồ quan hệ thực thể (ERD) 16 bảng nguồn cơ sở dữ liệu bán lẻ POS

1. **Phân hệ Cửa hàng & Nhân sự**: Quản lý chi nhánh (`Store`), hồ sơ nhân viên (`Employees`) và phiên giao dịch ca làm việc bàn giao tiền mặt (`CashierShift`).
2. **Phân hệ Sản phẩm & Tồn kho**: Quản lý ngành hàng (`Category`), nhà cung cấp (`Supplier`), thông tin sản phẩm (`Product`), đa mã vạch quét quang học (`ProductBarcode`), bảng giá theo vùng (`PriceBook`) và số lượng tồn quầy thực tế (`Inventory`).
3. **Phân hệ Khách hàng & Ưu đãi**: Quản lý hồ sơ thành viên (`Customers`), nhật ký biến động điểm tích lũy (`LoyaltyPointHistory`) và danh mục phiếu giảm giá (`Voucher`).
4. **Phân hệ Bán lẻ & Thanh toán**: Lưu trữ chứng từ hóa đơn gốc (`Orders`), chi tiết từng dòng mặt hàng bán ra (`OrderDetail`), danh mục phương thức thanh toán (`PaymentMethod`) và chi tiết phân rã phương thức thanh toán đa kênh (`OrderPayment`).

---

### 2.2.2. Nguồn chứng từ kho vận, TMĐT và Fintech

Cấu trúc đối tượng của ba nguồn dữ liệu phi quan hệ và bán cấu trúc được chuẩn hóa như sau:

```mermaid
classDiagram
    class GoodsReceiptNote {
        +string grn_code
        +date receipt_date
        +int supplier_id
        +int warehouse_id
        +int ordered_qty
        +int delivered_qty
        +int accepted_qty
        +int rejected_qty
        +decimal unit_cost
        +validate_balance() bool
    }

    class EcommerceEvent {
        +string order_event_id
        +timestamp event_timestamp
        +string session_id
        +string customer_phone
        +string shipping_address
        +ItemDetail[] items
        +string payment_channel
        +decimal order_total
    }

    class FintechSettlement {
        +string partner_trans_id
        +string pos_order_ref
        +decimal settlement_amount
        +decimal gateway_fee
        +timestamp partner_clearing_time
        +string clearing_status
    }

    class ItemDetail {
        +int product_id
        +string item_name
        +int quantity
        +decimal unit_price
        +decimal discount_amount
    }

    EcommerceEvent *-- ItemDetail : "chua danh sach"
```

#### Hình 2.7: Cấu trúc dữ liệu các nguồn chứng từ kho vận, TMĐT và Fintech

* **Chứng từ Phiếu nhập kho (Good Receipt Note - GRN)**: Lưu trữ dạng sổ bảng tính Excel gồm hai trang tính liên kết logic: *Tiêu đề phiếu nhập* và *Dòng chi tiết phiếu nhập*. Quy tắc cân đối bắt buộc:
  $$\text{delivered\_qty} = \text{accepted\_qty} + \text{rejected\_qty}$$
* **Nguồn sự kiện TMĐT (JSON Lines)**: Chứa mảng lồng nhau (`items`), yêu cầu tiến trình PySpark phải bóc tách (flatten) trước khi nạp vào Silver Zone.
* **Sao kê Fintech**: Cung cấp mã giao dịch đối tác độc lập để kiểm toán dòng tiền số.

---

### 2.2.3. Đặc tả 4 bài toán nghiệp vụ trọng tâm
1. **Hạch toán thanh toán đa phương thức chia tách (Split-tender)**: Phân rã một hóa đơn thành hai chiều phân tích: đo lường doanh thu thuần theo dòng sản phẩm (`OrderDetail`) và phân bổ chính xác nguồn tiền thu được theo từng kênh tài chính (`OrderPayment`).
2. **Kiểm toán chênh lệch két tiền mặt và gian lận tỷ giá**: Đối chiếu số tiền kiểm đếm thực tế của thu ngân khi đóng ca với số tiền hệ thống tính toán, đồng thời so sánh tỷ giá thu ngân áp dụng với tỷ giá ngân hàng công bố; gắn cờ gian lận nếu mức sai lệch vượt quá ngưỡng dung sai cho phép ($> 2\%$).
3. **Quản trị tồn kho, hao hụt và chỉ số SLA nhà cung cấp**: Đo lường tỷ lệ hoàn thành đơn hàng, tỷ lệ nghiệm thu đạt chuẩn và tỷ lệ từ chối hàng lỗi của từng nhà cung cấp; theo dõi giá trị hao hụt hàng hóa qua các kỳ kiểm kê định kỳ.
4. **Đối soát chênh lệch dòng tiền giữa POS và cổng thanh toán**: Tự động phát hiện các đơn hàng treo (khách bị trừ tiền nhưng POS không in hóa đơn), đơn hàng xuất khống (thu ngân hoàn tất trên POS nhưng tiền chưa vào tài khoản đối tác) hoặc sai lệch giá trị thanh toán.

---

## 2.3. Thiết kế kiến trúc tổng thể và ngân sách tài nguyên

### 2.3.1. Sơ đồ kiến trúc tổng thể hệ thống (Architecture Blueprint)

```mermaid
flowchart TD
    subgraph Sourcing ["1. TẦNG NGUỒN DỮ LIỆU (SOURCING LAYER)"]
        S1["SQL Server POS\n(16 Bảng 3NF)"]
        S2["Kho Vận GRN\n(Excel / CSV)"]
        S3["Fintech Settlement\n(VNPay / MoMo CSV)"]
        S4["E-commerce Events\n(JSON Lines)"]
        S5["External Rates\n(REST API)"]
    end

    subgraph BronzeZone ["2. TẦNG DỮ LIỆU THÔ (BRONZE ZONE - MinIO S3)"]
        BZ["MinIO S3 Compatible Object Storage\n- raw/pos/ (Parquet)\n- raw/procurement/ (Excel/CSV)\n- raw/ecommerce/ (JSONL)\n- raw/fintech/ (CSV)\n- raw/rates/ (JSON)"]
    end

    subgraph SilverZone ["3. TẦNG XỬ LÝ & LÀM SẠCH (SILVER ZONE - PySpark & Quarantine)"]
        direction TB
        SPARK["Động Cơ Điện Toán Phân Tán Apache Spark"]
        DQ{"Soda Core DQ Gate\n(Kiểm tra 6 nhóm lỗi)"}
        SILVER_STORE["Silver Tables (Parquet / Iceberg)\n- Dữ liệu sạch đã khử trùng lặp\n- Chuẩn hóa SĐT, JSON Flattening\n- Tính mã băm dòng SCD Type 2"]
        QS[("Quarantine Store (JSONL)\n- ERR_SCHEMA_INVALID\n- ERR_NULL_KEY\n- ERR_INVALID_RANGE\n- ERR_RECON_MISMATCH")]
        STEWARD["Java 17 Spring Boot\nData Steward Web UI"]

        SPARK --> DQ
        DQ -- "Hợp lệ" --> SILVER_STORE
        DQ -- "Vi phạm" --> QS
        QS <--> STEWARD
        STEWARD -- "Duyệt & Bỏ qua rule" --> SPARK
    end

    subgraph GoldZone ["4. TẦNG KHO DỮ LIỆU ĐA CHIỀU (GOLD ZONE - ClickHouse OLAP)"]
        CH["ClickHouse MergeTree OLAP Engine\n- 7 Dimension Tables (SCD Type 2)\n- 5 Fact Tables (Sales, Cashier, Inventory, Payment, Market)\n- Bảng hợp nhất Customer 360"]
    end

    subgraph ServingZone ["5. TẦNG ĐIỀU PHỐI & PHỤC VỤ (ORCHESTRATION & BI)"]
        AIRFLOW["Apache Airflow Orchestration\n(Lập lịch DAGs có Shared Pipeline Lock)"]
        SUPERSET["Apache Superset BI Platform\n(Dashboards: $/m2 sàn, Cash Variance, Top SP)"]
    end

    Sourcing -->|JDBC / Ingestion| BronzeZone
    BronzeZone -->|S3A Connector| SPARK
    SILVER_STORE -->|Staging Table Swap| CH
    CH -->|SQLAlchemy| SUPERSET
    AIRFLOW -.->|Điều phối luồng| BronzeZone
    AIRFLOW -.->|Kích hoạt Batch Job| SPARK
    AIRFLOW -.->|Trigger Swap & Publish| CH
```

#### Hình 2.8: Sơ đồ kiến trúc tổng thể hệ sinh thái đa nguồn TC MART Data Lakehouse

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

#### Hình 2.9: Sơ đồ máy trạng thái vòng đời bản ghi cách ly lỗi (Quarantine State Machine)

---

### 2.3.3. Bảng phân bổ hạn mức tài nguyên bộ nhớ cho máy trạm 16GB RAM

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
    DIM_DATE ||--o{ FACT_SALES : "theo_ngay"
    DIM_STORE ||--o{ FACT_SALES : "tai_cua_hang"
    DIM_PRODUCT ||--o{ FACT_SALES : "mat_hang"
    DIM_CUSTOMER ||--o{ FACT_SALES : "khach_hang"
    DIM_EMPLOYEE ||--o{ FACT_SALES : "nhan_vien"
    DIM_VOUCHER ||--o{ FACT_SALES : "khuyen_mai"

    DIM_DATE ||--o{ FACT_PAYMENT : "theo_ngay"
    DIM_STORE ||--o{ FACT_PAYMENT : "tai_cua_hang"
    DIM_CUSTOMER ||--o{ FACT_PAYMENT : "khach_tra"
    DIM_PAYMENT_METHOD ||--o{ FACT_PAYMENT : "kenh_thanh_toan"

    DIM_DATE ||--o{ FACT_CASHIER_SHIFT : "ngay_lam_viec"
    DIM_STORE ||--o{ FACT_CASHIER_SHIFT : "tai_cua_hang"
    DIM_EMPLOYEE ||--o{ FACT_CASHIER_SHIFT : "thu_ngan"

    DIM_DATE ||--o{ FACT_INVENTORY : "anh_chup_ngay"
    DIM_STORE ||--o{ FACT_INVENTORY : "tai_kho"
    DIM_PRODUCT ||--o{ FACT_INVENTORY : "san_pham"

    DIM_DATE ||--o{ DIM_MARKET : "theo_ngay"

    DIM_CUSTOMER ||--|| CUSTOMER_360 : "hop_nhat_chan_dung"

    DIM_DATE {
        int date_key PK
        date date_actual
        int year
        int quarter
        int month
        int day_of_week
        boolean is_weekend
    }
    DIM_STORE {
        int store_sk PK
        string store_code
        string store_name
        decimal floor_area_sqm
        datetime effective_from
        datetime effective_to
        int is_current
        string row_hash
    }
    DIM_PRODUCT {
        int product_sk PK
        string product_code
        string barcode
        string category_name
        datetime effective_from
        datetime effective_to
        int is_current
        string row_hash
    }
    DIM_CUSTOMER {
        int customer_sk PK
        string customer_code
        string phone_number
        string loyalty_tier
        datetime effective_from
        datetime effective_to
        int is_current
        string row_hash
    }
    DIM_EMPLOYEE {
        int employee_sk PK
        string employee_code
        string employee_name
        datetime effective_from
        datetime effective_to
        int is_current
        string row_hash
    }
    DIM_PAYMENT_METHOD {
        int payment_method_sk PK
        string payment_method_code
        string method_name
    }
    DIM_VOUCHER {
        int voucher_sk PK
        string voucher_code
        decimal discount_value
    }
    FACT_SALES {
        bigint sales_key PK
        int date_key FK
        int store_sk FK
        int product_sk FK
        int customer_sk FK
        int employee_sk FK
        int voucher_sk FK
        int quantity
        decimal unit_price
        decimal gross_amount
        decimal discount_amount
        decimal net_amount
    }
    FACT_PAYMENT {
        bigint payment_key PK
        int date_key FK
        int store_sk FK
        int customer_sk FK
        int payment_method_sk FK
        decimal payment_amount
        decimal exchange_rate
        decimal payment_amount_vnd
    }
    FACT_INVENTORY {
        bigint inventory_key PK
        int date_key FK
        int store_sk FK
        int product_sk FK
        int opening_qty
        int inbound_qty
        int outbound_qty
        int waste_qty
        int closing_qty
    }
    FACT_CASHIER_SHIFT {
        bigint shift_fact_key PK
        int date_key FK
        int store_sk FK
        int employee_sk FK
        decimal cash_opening
        decimal total_cash_sales
        decimal total_cash_refund
        decimal system_cash_expected
        decimal actual_cash_closing
        decimal cash_variance
    }
    DIM_MARKET {
        int market_key PK
        int date_key FK
        string region_code
        decimal usd_vnd_rate
        decimal temperature_c
        decimal rainfall_mm
    }
    CUSTOMER_360 {
        int customer_sk PK
        decimal lifetime_value
        int total_orders
        decimal avg_order_value
        string preferred_channel
        string churn_risk_status
    }
```

#### Hình 2.10: Sơ đồ quan hệ thực thể mô hình dữ liệu đa chiều Galaxy Schema tầng Gold

---

### 2.4.1. Đặc tả 7 bảng chiều (Dimensions) hỗ trợ SCD Type 2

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

### 2.4.2. Bảng phân tích hợp nhất chân dung khách hàng đa kênh (Customer 360)

```mermaid
flowchart LR
    subgraph RawSources ["Nguồn Dữ Liệu Khách Hàng"]
        POS["Dữ Liệu Đơn Hàng POS\n(Bán lẻ tại quầy siêu thị)"]
        ECOM["Dữ Liệu Sự Kiện TMĐT\n(Ứng dụng Mobile / Web)"]
    end

    subgraph UnificationEngine ["Tiến Trình Hợp Nhất PySpark"]
        CLEAN["Chuẩn hóa SĐT Việt Nam\n(Regex: +84, 09x, 08x)"]
        MATCH["Đối soát thực thể (Entity Resolution)\nKhớp mã khách hàng hoặc SĐT"]
        METRICS["Tính toán bộ chỉ số hành vi\n- CLV (Customer Lifetime Value)\n- AOV (Average Order Value)\n- Churn Risk Prediction"]
    end

    subgraph GoldServing ["Bảng Đích Customer 360 (ClickHouse)"]
        C360[("Bảng Tổng Hợp CUSTOMER_360\n- customer_sk (PK)\n- lifetime_value\n- total_orders\n- avg_order_value\n- preferred_category\n- preferred_channel (Offline vs Online)\n- churn_risk_status (Active / At-Risk)")]
    end

    POS --> CLEAN
    ECOM --> CLEAN
    CLEAN --> MATCH
    MATCH --> METRICS
    METRICS --> C360
```

#### Hình 2.11: Sơ đồ luồng xử lý hợp nhất chân dung khách hàng đa kênh Customer 360

---

## 2.5. Thiết kế luồng xử lý dữ liệu và kịch bản tuần tự (Sequence Diagrams)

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

#### Hình 2.12: Sơ đồ tuần tự quy trình nạp dữ liệu tăng trưởng Idempotent có khóa an toàn

---

### 2.5.2. Sơ đồ tuần tự quy trình đối soát chéo liên nguồn POS và Fintech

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

#### Hình 2.13: Sơ đồ tuần tự quy trình đối soát chéo liên nguồn POS và Fintech

---

## Tóm tắt chương 2

Chương 2 đã hoàn thành toàn diện công tác phân tích nghiệp vụ và thiết kế kiến trúc hệ thống cho đề tài **TC MART Data Lakehouse** bám sát các tiêu chuẩn kỹ thuật phần mềm và kỹ thuật dữ liệu doanh nghiệp:
1. **Phân tích yêu cầu và phân quyền**: Khảo sát hiện trạng, mô hình hóa phân quyền 4 tầng (Hình 2.1), xây dựng sơ đồ phân cấp chức năng BFD (Hình 2.2), sơ đồ Use Case tổng quát (Hình 2.3) cùng 2 sơ đồ Use Case chi tiết (Hình 2.4, 2.5) và 4 bảng kịch bản đặc tả nghiệp vụ chi tiết.
2. **Khảo sát dữ liệu đa nguồn**: Mô hình hóa sơ đồ ERD 16 bảng POS nguồn chuẩn 3NF (Hình 2.6) và cấu trúc hướng đối tượng các nguồn phi quan hệ (Hình 2.7), giải quyết 4 bài toán kinh doanh then chốt (Split-tender, Cash Variance, SLA kho, Đối soát chéo).
3. **Thiết kế kiến trúc và kiểm soát lỗi**: Thiết lập kiến trúc tổng thể Medallion 3 tầng trong môi trường Docker Compose (Hình 2.8), thiết kế Vùng cách ly dữ liệu lỗi Quarantine Zone với máy trạng thái 5 nấc hoàn chỉnh (Hình 2.9) có sự tham gia của Java Spring Boot Data Steward; thiết lập ngân sách tài nguyên bộ nhớ tối ưu cho máy trạm 16GB RAM với hạn mức an toàn 7.28 GB RAM.
4. **Mô hình hóa dữ liệu đa chiều tầng Gold**: Thiết kế hoàn chỉnh lược đồ Galaxy Schema trên ClickHouse (Hình 2.10) gồm 7 bảng chiều SCD Type 2, 5 bảng sự kiện và sơ đồ luồng xử lý hợp nhất chân dung khách hàng Customer 360 (Hình 2.11).
5. **Mô hình hóa kịch bản tuần tự**: Xây dựng 2 sơ đồ Sequence Diagram mô tả chính xác cơ chế khóa tiến trình lũy đẳng (Hình 2.12) và giải thuật đối soát chéo liên nguồn (Hình 2.13).

Toàn bộ 13 sơ đồ kiến trúc, mô hình dữ liệu và quy trình tuần tự được thiết kế đồng bộ bằng mã nguồn **Mermaid**, tạo tiền đề trực quan, chính xác để triển khai mã nguồn và đường ống dữ liệu tại Chương 3.
