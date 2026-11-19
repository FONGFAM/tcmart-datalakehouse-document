# Báo cáo đọc và tổng hợp toàn bộ dự án TC MART Data Lakehouse

> Ngày kiểm tra: 2026-11-03  
> Phạm vi: toàn bộ file tracked của các branch local và remote đang có trong repository.  
> Lưu ý: file này là báo cáo mới, không thay đổi các tài liệu dự án hiện có.

## 1. Phạm vi đã đọc

Đã kiểm tra 16 Git ref gồm:

- 7 branch local: `main`, `feature/retail-source`, `feature/multi-source-expansion`,
  `feature/external-rates-api`, `feature/ecommerce-nosql`, `feature/fintech-settlement`,
  `feature/procurement-warehouse`, `feature/test-suite`.
- Các remote ref tương ứng dưới `origin/`.
- Hai ref remote có lịch sử riêng hoặc nội dung mới hơn local:
  `origin/retail-source` và `origin/feature/procurement-warehouse`.

Đã đọc và đối chiếu:

- README, AGENTS, Makefile và tài liệu kiến trúc/kế hoạch/nghiệp vụ/kiểm thử.
- Docker Compose, Dockerfile, SQL DDL/seed và cấu hình Data Quality.
- Generator, extractor, transform, load Gold, audit, DAG Airflow, shared utilities.
- FastAPI Data Steward và phiên bản Java Spring Data Steward trên remote.
- Unit/integration test source và các fixture dữ liệu được version hóa.
- Danh sách file, số lượng dòng/file theo branch, commit và diff giữa branch.

Các thư mục dữ liệu local như `data/`, `DWH/`, `DataLakehouse/` đang bị ignore;
chúng được kiểm tra sự tồn tại nhưng không phải nội dung tracked của Git.

## 2. Bức tranh kiến trúc

Luồng thiết kế chính:

```text
SQL Server POS
    -> Spark JDBC Extract
    -> MinIO Bronze (Parquet/raw)
    -> Spark cleansing + Data Quality + reconciliation
    -> Iceberg Silver / quarantine
    -> Spark dimensional loads
    -> ClickHouse Gold (facts/dimensions/reports)
    -> Airflow orchestration
    -> Power BI / Data Steward UI
```

Nguồn dữ liệu được mở rộng theo từng branch:

| Nguồn | Dữ liệu | Branch triển khai |
|---|---|---|
| Retail POS | 16 bảng nghiệp vụ POS, sales, cashier shift, inventory | `main`, `feature/retail-source` |
| Market rates | Tỷ giá ngoại tệ và thời tiết theo store | `feature/external-rates-api` |
| E-commerce | JSONL app events, order items, device, customer 360 | `feature/ecommerce-nosql` |
| Fintech | Sao kê VNPay/MoMo, checksum, reconciliation, payment fact | `feature/fintech-settlement` |
| Procurement | GRN Excel, warehouse audit CSV, inventory fact | `feature/procurement-warehouse` |

## 3. Ma trận branch

| Ref | Commit đầu branch | Files | Python | Markdown | Nội dung chính |
|---|---:|---:|---:|---:|---|
| `main` | `15b9202` | 62 | 19 | 21 | Nền POS lakehouse |
| `feature/retail-source` | `342aa20` | 60 | 19 | 19 | Chuẩn hóa PascalCase |
| `feature/multi-source-expansion` | `34ce299` | 62 | 19 | 21 | Master business spec |
| `feature/external-rates-api` | `7e70820` | 70 | 23 | 25 | Market rates/weather |
| `feature/ecommerce-nosql` | `c95c596` | 70 | 23 | 25 | E-commerce và Customer 360 |
| `feature/fintech-settlement` | `3818bb6` | 70 | 23 | 25 | Fintech settlement |
| `feature/procurement-warehouse` | `f6ab13f` | 70 | 23 | 25 | Procurement/warehouse |
| `feature/test-suite` | `03af412` | 81 | 32 | 27 | Test suite + external rates |
| `origin/retail-source` | `345ebbc` | 90 | 18 | 35 | Hardening POS, infra và Java Steward |
| `origin/feature/procurement-warehouse` | `ca9ed6b` | 124 | 35 | 45 | Bản mở rộng mới nhất, Java Steward, live tests |

Các ref remote trùng nội dung với local được xem là cùng một trạng thái, không
được tính lặp như một tính năng mới.

## 4. Nội dung từng branch

### 4.1 `main`

Đây là nền tảng POS lakehouse:

- SQL Server source với các bảng Category, Supplier, Product, Store, Customers,
  Orders, OrderDetail, OrderPayment, Inventory và các bảng liên quan.
- Extract full/incremental từ SQL Server sang MinIO.
- Cleansing dùng PySpark, chuẩn hóa tên/điện thoại/email và tạo row hash.
- Data Quality YAML, quarantine và reconciliation hóa đơn.
- Gold dimensions, date dimension, sales fact và cashier shift fact.
- Airflow có DAG historical load và daily incremental.
- ClickHouse có DDL Gold và báo cáo kinh doanh.

### 4.2 `feature/retail-source`

Branch này chủ yếu đổi tên file Python sang PascalCase và đồng bộ code POS với
schema PascalCase. Chưa phải bản hardening cuối cùng.

### 4.3 `feature/multi-source-expansion`

Chủ yếu là tài liệu mô tả landscape đa nguồn, business spec và kế hoạch mở rộng.
Chưa bổ sung pipeline nguồn mới vào code.

### 4.4 `feature/external-rates-api`

Bổ sung:

- Generator dữ liệu market rates/weather.
- `ExtractExternalRates.py`: validate JSON, phân vùng object key theo ngày,
  upload MinIO và archive file thành công.
- `AuditFxAndWeather.py`: đối chiếu tỷ giá POS với tỷ giá thị trường và dữ liệu
  thời tiết.
- `BuildMarketDim.py`: nạp market dimension vào Gold.
- Business, plan, done và test documentation tương ứng.

### 4.5 `feature/ecommerce-nosql`

Bổ sung:

- Generator JSONL app events.
- Extractor kiểm tra JSONL và ingest vào Bronze.
- Flatten nested order items/device payload bằng Spark.
- Chuẩn hóa số điện thoại và loại bỏ duplicate/double-tap events.
- Customer 360 và online sales Gold.
- Tài liệu business/plan/done/test riêng cho E-commerce.

### 4.6 `feature/fintech-settlement`

Bổ sung:

- Generator settlement CSV cho VNPay/MoMo.
- Validate header, checksum và dữ liệu giao dịch.
- Reconcile POS với gateway, phân loại matched/mismatch/missing/status conflict.
- Phân bổ discount cho split tender.
- Payment fact Gold.
- DAG daily incremental được điều chỉnh để chạy settlement.

### 4.7 `feature/procurement-warehouse`

Bổ sung:

- Generator GRN Excel hai sheet và warehouse audit CSV.
- Validate Excel/CSV đầu vào.
- Xử lý receipt, under-delivery, damage, SLA và warehouse variance.
- Inventory fact Gold.
- Tài liệu business/plan/done/test riêng cho procurement.

### 4.8 `feature/test-suite`

Đây là branch local hiện tại. Branch tích hợp external rates và thêm các nhóm
unit test cho:

- Data Quality config.
- Validation CSV/JSONL/Excel/JSON.
- Checksum và chống sửa dữ liệu.
- Tính variance tỷ giá.
- JSON flattening safety.
- Chuẩn hóa số điện thoại.
- Receipt balance/SLA.
- Fintech reconciliation.
- Generator schema.

### 4.9 `origin/retail-source`

Đây là bản remote mới hơn branch local `feature/retail-source`, gồm các cải tiến
đáng chú ý:

- Thêm `requirements.txt`.
- Thêm callback Airflow và xử lý lỗi pipeline.
- Đồng bộ tên bảng SQL Server, memory setting và pipeline POS.
- Thêm `pos_contract.py`, `quarantine_store.py`, `gold_publish.py`.
- Thêm `run_pos_pipeline.py` và script khởi tạo source.
- Thay FastAPI Steward bằng Java Spring Steward.
- Có thêm ADR giải thích lựa chọn ClickHouse và Kafka.
- Bổ sung tài liệu remediation/hardening.

### 4.10 `origin/feature/procurement-warehouse`

Đây là ref có nội dung mới nhất và lớn nhất:

- Kế thừa procurement cùng các remediation của `origin/retail-source`.
- Có test unit mới cho POS, Gold, orchestration, procurement.
- Có live integration tests cho Gold, Iceberg và Steward.
- Có `requirements.txt`, `.dockerignore`, `infra/sources/01_init_sources.py`,
  `infra/lakehouse/start_airflow.sh`.
- Java Steward có MinIO object store, quarantine snapshot, decision log,
  controller, frontend và test Spring.
- Có các file đã build trong `src/steward_app_java/target/classes/`; đây là
  artifact build không nên đưa vào source branch lâu dài.

## 5. Kiểm thử đã thực hiện

Trên branch hiện tại `feature/test-suite`:

```text
python -m pytest tests\unit -q
47 passed in 5.77s
```

Các branch remote chưa được checkout và chạy trực tiếp để tránh thay đổi working
tree. Chúng đã được đọc bằng `git show`/`git ls-tree`; các live tests của bản
remote cần Docker, MinIO, Iceberg, ClickHouse và Airflow nên không thể kết luận
pass chỉ từ việc source tồn tại.

## 6. Phát hiện quan trọng

### 6.1 Tính nhất quán branch

1. `main` chưa chứa các pipeline mở rộng ngoại trừ nền POS.
2. Các branch tính năng đang tách rời; chưa có một branch tích hợp đầy đủ
   ecommerce + fintech + procurement + market rates.
3. `feature/test-suite` có test cho nhiều logic nhưng code implementation tương
   ứng của fintech/ecommerce/procurement không nằm đầy đủ trong branch này.
4. `origin/feature/procurement-warehouse` là ứng viên gần nhất với bản tích hợp
   hardening, nhưng tên branch vẫn mô tả procurement và chưa phải `main`.

### 6.2 Tính nhất quán tài liệu và cấu hình

Ở branch hiện tại:

- [Makefile](Makefile) tham chiếu `requirements.txt`, `infra/streaming/`,
  `src/processing/`, `src/generator/main.py`,
  `src/generator/dirty/inject_errors.py` và `src/orchestration/plugins/`,
  nhưng các path này không tồn tại trong tree hiện tại.
- README mô tả một số thành phần cũ như `ingestion/` và `processing/`, trong khi
  source thực tế dùng `jobs/`, `generator/`, `shared/` và `orchestration/`.
- Quy tắc đặt tên yêu cầu snake_case, nhưng code hiện tại dùng PascalCase cho
  nhiều file Python do lịch sử refactor.
- Tài liệu có hai tầng `docs/` và `Docs/`; remote hardening đã chuyển thêm tài
  liệu sang cấu trúc `Docs/`, nhưng các branch cũ vẫn còn cấu trúc cũ.

### 6.3 Hạ tầng và khả năng chạy

- Docker được thiết kế phased startup để tránh OOM trên máy 16 GB RAM.
- Một số compose/DAG dùng giá trị mặc định credential trong source/compose;
  cần chuyển toàn bộ secret sang `.env` hoặc secret manager trước khi triển khai.
- Current branch thiếu `requirements.txt`, nên test hiện chạy được nhờ môi
  trường Python đang có sẵn package, không chứng minh khả năng cài đặt mới.
- Một số Make target gọi service/file chưa tồn tại trong branch hiện tại.
- Bản remote mới đã bổ sung requirements, callback, script init và pipeline runner,
  nhưng vẫn cần kiểm tra clean checkout và build từ đầu.

### 6.4 Data quality và quarantine

- DQ rule hiện bao phủ Product, Store, Customers, Orders, OrderDetail,
  OrderPayment, Inventory.
- Record fail được ghi vào quarantine; record hợp lệ đi Silver.
- Reconciliation kiểm tra tổng order, detail và payment.
- FastAPI Steward cũ có fallback mock data, phù hợp demo nhưng có thể che giấu
  lỗi kết nối nếu dùng như production.
- Java Steward remote cải thiện auditability bằng snapshot và decision log,
  đồng thời không sửa trực tiếp Iceberg data files.

### 6.5 Source hygiene

- `origin/feature/procurement-warehouse` đang track cả `target/classes/*.class`
  và static build output. Nên loại khỏi Git bằng `.gitignore`.
- Có nhiều credential mặc định lặp lại trong code/compose/test fixture.
- Broad exception handling trong một số job có thể chỉ log lỗi rồi tiếp tục,
  gây trạng thái DAG thành công giả nếu caller không kiểm tra return/exit code.

## 7. Đánh giá trạng thái hiện tại

| Khu vực | Trạng thái |
|---|---|
| POS Bronze/Silver/Gold thiết kế | Có nền tảng và code |
| Data Quality unit tests | Pass trên `feature/test-suite` |
| Market rates/weather | Có ở external-rates branch |
| E-commerce Customer 360 | Có ở ecommerce branch |
| Fintech settlement | Có ở fintech branch |
| Procurement/warehouse | Có ở procurement branch |
| Tích hợp tất cả nguồn vào một branch | Chưa hoàn tất |
| Reproducible install từ clean checkout hiện tại | Chưa đạt |
| Docker full integration verification | Chưa được xác nhận |
| Production-ready secrets/configuration | Chưa đạt |
| Data Steward audit workflow | Bản Java remote tốt hơn bản FastAPI hiện tại |

## 8. Khuyến nghị thứ tự xử lý

1. Chọn `origin/feature/procurement-warehouse` làm baseline kỹ thuật để review,
   vì đây là ref remote đầy đủ nhất.
2. Tạo một integration branch riêng; không merge mù vào `main`.
3. Hợp nhất các pipeline external rates, ecommerce, fintech và procurement vào
   một DAG/contract orchestration thống nhất.
4. Đồng bộ README, Makefile, requirements và layout source với tree thực tế.
5. Loại build artifacts khỏi Git và bổ sung `.gitignore` tương ứng.
6. Di chuyển credential mặc định ra `.env.example`/secret manager.
7. Chạy unit, integration và live tests từ clean checkout có Docker stack.
8. Chỉ sau khi các bước trên pass mới merge vào `main`.

## 9. Kết luận

Dự án đã có nền tảng lakehouse POS tương đối đầy đủ và nhiều nhánh mở rộng
nghiệp vụ rõ ràng. Bộ unit test hiện tại chạy tốt, nhưng repository vẫn đang ở
trạng thái phát triển phân nhánh: tính năng mới, remediation hạ tầng, tài liệu
và test nâng cao chủ yếu nằm ở remote branch, chưa hợp nhất vào `main`.

Bản có giá trị tham khảo cao nhất hiện tại là
`origin/feature/procurement-warehouse`; tuy nhiên cần xử lý artifact build,
secret/configuration, path lỗi và xác minh integration trước khi xem là bản
phát hành hoàn chỉnh.
