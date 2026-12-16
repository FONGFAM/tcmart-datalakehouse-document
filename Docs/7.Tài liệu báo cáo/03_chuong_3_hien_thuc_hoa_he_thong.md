# CHƯƠNG 3: HIỆN THỰC HÓA HỆ THỐNG VÀ CÁC LUỒNG XỬ LÝ DỮ LIỆU

Trên cơ sở các đặc tả yêu cầu nghiệp vụ, bản thiết kế kiến trúc phân tầng Medallion [5], [9] và lược đồ đa chiều Galaxy Schema [1] đã xác lập tại Chương 2, Chương 3 trình bày chi tiết quá trình hiện thực hóa kỹ thuật toàn bộ nền tảng **TC MART Data Lakehouse**. Nội dung chương tập trung làm rõ chuỗi quyết định kỹ thuật từ khâu đóng gói hạ tầng container tối ưu bộ nhớ, xây dựng đường ống thu thập đa nguồn có cam kết nguyên tử, hiện thực hóa cổng kiểm định chất lượng dữ liệu hướng cấu hình và vòng đời cách ly khép kín, đến việc cài đặt các giải thuật đối soát tài chính, cơ chế xuất bản kho dữ liệu không gián đoạn trên ClickHouse và ứng dụng web quản trị ngoại lệ Data Steward.

Nội dung chương được tổ chức thành năm phần chính bám sát luồng vận động của dữ liệu:
- **Mục 3.1**: Đóng gói hạ tầng thực thi Docker theo ba pha và hiện thực hóa các đường ống thu thập dữ liệu đa nguồn vào tầng Bronze.
- **Mục 3.2**: Hiện thực hóa tầng Silver trên định dạng bảng mở Apache Iceberg, động cơ làm sạch, cổng kiểm định chất lượng dữ liệu (Data Quality Gate) và quản trị vòng đời vùng cách ly (Quarantine Lifecycle).
- **Mục 3.3**: Hiện thực hóa các giải thuật đối soát chéo liên nguồn (POS – Fintech), bóc tách dữ liệu bán cấu trúc và hợp nhất khách hàng đa kênh.
- **Mục 3.4**: Xây dựng kho dữ liệu phân tích đa chiều tầng Gold trên ClickHouse, quản trị biến động lịch sử SCD Type 2 và kỹ thuật hoán đổi bảng nguyên tử (`EXCHANGE TABLES`).
- **Mục 3.5**: Điều phối tự động hóa bằng Apache Airflow có khóa tiến trình độc quyền và xây dựng cổng quản trị dữ liệu cách ly bằng Java 17 Spring Boot.

---

## 3.1. Xây dựng luồng thu thập dữ liệu đa nguồn

### 3.1.1. Đóng gói hạ tầng Docker Compose ba pha và quản trị cấu hình bảo mật

Thách thức kỹ thuật đầu tiên khi hiện thực hóa một hệ sinh thái dữ liệu lớn gồm nhiều thành phần (cơ sở dữ liệu giao dịch, kho lưu trữ đối tượng, động cơ tính toán phân tán, cơ sở dữ liệu phân tích cột, bộ điều phối và công cụ trực quan hóa) trên máy trạm cá nhân 16 GB RAM là nguy cơ tranh chấp bộ nhớ dẫn đến kích hoạt trình hủy tiến trình của hệ điều hành (Out-of-Memory Killer). Đồng thời, việc chia tách các dịch vụ vào nhiều tệp cấu hình riêng lẻ dễ dẫn đến tình trạng cô lập mạng nội bộ hoặc lộ lọt thông tin xác thực trong mã nguồn.

Để giải quyết bài toán này theo chuỗi quyết định kỹ thuật chặt chẽ, hệ thống được đóng gói thành **7 container thực tế** phân bổ trên ba tệp cấu hình Docker Compose (`infra/sources/docker-compose.yml`, `infra/lakehouse/docker-compose.yml` và `infra/bi/docker-compose.yml`), liên kết xuyên suốt qua một mạng cầu nối định danh thống nhất `tcmart-network` (`external: true`) và điều khiển tập trung bằng công cụ `Makefile`. Kiến trúc triển khai vật lý của hệ thống được thể hiện tại Hình 3.1.

![Hình 3.1: Kiến trúc triển khai 7 container Docker theo 3 pha trên mạng tcmart-network](Hình ảnh/Chuong_3/Hinh_3_1_Kien_Truc_Container_3_Pha.png)
*Hình 3.1: Kiến trúc triển khai 7 container Docker theo 3 pha trên mạng tcmart-network*

Các quyết định kỹ thuật trọng tâm tại tầng hạ tầng bao gồm:

1. **Hợp nhất động cơ PySpark vào container điều phối với kho thư viện JAR ngoại tuyến**: Thay vì duy trì một cụm Spark Master và Spark Worker độc lập tiêu tốn thêm từ 2,0 GB đến 2,5 GB RAM ở trạng thái chờ, tác giả cấu hình PySpark 3.5 thực thi ở chế độ cục bộ giới hạn hai luồng xử lý (`local[2]`) ngay bên trong container `tcmart-airflow` (hạn mức `mem_limit = 2,50 GB`). Đặc biệt, trong quá trình đóng gói ảnh container (`Dockerfile.airflow`), toàn bộ 6 gói thư viện kết nối phụ thuộc (gồm `iceberg-spark-runtime-3.5`, `hadoop-aws`, `aws-java-sdk-bundle`, `mssql-jdbc` và `clickhouse-jdbc` với tổng dung lượng 312 MB) được tải sẵn và cố định tại thư mục `/opt/spark-jars`. Quyết định này loại bỏ hoàn toàn độ trễ tải gói qua mạng Internet ở mỗi lần khởi chạy tác vụ, đồng thời bảo đảm hệ thống vận hành độc lập 100% trong môi trường mạng cô lập.
2. **Khống chế cấu hình bộ nhớ của phiên làm việc Spark (`UtilsSpark.py`)**: Mặc định, Apache Spark thiết lập 200 phân vùng trộn dữ liệu (`spark.sql.shuffle.partitions = 200`), gây lãng phí chi phí lập lịch tác vụ và tạo hàng trăm tệp nhỏ trên máy trạm ít nhân xử lý [3]. Мо-đun dùng chung `src/shared/UtilsSpark.py` cưỡng chế giới hạn bộ nhớ vùng điều khiển và vùng thực thi ở mức `512m`, đồng thời hạ số phân vùng trộn xuống `4`, phù hợp với quy mô dữ liệu lô hàng ngày và giới hạn RAM của container.
3. **Quản trị bí mật tập trung và cơ chế dừng khẩn cấp khi thiếu cấu hình (Fail-fast Secrets)**: Toàn bộ mật khẩu cơ sở dữ liệu, khóa truy cập MinIO và chuỗi kết nối ClickHouse được loại bỏ triệt để khỏi mã nguồn Python/Java cũng như các tệp Compose. Mô-đun `src/shared/runtime_config.py` cùng cú pháp biến bắt buộc `${VAR:?...}` trong Docker Compose buộc tiến trình khởi tạo phải dừng ngay lập tức với thông báo lỗi tường minh nếu tệp biến môi trường `infra/.env` thiếu thông tin xác thực hoặc vẫn giữ giá trị mặc định, tuyệt đối không sử dụng toán tử bỏ qua lỗi (`|| true`) làm che giấu sự cố kết nối.

*Bảng 3.1: Cấu trúc tổ chức các gói mã nguồn chính trong kho lưu trữ hệ thống*

| Thư mục / Thành phần | Các tệp mã nguồn tiêu biểu | Vai trò kỹ thuật trong hệ thống |
| :--- | :--- | :--- |
| `infra/sources/` | `docker-compose.yml`, `01_init_sources.py`, `01_tao_bang_ban_le_pos.sql`, `02_nap_du_lieu_mau_pos.sql` | Khởi tạo SQL Server 2022, MinIO, kiểm tra phiên bản lược đồ 16 bảng POS và nạp dữ liệu mẫu. |
| `infra/lakehouse/` | `docker-compose.yml`, `Dockerfile.airflow`, `01_tao_bang_kho_du_lieu_gold.sql` | Đóng gói Airflow 2.9.3 kèm 6 JAR ngoại tuyến, PostgreSQL metadata, ClickHouse 24.3 và Data Steward. |
| `infra/bi/` | `docker-compose.yml`, `superset-init.sh`, `dashboards/tcmart_dashboards.zip` | Tự động khởi tạo Apache Superset 3.1.0, gắn kết nối ClickHouse và nạp tự động 4 bảng điều khiển. |
| `src/shared/` | `PosContract.py`, `UtilsSpark.py`, `UtilsCleaning.py`, `QuarantineStore.py`, `GoldPublish.py`, `config_data_quality.yml` | Hợp đồng lược đồ, phiên Spark, hàm chuẩn hóa, sổ cái cách ly Iceberg, bộ quy tắc DQ và xuất bản nguyên tử Gold. |
| `src/jobs/extract/` | `ExtractPosToRaw.py`, `ExtractPosIncremental.py`, `ExtractFintechSettlement.py`, `ExtractProcurementFiles.py`, `ExtractEcommerceEvents.py` | Các tiến trình trích xuất dữ liệu từ SQL Server JDBC và các vùng tiếp nhận tệp lên tầng Bronze MinIO. |
| `src/jobs/transform/` | `CleanseAndValidateData.py`, `ReconcileFintechPayments.py`, `ProcessProcurementReceipts.py`, `FlattenAndCleanseEcommerce.py`, `AuditFxAndWeather.py` | Làm sạch, kiểm định DQ Gate, hợp nhất bảng Iceberg tầng Silver và thực thi các giải thuật đối soát liên nguồn. |
| `src/jobs/load_gold/` | `BuildDimensions.py`, `BuildDimDate.py`, `BuildFactSales.py`, `BuildFactPayment.py`, `BuildFactLoyalty.py`, `BuildFactCashierShift.py`, `BuildFactInventory.py` | Quản trị chiều SCD Type 2, tra cứu khóa theo thời điểm sự kiện và tính toán số đo cho 12 bảng tầng Gold. |
| `src/jobs/audit/` | `MaintainQuarantineLifecycle.py`, `AuditCashVariance.py` | Bảo trì tự động trạng thái hết hạn (`EXPIRED`), lỗi thời (`OUTDATED`) và kiểm toán độ phủ dữ liệu. |
| `src/orchestration/` | `RunPosPipeline.py`, `dags/DagInitHistorical.py`, `dags/DagDailyIncremental.py`, `dags/Callbacks.py` | Trình điều khiển khóa tệp độc quyền và định nghĩa đồ thị DAG lập lịch tự động trên Apache Airflow. |
| `src/steward_app_java/` | `QuarantineController.java`, `MinioService.java`, `index.html`, `main.js` | Ứng dụng web Java 17 Spring Boot phục vụ tra cứu phân trang, xử lý bản ghi cách ly và ghi vết kiểm toán. |

### 3.1.2. Trích xuất nguồn POS SQL Server và hợp đồng dấu chốt lô nguyên tử (`_BATCH_COMMITTED`)

Hệ thống nguồn `retail_pos_db` trên Microsoft SQL Server 2022 gồm 16 bảng giao dịch và danh mục chuẩn hóa bậc ba (3NF) sử dụng quy ước đặt tên `CamelCase` (`Store`, `Employees`, `CashierShift`, `Category`, `Supplier`, `Product`, `ProductBarcode`, `PriceBook`, `Inventory`, `Customers`, `LoyaltyPointHistory`, `Voucher`, `Orders`, `OrderDetail`, `PaymentMethod`, `OrderPayment`). Trong quá trình vận hành thực tế, hai rủi ro kỹ thuật nghiêm trọng thường xảy ra ở chặng trích xuất qua giao thức JDBC là: (1) sự sai lệch lược đồ ngầm khi cơ sở dữ liệu lưu giữ phiên bản bảng cũ thiếu bảng mới (như `dbo.ProductBarcode`), và (2) sự cố đứt kết nối giữa chừng khi mới trích xuất được 9/16 bảng, để lại một lô dữ liệu thô không đầy đủ trên tầng Bronze khiến tầng Silver tính toán sai lệch đối soát.

Hệ thống khắc phục triệt để hai rủi ro trên thông qua ba cơ chế phối hợp:

1. **Kiểm định hợp đồng lược đồ ngay từ bước khởi tạo (`01_init_sources.py` & `PosContract.py`)**: Kịch bản khởi tạo nguồn không chỉ kiểm tra sự tồn tại của cơ sở dữ liệu `retail_pos_db` mà còn đối chiếu danh sách đủ 16 bảng bắt buộc theo hợp đồng `PosContract.py`. Nếu phát hiện thiếu bảng hoặc lệch quy ước tên bảng, tiến trình lập tức dừng và phát cảnh báo thay vì bỏ qua bước khởi tạo một cách im lặng.
2. **Trích xuất lai toàn phần và tăng trưởng (`ExtractPosToRaw.py` & `ExtractPosIncremental.py`)**: Chế độ nạp lịch sử (`full`) trích xuất toàn bộ 16 bảng phục vụ khởi tạo kho lần đầu. Chế độ nạp hàng ngày (`incremental` theo tham số `--run-date YYYY-MM-DD`) áp dụng chiến lược trích xuất kết hợp: lọc theo mốc thời gian (`created_at`, `updated_at`) đối với các bảng phát sinh lớn và chụp ảnh toàn phần đối với các bảng danh mục hoặc bảng chi tiết không có cột dấu thời gian cập nhật độc lập, ghi dữ liệu bất biến dưới định dạng nén Snappy Parquet vào đường dẫn `s3a://tcmart-bronze/<TableName>/ingest_date=<YYYY-MM-DD>/batch_id=<uuid>/` [13].
3. **Giao thức đóng dấu hoàn tất lô nguyên tử (`_BATCH_COMMITTED`)**: Tiến trình trích xuất gom toàn bộ ngoại lệ phát sinh trên từng bảng trong vòng lặp. Chỉ khi cả 16/16 bảng đều được ghi thành công lên MinIO, tiến trình mới khởi tạo tệp đánh dấu rỗng tại đường dẫn `s3a://tcmart-bronze/_commits/ingest_date=<YYYY-MM-DD>/batch_id=<uuid>/_BATCH_COMMITTED`. Nếu bất kỳ bảng nào gặp sự cố đọc JDBC hoặc lỗi ghi S3, tiến trình không ghi dấu chốt lô và trả mã thoát khác không (`exit code != 0`) để Airflow ghi nhận thất bại ngay tại tầng đầu vào.

```python
# Trích lược cơ chế trích xuất nguyên tử 16 bảng POS và ghi dấu _BATCH_COMMITTED
errors = []
for table_spec in POS_TABLES_CONTRACT:
    try:
        df = read_pos_table_jdbc(spark, jdbc_url, table_spec, run_date, mode)
        target_path = f"s3a://{bronze_bucket}/{table_spec.name}/ingest_date={run_date}/batch_id={batch_id}"
        df.write.mode("overwrite").parquet(target_path)
    except Exception as exc:
        logger.error("Loi trich xuat bang %s (ngay %s): %s", table_spec.name, run_date, exc)
        errors.append((table_spec.name, str(exc)))

if errors:
    raise RuntimeError(f"Trich xuat POS that bai tren {len(errors)}/16 bang: {errors}")

# Chi ghi tep danh dau commit khi toan bo 16/16 bang da luu thanh cong
write_commit_marker(s3_client, bronze_bucket, run_date, batch_id, marker_name="_BATCH_COMMITTED")
```

Đánh đổi của cơ chế dấu chốt lô là tầng Silver chỉ nhìn thấy dữ liệu khi cả 16 bảng đã hoàn tất, làm tăng nhẹ độ trễ đầu-cuối trong một chu kỳ lô, nhưng đổi lại loại bỏ hoàn toàn nguy cơ đối soát chéo giữa bảng đầu đơn (`Orders`) mới và bảng chi tiết (`OrderDetail`) cũ.

### 3.1.3. Hiện thực hóa các bộ thu thập tệp chứng từ ngoại vi và kiểm tra toàn vẹn MD5

Đối với bốn nguồn dữ liệu dạng tệp phát sinh bên ngoài cơ sở dữ liệu POS (tệp sao kê cổng thanh toán Fintech CSV, phiếu nhập kho Excel GRN hai trang tính và kiểm kê kho CSV, luồng sự kiện thương mại điện tử JSON Lines, tệp JSON tỷ giá và thời tiết), hệ thống áp dụng mẫu thiết kế **Vùng thả – Kiểm định cấu trúc – Lưu trữ nguyên bản – Chuyển kho lưu trữ (`drop/` $\rightarrow$ `Bronze` $\rightarrow$ `archive/`)**:

- **Thu thập sao kê Fintech có kiểm tra chữ ký băm (`ExtractFintechSettlement.py`)**: Tiến trình quét thư mục `data/fintech_settlement/drop/` theo mẫu tên tệp `settlement_YYYYMMDD_*.csv`. Trước khi tải tệp lên `s3a://tcmart-bronze/fintech_settlement/year=YYYY/month=MM/day=DD/`, bộ kiểm định xác nhận tệp phải có đủ 11 cột tiêu đề chuẩn và tính toán lại mã băm mật mã học MD5 trên các trường trọng yếu của từng dòng giao dịch để đối chiếu với cột `checksum` đi kèm. Bất kỳ tệp nào bị sửa đổi số tiền hoặc cắt cụt dòng trên đường truyền đều bị từ chối nạp ngay từ cửa ngõ. Sau khi tải thành công lên MinIO, tệp gốc được di chuyển sang thư mục `archive/`. Nhờ vậy, nếu DAG được kích hoạt chạy lại lần thứ hai trong cùng một ngày, thư mục `drop/` trống giúp bước thu thập thoát an toàn với mã `0` mà không nạp trùng tệp sao kê.
- **Thu thập chứng từ kho vận, sự kiện trực tuyến và dữ liệu tham chiếu (`ExtractProcurementFiles.py`, `ExtractEcommerceEvents.py`, `ExtractExternalRates.py`)**: Các bộ thu thập này thực hiện kiểm tra cấu trúc đặc thù cho từng định dạng: xác minh sự tồn tại đồng thời của hai trang tính `GRN_HEADER` và `GRN_DETAILS` trong sổ tính Excel `.xlsx` bằng thư viện `openpyxl`; kiểm tra cú pháp từng dòng JSON (`json.loads`) và các khóa bắt buộc (`event_id`, `event_type`) đối với tệp `.jsonl`; kiểm tra cấu trúc từ điển JSON hợp lệ đối với dữ liệu tỷ giá/thời tiết trước khi đẩy nguyên trạng lên các phân vùng ngày tương ứng trong khoang `tcmart-bronze`.

---

## 3.2. Kiểm soát chất lượng và chuẩn hóa dữ liệu

### 3.2.1. Tổ chức danh mục bảng mở Apache Iceberg tầng Silver và chiến lược hợp nhất lũy đẳng

Tại tầng Silver, việc chỉ lưu trữ các tệp Parquet rời rạc trên Object Storage không đáp ứng được yêu cầu cập nhật bản ghi sửa đổi, khử trùng lặp khi chạy lại lô hoặc quản lý phiên bản dữ liệu một cách nguyên tử. Đề tài tích hợp định dạng bảng mở **Apache Iceberg 1.5.2** [11] thông qua danh mục lưu trữ `tcmart_catalog` đặt trên khoang `s3a://tcmart-silver/`.

Trong `CleanseAndValidateData.py`, tiến trình chỉ quét các lô dữ liệu tại tầng Bronze đã tồn tại dấu chốt `_BATCH_COMMITTED`. Khi nhiều lô trích xuất trong ngày cùng chứa các phiên bản cập nhật của một thực thể nghiệp vụ, Spark sử dụng hàm cửa sổ (`Window.partitionBy(primary_key).orderBy(desc("_ingested_at"))`) để chọn duy nhất trạng thái mới nhất của khóa chính trước khi kiểm định. Các bản ghi vượt qua cổng chất lượng được hợp nhất vào bảng Iceberg `tcmart_catalog.default.<TABLE>` thông qua câu lệnh giao dịch ACID `MERGE INTO` theo khóa nghiệp vụ: bản ghi đã tồn tại được cập nhật thuộc tính và mã băm `row_hash`, bản ghi mới được chèn bổ sung, và đặc biệt nếu một khóa nghiệp vụ từng hợp lệ ở phiên trước nay xuất hiện phiên bản mới vi phạm quy tắc chất lượng, hệ thống chủ động loại bỏ trạng thái cũ không còn hợp lệ và chuyển bản ghi sang sổ cái cách ly để tránh giữ lại dữ liệu lỗi thời tại tầng Silver.

### 3.2.2. Chuẩn hóa ngữ nghĩa thực thể và bài học bảo toàn định danh chi nhánh (`UtilsCleaning.py`)

Quá trình làm sạch dữ liệu chuỗi ký tự và thông tin liên lạc được tập trung hóa tại mô-đun `src/shared/UtilsCleaning.py` nhằm bảo đảm tính nhất quán xuyên suốt toàn bộ các đường ống xử lý:

1. **Phân tách hàm chuẩn hóa tên thực thể và tên cá nhân (`clean_entity_name` vs `clean_full_name`)**: Trong giai đoạn kiểm toán chéo hệ thống, việc áp dụng chung biểu thức chính quy xóa chữ số và ép kiểu viết hoa chữ cái đầu (`Title Case`) của hàm chuẩn hóa tên người cho danh mục cửa hàng đã gây ra lỗi ngữ nghĩa nghiêm trọng: chuỗi `"TC Mart Quận 1"` bị biến đổi thành `"Tc Mart Quận"` (mất hoàn toàn chữ số thứ tự quận và sai viết tắt thương hiệu `"TC"`). Để khắc phục triệt để, tác giả tách riêng hàm `clean_entity_name` áp dụng cho tên cửa hàng (`Store`), sản phẩm (`Product`) và nhà cung cấp (`Supplier`): chỉ thực hiện chuẩn hóa bảng mã Unicode dựng sẵn (`NFC`), cắt khoảng trắng hai đầu (`trim`) và thu gọn khoảng trắng kép nhưng **bảo toàn tuyệt đối chữ số định danh và cụm viết hoa thương hiệu**.
2. **Chuẩn hóa số điện thoại viễn thông Việt Nam 10 chữ số**: Hàm chuẩn hóa số điện thoại loại bỏ toàn bộ ký tự phân cách (dấu chấm, gạch ngang, khoảng trắng), chuyển đổi mã vùng quốc tế (`+84`, `84`) và các đầu số 11 chữ số cũ (`016x` $\rightarrow$ `03x`, `012x` $\rightarrow$ `07x`/`08x`) về định dạng chuẩn 10 chữ số bắt đầu bằng số `0` (`0xxxxxxxxx`), đồng thời loại trừ danh sách các chuỗi số mặc định vô nghĩa tại quầy (như `0000000000`, `0999999999`) về giá trị `NULL` để ngăn ngừa hiện tượng gom nhầm hàng nghìn khách vãng lai vào một hồ sơ hội viên ảo.

### 3.2.3. Động cơ kiểm định chất lượng dữ liệu hướng cấu hình YAML (`config_data_quality.yml`)

Thay vì phụ thuộc vào các công cụ kiểm định đóng gói sẵn vốn chỉ mạnh về xuất báo cáo cảnh báo nhưng hạn chế khả năng tách luồng bản ghi vi phạm trực tiếp trong bộ nhớ phân tán, đề tài thiết kế kiến trúc **Cổng kiểm định chất lượng lai (Hybrid Data Quality Gate)**. Toàn bộ luật nghiệp vụ được khai báo tách biệt khỏi mã nguồn Python trong tệp cấu hình `src/shared/config_data_quality.yml`, trong khi động cơ thực thi sử dụng trực tiếp bộ tối ưu hóa biểu thức SQL của PySpark Catalyst [6]. Luồng vận hành chi tiết của cổng kiểm định và vùng cách ly được mô tả tại Hình 3.2.

![Hình 3.2: Lưu đồ thực thi cổng kiểm định DQ Gate và vòng lặp khép kín Quarantine](Hình ảnh/Chuong_3/Hinh_3_2_Luong_DQ_Gate_Va_Quarantine_Closed_Loop.png)
*Hình 3.2: Lưu đồ thực thi cổng kiểm định DQ Gate và vòng lặp khép kín Quarantine*

Mỗi quy tắc trong `config_data_quality.yml` định nghĩa bốn thuộc tính bắt buộc: mã định danh quy tắc (`code` mang tiền tố `DQ_`), thông điệp giải thích lỗi (`msg`), biểu thức điều kiện hợp lệ chuẩn Spark SQL (`condition`) và cột khóa chính (`pk`).

```yaml
# Trích lược cấu hình quy tắc kiểm định chất lượng tại src/shared/config_data_quality.yml
CUSTOMERS:
  - code: "DQ_CUST_01"
    msg: "So dien thoai khach hang thanh vien sai dinh dang 10 so Viet Nam"
    condition: "phone IS NOT NULL AND phone RLIKE '^0[35789][0-9]{8}$'"
    pk: "customer_id"
  - code: "DQ_CUST_02"
    msg: "So du diem thuong tich luy nam ngoai mien gia tri hop le [0, 100000]"
    condition: "loyalty_point_balance IS NOT NULL AND loyalty_point_balance BETWEEN 0 AND 100000"
    pk: "customer_id"

ORDER_DETAIL:
  - code: "DQ_OD_01"
    msg: "So luong san pham ban ra phai nam trong khoang (0, 1000]"
    condition: "quantity IS NOT NULL AND quantity > 0 AND quantity <= 1000"
    pk: "order_detail_id"
  - code: "DQ_OD_06"
    msg: "Sai lech can bang toan hoc dong hang vuot nguong dung sai 0.01 VND"
    condition: "ABS((quantity * unit_price) - discount_amount - line_total) <= 0.01 AND line_total >= 0"
    pk: "order_detail_id"

CASHIER_SHIFT:
  - code: "DQ_SHIFT_01"
    msg: "Thoi diem dong ca phai lon hon hoac bang thoi diem mo ca"
    condition: "closed_at IS NULL OR closed_at >= opened_at"
    pk: "shift_id"
```

*Bảng 3.2: Tổng hợp các nhóm quy tắc kiểm định chất lượng cốt lõi tại tầng Silver*

| Nhóm bảng áp dụng | Mã quy tắc tiêu biểu | Điều kiện toàn vẹn bắt buộc | Cơ chế xử lý khi vi phạm |
| :--- | :--- | :--- | :--- |
| `PRODUCT`, `STORE` | `DQ_PROD_01..02`, `DQ_STORE_01` | Mã định danh, tên thực thể không rỗng; đơn giá niêm yết cơ sở không âm. | Tách bản ghi vào `quarantine_records` (`OPEN`). |
| `CUSTOMERS`, `LOYALTY` | `DQ_CUST_01..02`, `DQ_LPH_01..02` | SĐT chuẩn 10 số VN; `loyalty_point_balance` thuộc `[0, 100.000]` (**tuyệt đối không tự cắt ngầm** giá trị vượt ngưỡng). | Cách ly vào `CUSTOMERS.jsonl` (73 bản ghi vi phạm `DQ_CUST_02`). |
| `ORDERS`, `ORDER_DETAIL` | `DQ_ORD_01..02`, `DQ_OD_01..06` | `0 < quantity <= 1000`; `unit_price >= 0`; chiết khấu không vượt tiền hàng; cân bằng dòng `<= 0,01 VNĐ`. | Cách ly dòng/đơn lỗi, không nạp sang Silver. |
| `CASHIER_SHIFT` | `DQ_SHIFT_01..02` | `closed_at >= opened_at`; tiền đầu ca `opening_cash >= 0` và tiền cuối ca `closing_cash >= 0`. | Cách ly ca lỗi định dạng thời gian hoặc tiền âm. |
| `INVENTORY` | `DQ_INV_01..02` | Số lượng tồn thực tế `quantity_on_hand >= 0` và số lượng giữ chỗ `quantity_reserved >= 0`. | Cách ly vào `INVENTORY.jsonl`. |
| Đối soát liên bảng POS | `ORDERS_RECONCILIATION` | Tổng `SUM(OrderDetail.line_total)` của đơn phải khớp `Orders.total_amount` trong dung sai `0,01 VNĐ`. | Gỡ đơn lệch khỏi 3 bảng Silver, chuyển sang `ORDERS_RECONCILIATION.jsonl`. |

Hai nguyên tắc kỹ thuật nghiêm ngặt được áp dụng trong `CleanseAndValidateData.py`:
- **Cấm sửa đổi ngầm làm méo dữ liệu gốc (No Silent Capping)**: Đối với khách hàng có điểm thưởng vượt ngưỡng `100.000` điểm, hệ thống tuyệt đối không tự động gán đè giá trị trần `100.000` mà buộc phải chuyển nguyên trạng vào vùng cách ly với mã `DQ_CUST_02` để chuyên viên quản trị dữ liệu xác minh.
- **Xử lý vị từ `NULL` an toàn và không nuốt ngoại lệ**: Trong logic ba giá trị của SQL, biểu thức điều kiện trả về `NULL` (khi một cột tham gia phép tính bị khuyết thiếu) được động cơ ép tường minh về `False` (`coalesce(expr(condition), lit(False))`), đảm bảo không một bản ghi khuyết trường bắt buộc nào lọt qua cổng kiểm định. Mọi lỗi đọc/ghi hạ tầng Iceberg hoặc MinIO đều được ném ngược lên trình gọi (`raise`) để dừng DAG ngay lập tức.

### 3.2.4. Sổ cái cách ly Iceberg (`QuarantineStore.py`) và bảo trì vòng đời tự động (`MaintainQuarantineLifecycle.py`)

Toàn bộ các bản ghi không vượt qua cổng kiểm định chất lượng hoặc thất bại ở bước đối soát liên nguồn đều được quản lý tập trung qua mô-đun `src/shared/QuarantineStore.py`. Hệ thống duy trì cấu trúc lưu trữ kép có tính nguyên tử:
1. **Sổ cái giao dịch trung tâm trên Apache Iceberg (`tcmart_catalog.default.quarantine_records`)**: Hợp nhất bản ghi lỗi theo khóa phức hợp `(source_table, source_id, rule_code)`, lưu trữ đầy đủ tải trọng dữ liệu gốc dưới dạng chuỗi JSON (`raw_data`), thông điệp lỗi, thời điểm phát hiện (`detected_at`) và trạng thái vòng đời viết hoa chuẩn hóa (`OPEN`, `EDITED_PENDING_RECHECK`, `APPROVED_WITH_EXCEPTION`, `REJECTED`, `RESOLVED`, `EXPIRED`, `OUTDATED`).
2. **Kết xuất tệp ảnh chụp JSON Lines nguyên tử cho ứng dụng web (`quarantine_records/<TABLE>.jsonl`)**: Sau mỗi lượt cập nhật sổ cái Iceberg, hệ thống kết xuất danh sách các bản ghi đang ở trạng thái chờ xử lý (`OPEN`) thành các tệp `.jsonl` gọn nhẹ trên khoang `tcmart-quarantine` bằng kỹ thuật ghi tệp tạm rồi đổi tên nguyên tử, giúp ứng dụng Java Data Steward đọc trực tiếp qua S3 API mà không cần nhúng thư viện Spark/Iceberg nặng nề.

Đặc biệt, để ngăn chặn tình trạng bản ghi lỗi tích tụ vô thời hạn hoặc gây xung đột với dữ liệu mới cập nhật từ hệ thống nguồn, tác vụ `src/jobs/audit/MaintainQuarantineLifecycle.py` được gắn trực tiếp vào chặng cuối của DAG hàng ngày `tcmart_daily_incremental` để thực thi hai quy tắc dọn dẹp tự động:
- **Quy tắc hết hạn SLA (`EXPIRED`)**: Các bản ghi nằm ở trạng thái `OPEN` vượt quá thời hạn `--max-expiry-days 30` (30 ngày) mà không có quyết định can thiệp sẽ tự động được chuyển sang trạng thái kết thúc `EXPIRED`, ngăn ngừa rủi ro người dùng phê duyệt dữ liệu quá cũ làm biến động báo cáo kỳ trước.
- **Quy tắc lỗi thời do nguồn tự khắc phục (`OUTDATED`)**: Hệ thống đối chiếu danh sách khóa `(source_table, source_id)` đang `OPEN` trong sổ cái cách ly với các bảng tầng Silver hiện hành. Nếu cửa hàng đã sửa lỗi trực tiếp trên phần mềm POS và phiên bản mới hơn của bản ghi đó đã vượt qua DQ Gate để đi vào tầng Silver, bản ghi lỗi cũ trong vùng cách ly tự động được đóng lại với trạng thái `OUTDATED`, sau đó tệp snapshot `.jsonl` được tái xuất sạch sẽ.

---

## 3.3. Hiện thực hóa các giải thuật đối soát và hợp nhất

### 3.3.1. Giải thuật đối soát chéo điểm bán POS và sao kê cổng thanh toán Fintech (`ReconcileFintechPayments.py`)

Đối soát dòng tiền giữa hệ thống ghi nhận tại quầy (`ORDER_PAYMENT`) và tệp sao kê quyết toán từ các đối tác cổng thanh toán điện tử (VNPay, MoMo) là một trong những giải thuật nghiệp vụ quan trọng nhất của đề tài. Lưu đồ thực thi chi tiết của mô-đun `src/jobs/transform/ReconcileFintechPayments.py` được trình bày tại Hình 3.3.

![Hình 3.3: Giải thuật đối soát chéo thanh toán điện tử POS – Fintech](Hình ảnh/Chuong_3/Hinh_3_3_Giai_Thuat_Doi_Soat_Fintech.png)
*Hình 3.3: Giải thuật đối soát chéo thanh toán điện tử POS – Fintech*

Giải thuật được hiện thực hóa qua bốn bước xử lý chặt chẽ:

1. **Lọc loại bỏ tuyệt đối giao dịch tiền mặt (`filter_electronic_pos_payments`)**: Trong thực tế kiểm toán chéo trước đây, việc đưa toàn bộ bảng `ORDER_PAYMENT` vào phép nối với sao kê Fintech đã khiến hàng chục nghìn giao dịch thanh toán tiền mặt tại quầy (`CASH`) bị phân loại nhầm thành thiếu hụt trên cổng thanh toán (`MISSING_IN_GATEWAY`). Để triệt tiêu hoàn toàn sai sót này, hàm `filter_electronic_pos_payments` bắt buộc thực hiện phép nối nội (`INNER JOIN`) giữa `ORDER_PAYMENT` và danh mục `PAYMENT_METHOD` tại tầng Silver để kiểm tra cột `method_code`, loại bỏ 100% các bản ghi có `method_code == 'CASH'`. Nếu lược đồ đầu vào khuyết thông tin `method_code`, hàm lập tức ném ngoại lệ `ValueError` dừng tiến trình thay vì đối soát mù.
2. **Thực thi phép nối ngoài toàn phần (`Full Outer Join`) và phân loại 5 trạng thái**: Dữ liệu giao dịch điện tử POS (`32.208` dòng trên tập thực nghiệm) được chuẩn hóa khóa tham chiếu và kết nối ngoài toàn phần với dữ liệu sao kê CSV tại tầng Bronze. Hệ thống đối chiếu đồng thời sự hiện diện của khóa giao dịch, trạng thái thanh toán và độ lệch giữa số tiền thanh toán tại quầy (`tender_amount_vnd`) với tổng tiền giao dịch gốc trên sao kê (`gross_amount` — chưa trừ phí chiết khấu thương nhân `fee_amount`) trong ngưỡng dung sai số học `0,01 VNĐ`:
   - `MATCHED_CLEAN`: Khớp mã tham chiếu, cả hai phía cùng mang trạng thái thành công và độ lệch tiền tệ `<= 0,01 VNĐ` $\rightarrow$ Hợp nhất lũy đẳng vào bảng Silver `tcmart_catalog.default.payment_reconciliation`.
   - Bốn trạng thái bất thường gồm `AMOUNT_MISMATCH` (khớp mã nhưng lệch số tiền), `STATUS_CONFLICT` (xung đột trạng thái thành công/thất bại), `MISSING_IN_GATEWAY` (POS ghi nhận thành công nhưng chưa xuất hiện trên sao kê đối tác) và `MISSING_IN_POS` (cổng thanh toán đã trừ tiền khách hàng nhưng POS không có giao dịch do rớt mạng) đều được đẩy vào sổ cái cách ly và kết xuất ra tệp `FINTECH_RECONCILIATION.jsonl` để bộ phận kế toán tra soát.
3. **Giải thuật phân bổ chiết khấu đầu đơn bảo toàn tổng tuyệt đối (`allocate_order_discount`)**: Khi một hóa đơn áp dụng mã giảm giá toàn đơn được thanh toán chia tách hoặc cần phân bổ xuống từng dòng sản phẩm, phép chia tỷ lệ thông thường dễ phát sinh sai số làm tròn `0,01 VNĐ` (ví dụ chia đều `10.000 VNĐ` cho 3 dòng hàng bằng nhau tạo tổng `9.999,99 VNĐ`). Hàm `allocate_order_discount` áp dụng **Phương pháp phần dư lớn nhất (Largest Remainder Method)**: làm tròn xuống hai chữ số thập phân ở bước phân bổ cơ sở, sau đó tính phần dư thiếu hụt chính xác bằng kiểu số thập phân `Decimal` và cộng bù vào các dòng có phần lẻ thập phân lớn nhất, bảo đảm tổng chiết khấu thành phần luôn bằng 100% chiết khấu đầu phiếu.

### 3.3.2. Giải thuật bóc tách sự kiện bán cấu trúc an toàn và hợp nhất khách hàng đa kênh (`Customer 360`)

Đối với luồng dữ liệu sự kiện thương mại điện tử định dạng JSON Lines (`FlattenAndCleanseEcommerce.py` và `BuildCustomer360.py` — hiện được triển khai như mô-đun xử lý độc lập kèm bộ kiểm thử đơn vị chuyên sâu), hệ thống giải quyết ba bẫy kỹ thuật phổ biến của dữ liệu bán cấu trúc:

1. **Làm phẳng mảng lồng nhau không làm rụng bản ghi cha (`explode_outer`)**: Một sự kiện người dùng mở ứng dụng hoặc bỏ quên giỏ hàng thường có mảng sản phẩm rỗng (`"items": []` hoặc `null`). Nếu sử dụng toán tử `explode()` mặc định của Spark, toàn bộ dòng sự kiện cha sẽ bị xóa bỏ âm thầm khỏi DataFrame. Mô-đun bắt buộc sử dụng `explode_outer("order_payload.items")` kết hợp lược đồ tường minh (`StructType`) để bảo toàn 100% số phiên tương tác.
2. **Khử trùng lặp sự kiện nhấn đúp (Double-tap Deduplication)**: Các sự kiện gửi lặp do mạng di động chập chờn được khử trùng theo tổ hợp khóa `(session_id, user_id, online_order_code)` trước khi tính toán chỉ số tỷ lệ bỏ quên giỏ hàng.
3. **Khớp nối định danh xác định và cô lập bảng đích chống ghi đè doanh thu POS**: Mô-đun `BuildCustomer360.py` thực hiện khớp nối xác định (*Deterministic Identity Resolution*) giữa tập khách hàng POS và khách hàng trực tuyến thông qua khóa số điện thoại Việt Nam 10 chữ số đã chuẩn hóa (`0xxxxxxxxx`), tính toán tổng chi tiêu quan sát tại quầy (`total_offline_spend`), chi tiêu trực tuyến (`total_online_spend`), tổng chi tiêu hồi cứu (`total_clv`) và gắn cờ `is_omnichannel_customer = 1` với tỷ lệ dương tính giả bằng `0%`. Đặc biệt, rút kinh nghiệm từ đợt kiểm toán mã nguồn, luồng đơn hàng trực tuyến được tách bạch hoàn toàn khỏi bảng `gold.FACT_SALES` của kênh POS (định hướng ghi sang bảng riêng `FACT_SALES_ONLINE`), ngăn chặn triệt để nguy cơ lệnh hoán đổi bảng của mô-đun mở rộng ghi đè làm mất doanh thu POS.

### 3.3.3. Xử lý chứng từ nhập kho GRN và mô-đun kiểm toán độ lệch tỷ giá

Hai mô-đun nghiệp vụ mở rộng còn lại được hiện thực hóa theo nguyên tắc không sinh dữ liệu giả lập dự phòng trong mã vận hành (No Mock Fallback in Production Code):
- **Xử lý phiếu nhập kho và đánh giá SLA nhà cung cấp (`ProcessProcurementReceipts.py`)**: Đọc dữ liệu từ hai trang tính Excel `GRN_HEADER` và `GRN_DETAILS` trên tầng Bronze, kiểm tra phương trình cân bằng vật chất bắt buộc `received_quantity == accepted_quantity + rejected_quantity`. Các dòng chứng từ âm hoặc mất cân đối số lượng bị đẩy vào vùng cách ly; các phiếu hợp lệ được tính toán chỉ số tỷ lệ giao đủ hàng (*Fill Rate*), tỷ lệ hàng hư hỏng (*Damage Rate*) và phân loại mức độ tuân thủ hợp đồng (`SLA_COMPLIANT`, `SLA_WARNING`, `SLA_BREACH`).
- **Mô-đun kiểm toán tỷ giá ngoại tệ (`AuditFxAndWeather.py`)**: Cài đặt công thức tính tỷ lệ chênh lệch tương đối $\text{Variance}_{\text{FX}} = |\text{Rate}_{\text{POS}} - \text{Rate}_{\text{Ref}}| / \text{Rate}_{\text{Ref}} \times 100\%$, xử lý an toàn trường hợp mẫu số bằng `0` và phân loại theo đúng ba ngưỡng thiết kế (`<= 1,5%`: hợp lệ; `(1,5%, 3,0%]`: cảnh báo theo dõi; `> 3,0%`: nghi vấn bất thường chuyển cách ly). Do tập dữ liệu POS thực nghiệm hiện sử dụng 100% nội tệ `VND` (`exchange_rate = 1,0000`), mô-đun này được kiểm chứng thông qua bộ kiểm thử đơn vị tự động và định vị rõ ở phạm vi mở rộng khi bổ sung nguồn giao dịch ngoại tệ.

---

## 3.4. Xây dựng kho dữ liệu phân tích trên ClickHouse

### 3.4.1. Triển khai lược đồ DDL 12 bảng Galaxy Schema và tối ưu khóa sắp xếp `MergeTree`

Tầng phục vụ phân tích Gold được triển khai trên hệ quản trị cơ sở dữ liệu hướng cột **ClickHouse 24.3** [7], [10] tại tệp `infra/lakehouse/clickhouse/01_tao_bang_kho_du_lieu_gold.sql`. Database `gold` sử dụng động cơ cơ sở dữ liệu nguyên tử mặc định (`Atomic` database engine — nền tảng bắt buộc để hỗ trợ phép hoán đổi tên bảng tức thời ở mức siêu dữ liệu). Toàn bộ **12 bảng** (gồm 7 bảng chiều Conformed Dimensions và 5 bảng sự kiện Fact Tables) đều sử dụng họ động cơ bảng `MergeTree` với kiểu khóa thay thế số nguyên `Int64` (`Int32` định dạng `YYYYMMDD` cho `date_key`).

Khóa sắp xếp vật lý (`ORDER BY`) của từng bảng sự kiện được thiết kế bám sát mẫu truy vấn lọc theo chuỗi thời gian và điểm bán trên bảng điều khiển BI:
- `FACT_SALES`: `ORDER BY (date_key, store_key, sales_key)`
- `FACT_PAYMENT`: `ORDER BY (date_key, store_key, payment_key)`
- `FACT_INVENTORY`: `ORDER BY (date_key, store_key, product_key)`
- `FACT_CASHIER_SHIFT`: `ORDER BY (date_key, store_key, shift_key)`
- `FACT_LOYALTY`: `ORDER BY (date_key, customer_key, loyalty_key)`

Cách đặt `date_key` và `store_key` ở vị trí dẫn đầu khóa sắp xếp cho phép chỉ mục thưa trong bộ nhớ RAM (`primary.idx` với kích thước hạt mặc định 8.192 dòng/granule) thực hiện cắt tỉa nhanh các khối dữ liệu ngoài khoảng ngày phân tích [10]. Lưu ý kỹ thuật quan trọng là khóa `ORDER BY` trong `MergeTree` không tự động cưỡng chế ràng buộc khóa chính duy nhất như RDBMS truyền thống; do đó, tính duy nhất của hạt dữ liệu (grain) bắt buộc phải được cổng xuất bản `GoldPublish.py` thẩm định tường minh trước khi công bố.

### 3.4.2. Quản trị lịch sử biến động SCD Type 2 (`BuildDimensions.py`) và chiều lịch Việt Nam (`BuildDimDate.py`)

Việc xây dựng bảy bảng chiều dùng chung được thực hiện bởi hai tác vụ chuyên biệt:

1. **Chiều thời gian tích hợp ngày lễ Việt Nam (`BuildDimDate.py`)**: Sinh tự động đầy đủ **4.018 ngày** liên tục cho giai đoạn 11 năm (từ `2020-01-01` đến `2030-12-31`), tính toán các thuộc tính phân cấp thời gian (`day`, `month`, `quarter`, `quarter_label` dạng `YYYY-Q#`, `year`, `week_of_year`, `day_of_week`, `is_weekend`) và tích hợp danh mục **60 ngày lễ lớn theo cả Dương lịch và Âm lịch Việt Nam** (Tết Dương lịch, Tết Nguyên Đán, Giỗ Tổ Hùng Vương, 30/4 – 1/5, Quốc khánh 2/9) vào cờ `is_holiday = 1`.
2. **Sáu bảng chiều nghiệp vụ hỗ trợ SCD Type 2 và Thành viên chưa xác định (`BuildDimensions.py`)**:
   - **Khởi tạo Thành viên chưa xác định (`Unknown Member = 0`)**: Mọi bảng chiều (`DIM_STORE`, `DIM_PRODUCT`, `DIM_CUSTOMER`, `DIM_EMPLOYEE`, `DIM_PAYMENT_METHOD`, `DIM_VOUCHER`) đều được chèn sẵn bản ghi mặc định mang khóa thay thế bằng **`0`** (thống nhất toàn hệ thống dùng `0`, không dùng `-1`) với các thuộc tính mô tả là `'UNKNOWN'`, đảm bảo các giao dịch khách vãng lai hoặc đơn hàng không áp mã giảm giá luôn kết nối nội (`INNER JOIN`) thành công với bảng chiều trên công cụ BI.
   - **Phát hiện biến động bằng mã băm MD5 (`row_hash`)**: Đối với các thuộc tính cấu trúc cần lưu vết lịch sử (như danh mục/nhà cung cấp của sản phẩm, hạng thẻ của khách hàng, vị trí/chi nhánh công tác của nhân viên, thông tin cửa hàng), Spark tính chuỗi băm `md5(concat_ws('||', ...))`. Khi phát hiện mã băm của bản ghi nguồn khác với phiên bản hiện hành (`is_current = 1`), tiến trình đóng hiệu lực bản ghi cũ (`effective_to = timestamp_change`, `is_current = 0`) và cấp phát một khóa thay thế `Int64` tăng dần mới cho phiên bản hiện hành (`effective_from = timestamp_change`, `effective_to = NULL`, `is_current = 1`). Giá bán lẻ biến động theo ngày không đưa vào diện tách dòng SCD Type 2 của `DIM_PRODUCT` để tránh làm phình kích thước bảng chiều, mà được ghi nhận trực tiếp trên số đo giao dịch của `FACT_SALES` [1].

### 3.4.3. Hiện thực hóa 5 bảng Fact, tra cứu Point-in-Time và xử lý thành viên chiều bị cách ly

Quá trình tổng hợp năm bảng sự kiện tầng Gold từ tầng Silver Iceberg tuân thủ nghiêm ngặt hạt dữ liệu (grain) và tính toàn vẹn tham chiếu. Cơ chế phối hợp giữa hàm tra cứu khóa chiều `UtilsSpark.lookup_dim_key` và trình công bố nguyên tử `GoldPublish.py` được minh họa tại Hình 3.4.

![Hình 3.4: Tra cứu khóa chiều SCD Type 2 và công bố nguyên tử ClickHouse](Hình ảnh/Chuong_3/Hinh_3_4_SCD2_Lookup_Va_Atomic_Staging_Swap.png)
*Hình 3.4: Tra cứu khóa chiều SCD Type 2 và công bố nguyên tử ClickHouse*

Các giải thuật cốt lõi khi xây dựng bảng Fact bao gồm:

1. **Tra cứu khóa chiều đúng thời điểm sự kiện và mẫu hình Kimball Quarantined Dimension Member (`UtilsSpark.lookup_dim_key`)**:
   - Khác với cách nối đơn giản theo cờ `is_current = 1` (vốn làm sai lệch lịch sử các giao dịch quá khứ và dễ gây nhân bản dòng nếu lịch sử chiều có nhiều phiên bản), hàm `lookup_dim_key` đối chiếu thời điểm phát sinh sự kiện $T_{\text{event}}$ nằm trong nửa khoảng hiệu lực $[ \text{effective\_from}, \text{effective\_to} )$.
   - Nếu khóa tự nhiên trên giao dịch là `NULL` hợp lệ, hàm gán khóa thay thế bằng `0`. Nếu khóa tự nhiên khác `NULL` nhưng không tìm thấy bản ghi chiều khớp hiệu lực, hàm lập tức **ném ngoại lệ `ValueError` (Fail-fast)**, tuyệt đối không tự bịa khóa thay thế giả.
   - *Giải quyết xung đột thực chiến với vùng cách ly*: Trên tập dữ liệu thực nghiệm, có 73 khách hàng mua nhiều bị quy tắc `DQ_CUST_02` chặn lại ở vùng cách ly nên không có mặt trong `DIM_CUSTOMER`. Nếu để `BuildFactSales` ném lỗi cứng cho 73 mã khách hàng này, toàn bộ doanh thu bán hàng hợp lệ của siêu thị sẽ bị chặn xuất bản; ngược lại nếu tắt kiểm tra khóa ngoại thì hệ thống sẽ bỏ lọt lỗi mất danh mục thật. Tác giả đã hiện thực hóa chuẩn **Kimball Quarantined Dimension Member** [1]: đọc tập mã `customer_id` đang mang trạng thái `OPEN` từ `QuarantineStore.load_quarantined_source_ids("CUSTOMERS")` truyền vào tham số `allowed_missing_bks`. Chỉ những khóa ngoại có bằng chứng xác thực đang nằm trong diện cách ly mới được ánh xạ có kiểm soát về `customer_key = 0` kèm nhật ký cảnh báo, trong khi mọi lỗi thiếu khóa ngoại không rõ nguyên nhân khác vẫn bị chặn cứng bằng `ValueError`.
2. **Bảo toàn Nguồn sự thật duy nhất cho `FACT_PAYMENT` (`BuildFactPayment.py`)**: Luôn đọc trực tiếp toàn bộ `42.290` giao dịch từ bảng chuẩn `tcmart_catalog.default.ORDER_PAYMENT` (bao gồm cả giao dịch tiền mặt `CASH`, thanh toán điện tử, giao dịch đơn đang chờ `PENDING` và giao dịch thất bại `FAILED`), hoàn toàn tách độc lập khỏi bảng kết quả đối soát `payment_reconciliation`. Trong khi đó, `BuildFactSales.py` chỉ lọc nghiêm ngặt các đơn hàng đã hoàn tất (`Orders.status = 'COMPLETED'`) có giao dịch thanh toán thành công (`OrderPayment.status = 'SUCCESS'`, tương ứng `41.375` hóa đơn và `123.633` dòng sản phẩm).
3. **Kiểm toán 13 cột ca thu ngân (`BuildFactCashierShift.py`) và số dư điểm lũy kế (`BuildFactLoyalty.py`, `BuildFactInventory.py`)**:
   - `BuildFactCashierShift.py` chỉ tổng hợp doanh số tiền mặt (`cash_sales_gross`) từ các khoản thanh toán có `method_code = 'CASH'`, trạng thái `SUCCESS` thuộc đơn `COMPLETED` gắn với `shift_id`, từ đó tính `expected_cash = opening_cash + cash_sales_gross`, độ lệch `variance_amount = closing_cash - expected_cash` và phân loại cột `audit_status` thành 4 nhãn: `RISK_HIGH_SHORTAGE` (khi `variance_amount < -500.000 VNĐ`), `SHORTAGE` (`[-500.000, 0)`), `BALANCED` (`= 0`) và `SURPLUS` (`> 0`).
   - `BuildFactLoyalty.py` sử dụng hàm cửa sổ cộng dồn `SUM(points_change) OVER (PARTITION BY customer_id ORDER BY created_at, loyalty_history_id)` để tái tạo chính xác cột số dư lũy kế sau từng giao dịch (`points_balance`) cho `45.000` bản ghi biến động điểm.
   - `BuildFactInventory.py` xuất bản ảnh chụp tồn kho định kỳ (`9.800` dòng sạch) theo hạt `(date_key, store_key, product_key)` phục vụ phân tích tồn kho bán cộng.

### 3.4.4. Xuất bản nguyên tử không gián đoạn bằng bảng tạm và lệnh `EXCHANGE TABLES` (`GoldPublish.py`)

Nếu tiến trình nạp tầng Gold thực hiện lệnh `TRUNCATE TABLE` rồi mới ghi dữ liệu mới qua JDBC, người dùng khai thác Apache Superset đúng vào thời điểm nạp sẽ nhìn thấy doanh thu bằng `0`, và tệ hơn, nếu tiến trình Spark gặp lỗi ở phút thứ 10, kho dữ liệu Gold sẽ rơi vào trạng thái rỗng hoặc mất một nửa số liệu.

Mô-đun `src/shared/GoldPublish.py` loại bỏ hoàn toàn rủi ro này bằng giao thức **Công bố bảng tạm và Hoán đổi nguyên tử (Atomic Staging Swap)**:

```python
# Trích lược quy trình công bố nguyên tử một bảng Gold trên ClickHouse (GoldPublish.py)
stage_table = f"gold.{table_name}__stage_{uuid.uuid4().hex[:12]}"
ch_client.command(f"CREATE TABLE {stage_table} AS gold.{table_name}")
try:
    write_dataframe_to_clickhouse_jdbc(df, stage_table)
    # Cong tham dinh hau nap tren bang tam truoc khi cong bo
    stats = ch_client.query(
        f"SELECT count(), uniqExact({pk_col}), countIf(isNull({pk_col})) FROM {stage_table}"
    ).first_row
    total_rows, unique_keys, null_keys = stats
    if total_rows != expected_count or total_rows != unique_keys or null_keys > 0:
        raise ValueError(
            f"Tham dinh staging {stage_table} that bai: rows={total_rows}, "
            f"uniq={unique_keys}, nulls={null_keys}, expected={expected_count}"
        )
    # Hoan doi nguyen tu o muc metadata trong database Atomic cua ClickHouse
    ch_client.command(f"EXCHANGE TABLES gold.{table_name} AND {stage_table}")
finally:
    ch_client.command(f"DROP TABLE IF EXISTS {stage_table}")
```

Nhờ lệnh `EXCHANGE TABLES` trong database `Atomic` của ClickHouse chỉ hoán đổi con trỏ siêu dữ liệu giữa hai bảng trong vài mili-giây, các truy vấn BI luôn đọc được hoặc trọn vẹn phiên bản cũ, hoặc trọn vẹn phiên bản mới đã qua kiểm chứng `count() == uniqExact(pk_col)`. Đánh đổi kỹ thuật cần lưu ý là tính nguyên tử được đảm bảo ở phạm vi **từng bảng Gold riêng biệt**, chưa phải giao dịch phân tán đóng băng đồng thời cả 12 bảng trong cùng một xung nhịp đồng hồ.

---

## 3.5. Điều phối tự động hóa và Quản trị dữ liệu lỗi

### 3.5.1. Điều phối đường ống với khóa tệp độc quyền (`RunPosPipeline.py`) và thiết kế DAG trên Apache Airflow

Trên nền tảng **Apache Airflow 2.9.3** [12], hệ thống xây dựng hai đồ thị công việc (DAG) đặt tại `src/orchestration/dags/` với cấu hình `catchup = False`, `max_active_runs = 1` và cơ chế bắt sự kiện lỗi tập trung `Callbacks.py`:
1. **`tcmart_init_historical_load` (`DagInitHistorical.py`)**: Lập lịch chạy thủ công một lần (`schedule = None`) để khởi tạo toàn bộ lịch sử 16 bảng POS lên Bronze, làm sạch sang Silver và dựng mới trọn bộ 12 bảng tầng Gold.
2. **`tcmart_daily_incremental` (`DagDailyIncremental.py`)**: Lập lịch định kỳ hàng ngày (`@daily`), tổ chức thành chuỗi **4 tác vụ tuần tự nghiêm ngặt** nhằm vừa bảo đảm thứ tự phụ thuộc dữ liệu, vừa không cho phép nhiều tiến trình PySpark khởi chạy song song gây tràn hạn mức `2,50 GB` RAM của container Airflow:
   `run_pos_incremental` $\rightarrow$ `extract_fintech_settlement` $\rightarrow$ `reconcile_fintech_payments` $\rightarrow$ `maintain_quarantine_lifecycle`.

Để chống tuyệt đối hiện tượng hai phiên chạy (ví dụ một phiên nạp lịch sử và một phiên nạp tăng trưởng do kỹ sư kích hoạt tay) xâm phạm dữ liệu của nhau, trình điều phối `src/orchestration/RunPosPipeline.py` cài đặt lớp khóa tệp độc quyền cấp hệ điều hành (`fcntl.flock` trên tệp `/tmp/tcmart_pos_pipeline.lock`) bao trọn từ bước trích xuất đầu tiên đến khi bảng Gold cuối cùng hoán đổi xong [2]. Kiến trúc điều phối DAG và ứng dụng Java Data Steward được thể hiện tổng hợp tại Hình 3.5.

![Hình 3.5: Điều phối Airflow DAG tuần tự và kiến trúc ứng dụng Java 17 Data Steward](Hình ảnh/Chuong_3/Hinh_3_5_Airflow_DAG_Va_Java_Steward_Architecture.png)
*Hình 3.5: Điều phối Airflow DAG tuần tự và kiến trúc ứng dụng Java 17 Data Steward*

### 3.5.2. Hiện thực hóa ứng dụng quản trị ngoại lệ Java 17 Spring Boot Data Steward (`:8000`)

Ứng dụng web **Data Steward Portal** (`src/steward_app_java/`) được phát triển trên nền tảng **Java 17** và **Spring Boot 3**, tổ chức theo kiến trúc phân lớp rõ ràng gồm `QuarantineController.java`, `MinioService.java` và giao diện quản trị `index.html` / `main.js`. Ba cải tiến kỹ thuật cốt lõi đã được hiện thực hóa để đưa ứng dụng từ bản mẫu thử nghiệm lên mức vận hành thực chiến với hơn 50.000 bản ghi cách ly:

1. **Tối ưu truy cập tác nghiệp nội bộ, định danh người xử lý và giám sát sức khỏe (`/health`)**: Nhằm phục vụ thao tác rà soát nhanh trong mạng nội bộ Docker và trình diễn trực quan, giao diện chính tại cổng `:8000` cho phép truy cập trực tiếp vào bảng điều khiển nghiệp vụ (lớp chặn HTTP Basic được tinh giản ở phiên bản vận hành mới nhất), ghi nhận tường minh danh tính chuyên viên thao tác thông qua trường định danh gửi kèm tiêu đề `X-Steward-User`, đồng thời cung cấp điểm cuối `/health` trả trạng thái `{"status":"UP"}` (`HTTP 200`) cho cơ chế `healthcheck` tự động của Docker.
2. **Tổng hợp KPI và phân trang phía máy chủ kết hợp bộ đệm 30 giây (Server-Side Pagination & Caching)**: Trong thử nghiệm chịu tải thực tế khi vùng cách ly chứa hơn `50.000` bản ghi ngoại lệ, cách kết xuất toàn bộ danh sách vào một trang HTML duy nhất đã sinh ra phản hồi nặng `218,64 MB`, làm treo trình duyệt người dùng. Tác giả đã tái kiến trúc hoàn toàn `QuarantineController.java` và `MinioService.java`: toàn bộ thao tác tìm kiếm từ khóa (`q`), lọc theo bảng nguồn (`table`), lọc trạng thái (`status`), tính toán 4 thẻ chỉ số tổng hợp (Tổng bản ghi cách ly, Lỗi đối soát, Chờ kiểm tra lại, Số bảng ảnh hưởng) và cắt lát phân trang (`page`, mặc định `size = 20` dòng/trang, giới hạn `[1, 100]`) đều được thực thi phía máy chủ trên nền bộ đệm trong bộ nhớ có thời gian sống 30 giây. Ngay khi người dùng gửi bất kỳ quyết định xử lý nào, hệ thống tự động gọi `invalidateCache()` để làm mới tức thời số liệu. Giải pháp này thu gọn dung lượng trang HTML gần **2.000 lần** (từ `218,64 MB` xuống chỉ còn **`110,5 KB`**), rút thời gian phản hồi khi trúng bộ đệm xuống dưới `0,9 giây`.
3. **Cưỡng chế lý do giải trình và nhật ký kiểm toán bất biến (`append-only` Audit Trail)**: Máy chủ kiểm tra nghiêm ngặt trường lý do quyết định (`reason` không được rỗng, tối đa 300 ký tự; đối với thao tác sửa dữ liệu, chuỗi `newRawValue` phải phân tích được thành một đối tượng JSON hợp lệ qua thư viện Jackson, nếu vi phạm lập tức trả `HTTP 400`). Mọi quyết định đều không ghi đè lên tệp cũ mà được tuần tự hóa thành một đối tượng JSON bất biến riêng biệt tại đường dẫn `steward_decisions/<sha256_composite_key>/<epoch_ms>.json` trên MinIO, lưu giữ đầy đủ định danh người duyệt (`decided_by`), dấu thời gian (`decided_at`), dữ liệu gốc quan sát được và hành động đã chọn. Khi kết nối MinIO gặp sự cố, dịch vụ trả mã lỗi tường minh `HTTP 503` thay vì hiển thị dữ liệu giả.

*Bảng 3.3: Đặc tả các điểm cuối giao diện lập trình (REST Endpoints) của ứng dụng Data Steward*

| Phương thức & Đường dẫn | Cơ chế kiểm soát | Ràng buộc đầu vào bắt buộc | Xử lý nghiệp vụ & Tệp sinh ra trên MinIO | Mã phản hồi HTTP |
| :--- | :--- | :--- | :--- | :--- |
| `GET /health` | Docker Healthcheck | Không yêu cầu | Kiểm tra trạng thái sống của ứng dụng phục vụ giám sát container. | `200 OK` |
| `GET /?page=&size=&table=&q=` | Mạng nội bộ | `size` kẹp trong `[1, 100]` | Đọc `MinioService` (cache 30s), tính 4 thẻ KPI tổng và trả về đúng 1 trang HTML (~110,5 KB). | `200 OK` / `503` |
| `POST /api/edit` | `X-Steward-User` | `reason` khác rỗng; `newRawValue` là JSON Object hợp lệ | Ghi tệp quyết định `action="edit"` vào `steward_decisions/<sha256>/<ts>.json`; xóa cache; chờ Spark tái kiểm định. | `200 OK` / `400` / `503` |
| `POST /api/approve` | `X-Steward-User` | `reason` khác rỗng | Ghi tệp `action="ignore"` (Phê duyệt ngoại lệ kiểm toán); xóa cache; **không tự đẩy dữ liệu vi phạm vào Silver**. | `200 OK` / `400` / `503` |
| `POST /api/reject` | `X-Steward-User` | `reason` khác rỗng | Ghi tệp `action="reject"`; đóng vĩnh viễn bản ghi rác không thể khắc phục; xóa cache. | `200 OK` / `400` / `503` |

### 3.5.3. Tự động hóa khởi tạo và đóng gói bảng điều khiển Apache Superset (`superset-init.sh`)

Ở chặng cuối của kiến trúc phục vụ phân tích (Pha 3 — `make up-bi`), để bảo đảm toàn bộ hệ thống bảng điều khiển trực quan có thể tái tạo chính xác 100% trên bất kỳ máy trạm mới nào từ mã nguồn Git mà không cần cấu hình thủ công trên giao diện web, kịch bản khởi tạo `infra/bi/superset-init.sh` thực hiện chuỗi tác vụ tự động hóa hoàn chỉnh: nâng cấp lược đồ siêu dữ liệu (`superset db upgrade`), khởi tạo tài khoản quản trị từ biến môi trường một cách lũy đẳng, tự động nạp gói xuất bản `infra/bi/dashboards/tcmart_dashboards.zip` (chứa cấu hình của **4 Dashboard và 21 biểu đồ**, trong đó mọi nút biểu đồ trong cây bố cục `position_json` đều được gắn định danh `meta.uuid` đồng bộ để triệt tiêu lỗi tự nhân bản hàng giao diện), và cuối cùng cập nhật động chuỗi kết nối `CLICKHOUSE_URI` trỏ trực tiếp vào database `gold` trên container `tcmart-clickhouse:8123`.

---

## TÓM TẮT CHƯƠNG 3

Chương 3 đã trình bày toàn diện quá trình hiện thực hóa kỹ thuật hệ thống **TC MART Data Lakehouse** từ hạ tầng đến ứng dụng nghiệp vụ. Hệ thống đã giải quyết bài toán giới hạn bộ nhớ 16 GB RAM thông qua kiến trúc 7 container vận hành theo 3 pha trên mạng nội bộ thống nhất `tcmart-network`, nhúng PySpark `local[2]` kèm 6 thư viện JAR ngoại tuyến và quản trị bí mật chặt chẽ qua `.env`. Trên suốt hành trình dữ liệu, năm chốt chặn bảo đảm tính đúng đắn đã được cài đặt thành công: (1) trích xuất 16 bảng POS có dấu chốt lô nguyên tử `_BATCH_COMMITTED` và thu thập tệp sao kê có kiểm tra chữ ký MD5; (2) làm sạch bảo toàn ngữ nghĩa chi nhánh kết hợp cổng kiểm định chất lượng YAML và sổ cái cách ly Apache Iceberg có bảo trì vòng đời tự động `EXPIRED`/`OUTDATED`; (3) đối soát chéo thanh toán điện tử POS – Fintech loại bỏ triệt để giao dịch tiền mặt `CASH`; (4) mô hình hóa 12 bảng Galaxy Schema trên ClickHouse hỗ trợ SCD Type 2, tra cứu khóa theo thời điểm sự kiện kết hợp xử lý thành viên chiều bị cách ly và xuất bản không gián đoạn bằng `EXCHANGE TABLES`; cùng (5) điều phối tự động có khóa tệp độc quyền trên Airflow và ứng dụng Java 17 Spring Boot Data Steward lưu vết kiểm toán bất biến, phân trang máy chủ hiệu năng cao. Toàn bộ các thành phần hiện thực hóa này sẽ được đặt dưới sự kiểm chứng định lượng nghiêm ngặt tại Chương 4.
