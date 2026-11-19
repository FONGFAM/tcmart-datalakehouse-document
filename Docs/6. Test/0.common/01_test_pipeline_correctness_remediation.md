# 1. Kiểm thử sửa tính đúng đắn pipeline

- Plan: `Docs/4. Plan/0.common/0.7_plan_pipeline_correctness_remediation.md`.
- Ngày: 2026-10-21.
- Mọi dữ liệu integration được tạo trong database/bucket ngẫu nhiên và dọn sau test; không thay dữ liệu Gold/MinIO thật.

## 1.1. Cách chạy

```bash
make setup
make test
make compose-check
MAVEN_OPTS=-Dfile.encoding=UTF-8 mvn -f src/steward_app_java/pom.xml -Dsteward.build.directory=/tmp/tcmart-steward-validation verify
```

Integration cần MinIO/ClickHouse đã chạy và các connector JAR đúng phiên bản. Có thể lấy cache từ container Airflow hiện có:

```bash
docker cp tcmart-airflow:/home/airflow/.ivy2/jars /tmp/tcmart_connector_jars
LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 TCMART_RUN_INTEGRATION=1 TCMART_CONNECTOR_JARS=/tmp/tcmart_connector_jars TCMART_STEWARD_JAR=/tmp/tcmart-steward-validation/datasteward-0.0.1-SNAPSHOT.jar .venv/bin/python -m pytest tests/integration -v
```

Nếu chưa có cache JAR, tạo SparkSession với các package trong `src/shared/UtilsSpark.py` để resolver tải dependency trước. Test không tự cài hoặc bật/tắt container. Credential/endpoint đọc từ biến môi trường; mặc định tương thích `infra/.env.example`.

## 1.2. Kịch bản nghiệm thu

| Nhóm | Điều kiện cần xác nhận | Bằng chứng thực thi |
|---|---|---|
| POS | Mapping khớp 16 bảng; read lỗi phải fail; giữ Bronze cũ và chọn latest PK | `tests/unit/test_pos_pipeline.py` |
| DQ | Đơn 100.000 giảm 10.000, dòng net và trả 90.000 được chấp nhận; FAILED không tính thanh toán | `tests/unit/test_pos_pipeline.py` |
| Null | Null hoặc sai công thức dòng phải vào quarantine, không biến mất | `tests/unit/test_pos_pipeline.py` |
| Steward edit | Sửa phải validate lại; ignore/reject không cho dữ liệu lỗi vào Silver; quyết định cũ không ghi đè nguồn mới | Python POS tests và Java service tests |
| SCD2 | Phiên bản có khóa khác nhau, replay ổn định, lookup đúng biên thời gian và tương thích baseline cũ | `tests/unit/test_gold_pipeline.py` |
| Gold | Replay không nhân doanh thu; failed prepare không thay serving table | Unit Gold tests và `tests/integration/test_gold_live.py` |
| Inventory | Giữ ngày cũ, thay snapshot cùng ngày theo business grain; warehouse phải có mapping | `tests/unit/test_gold_pipeline.py` |
| Procurement | Đúng ngày/tất cả batch, chọn file sửa mới nhất; định dạng sai, quantity âm/null phải lỗi hoặc cách ly | `tests/unit/test_procurement_pipeline.py` |
| Iceberg | Replay MERGE không trùng; chuyển valid → invalid → corrected; snapshot open → resolved | `tests/integration/test_iceberg_live.py` |
| Portal thực | Đọc JSONL thật, edit/ignore/reject giữ sau reload, composite identity không ảnh hưởng bảng khác | `tests/integration/test_steward_live.py` |
| Điều phối | Full/daily không xen kẽ; lỗi bước trước dừng bước sau; có DIM_DATE/Inventory/Audit | `tests/unit/test_orchestration.py` và Airflow DagBag |

## 1.3. Giới hạn kiểm chứng

- Integration dùng dữ liệu synthetic trong MinIO/ClickHouse thật, không chạy lại toàn bộ POS hiện có.
- SQL Server nguồn phải được bật riêng trước nghiệm thu JDBC end-to-end. Đợt này không khởi động hoặc reseed nguồn thật.
- Công bố ClickHouse nguyên tử theo bảng, không theo toàn bộ nhóm fact/dimension.
- Lịch sử Gold cũ đã hỏng (trùng/overlap hoặc surrogate key không ánh xạ được) bị từ chối rõ ràng; cần kiểm kê và migration riêng thay vì tự xóa.

## 1.4. Kết quả thực tế

- Vòng đầu: 31 Python unit tests đạt; 13 Java tests đạt, executable JAR build thành công; ba Compose hợp lệ.
- Kết quả sau toàn bộ sửa đổi và integration được ghi bổ sung khi hoàn tất trong báo cáo Done.
- Vòng cuối: `pytest tests/unit`: **34 passed** (77,98 giây).
- Vòng cuối: opt-in `pytest tests/integration`: **8 passed** (94,93 giây), gồm 5 ClickHouse, 2 Iceberg/MinIO và 1 Java HTTP/MinIO.
- Java: **18 tests, 0 failures, 0 errors**; executable JAR build thành công tại `/tmp/tcmart-steward-validation/`.
- Airflow DagBag trong container hiện có: hai DAG, `import_errors = {}`.
- `make compose-check`, `node --check`, `bash -n`, `git diff --check`, `pip check`: đạt.
- Sau integration: không còn database `test_gold_*` hoặc bucket `tcmart-iceberg-test-*`/`tcmart-steward-test-*` do các test này tạo.
- Nghiệm thu bổ sung sau chốt dependency Airflow: Python unit **34 passed** (114,29 giây). Lượt integration đạt 5 ClickHouse + 1 Java HTTP/MinIO; 2 Iceberg gặp 403 và được chạy lại riêng, kết quả **2 passed** (87,57 giây). Không bỏ qua kiểm tra hoặc nuốt lỗi để làm test đạt.
- Build image `tcmart-airflow:remediation-test`: thành công; `pip check` trong image không còn conflict. Image dùng wheel PySpark 3.5.1 có sẵn trong cache qua mirror tạm; mirror đã được dừng và dọn.
- Smoke test trong container tạm: Spark 3.5.1 thực thi `range(3).count() == 3`, pandas 2.1.4, boto3 1.34.131: **PASS**. Container thử nghiệm tự xóa khi hoàn tất.
