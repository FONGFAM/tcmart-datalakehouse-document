# TC MART Data Lakehouse - System Evaluation Report

> Date: 2026-11-03
> Reviewer: Senior Data Engineer / Data Platform Reviewer
> Scope: repository hiện tại, toàn bộ local branch và remote branch đang có
> Constraint: không sửa hoặc xóa tài liệu/code hiện có; chỉ tạo báo cáo này

## 1. Executive Summary

Hệ thống có nền tảng kiến trúc đúng hướng cho một retail lakehouse: SQL Server
POS, MinIO Bronze, Spark/Iceberg Silver, ClickHouse Gold, Airflow và Data
Steward. Năm nhóm pipeline nghiệp vụ đã được phát triển trên các branch riêng:
Retail POS, External Rates & Weather, E-commerce, Fintech Settlement và
Procurement/Warehouse.

Kết quả xác minh trên branch hiện tại:

- Unit tests: **47 passed**
- Python compile: **PASS**
- Docker Compose syntax/config: **3/3 PASS**
- Integration tests: **không có test nào chạy** (exit code 5)
- Live connectivity/integration: **BLOCKED/NOT TESTED** vì stack dịch vụ chưa
  được khởi động trong phiên đánh giá

Kết luận production: **NO-GO**. Code có thể tiếp tục phát triển/demo, nhưng
chưa đủ bằng chứng để phát hành production vì còn lỗi liên kết Makefile/README,
credential hard-code, exception làm mất lỗi pipeline, thiếu integration coverage
trên branch hiện tại và các branch tính năng chưa được hợp nhất.

## 2. Phạm vi và branch baseline

Đã kiểm tra 16 ref Git gồm branch local, remote branch và symbolic remote alias.
Các branch tính năng có nội dung chính:

| Branch/ref | Nội dung |
|---|---|
| `main` | Nền retail POS lakehouse |
| `feature/retail-source` | Chuẩn hóa source POS/PascalCase |
| `feature/multi-source-expansion` | Business spec đa nguồn |
| `feature/external-rates-api` | Tỷ giá/thời tiết và FX audit |
| `feature/ecommerce-nosql` | JSONL events, flattening, Customer 360 |
| `feature/fintech-settlement` | VNPay/MoMo settlement |
| `feature/procurement-warehouse` | GRN Excel, warehouse audit, inventory |
| `feature/test-suite` | Test suite mở rộng, branch hiện tại |
| `origin/retail-source` | POS hardening và Java Steward |
| `origin/feature/procurement-warehouse` | Bản remote đầy đủ nhất, có live tests, Java Steward và remediation |

Baseline tham khảo tốt nhất là `origin/feature/procurement-warehouse` vì có 124
tracked files, requirements, pipeline runner, shared contracts, Java Steward và
unit/live test sources. Tuy nhiên ref này chưa được merge vào `main` và đang
track build output trong `src/steward_app_java/target/classes/`.

## 3. Kiến trúc thực tế

```text
SQL Server POS
  -> ExtractPosToRaw / ExtractPosIncremental
  -> MinIO Bronze
  -> CleanseAndValidateData + Iceberg Silver
  -> quarantine_records / reconciliation
  -> BuildDimensions + BuildFact*
  -> ClickHouse Gold
  -> Airflow DAGs
  -> BI / Data Steward
```

Các nguồn mở rộng dùng cùng ý tưởng Bronze/Silver/Gold nhưng hiện nằm trên các
branch khác nhau, chưa có một branch tích hợp đầy đủ cả năm nhóm ETL.

## 4. Pipeline và DAG inventory

### 4.1 Năm nhóm ETL

| Pipeline | Extract/Input | Transform/DQ | Gold/output | Trạng thái source |
|---|---|---|---|---|
| Retail POS | SQL Server 16 bảng | cleansing, DQ, reconciliation | dimensions, sales, cashier shift | Có trên `main`/current |
| External Rates & Weather | JSON drop | JSON validation, FX/weather audit | market dimension | Có trên external-rates |
| E-commerce | JSONL app events | flatten, phone normalization, dedup | Customer 360/online sales | Có trên ecommerce |
| Fintech Settlement | VNPay/MoMo CSV | checksum, reconciliation | payment fact | Có trên fintech |
| Procurement/Warehouse | GRN Excel + audit CSV | receipt/SLA/variance | inventory fact | Có trên procurement |

### 4.2 Hai DAG POS

`DagInitHistorical.py`:

- `extract_full`
- `truncate_clickhouse_facts`
- `data_quality_and_reconciliation`
- `load_dimensions`
- `load_fact_sales`
- Schedule `@once`, `catchup=False`, retry 1 lần

`DagDailyIncremental.py`:

- `extract_incremental`
- `delete_clickhouse_partition`
- `data_quality_and_reconciliation`
- `load_dimensions`
- `load_fact_sales`
- Schedule `@daily`, `catchup=False`, retry 1 lần

Hai DAG có dependency tuyến tính rõ ràng. Tuy nhiên các pipeline mở rộng chưa
được biểu diễn đầy đủ trong DAG hiện tại.

## 5. Kết quả kiểm thử

### 5.1 Test execution matrix

| Check | Result | Evidence |
|---|---|---|
| `python -m pytest tests\unit -q` | PASS | 47 passed |
| `python -m pytest tests -q` | PASS | 47 passed |
| `python -m compileall -q src tests` | PASS | exit 0 |
| `docker compose config` - sources | PASS | exit 0 |
| `docker compose config` - lakehouse | PASS | exit 0 |
| `docker compose config` - BI | PASS | exit 0 |
| `python -m pytest tests\integration -q` | NOT TESTED | no tests ran, exit 5 |
| SQL Server/MinIO/Spark/Iceberg/ClickHouse live connection | BLOCKED | services chưa chạy |
| Airflow DAG import/runtime | BLOCKED | Airflow package/service chưa được chạy |
| Full end-to-end replay/idempotency | BLOCKED | chưa có live data stack |

### 5.2 Unit test coverage đã chứng minh

Các test hiện tại kiểm tra được:

- DQ YAML tồn tại, cú pháp, cấu trúc rule và duplicate code.
- CSV/JSONL/Excel/JSON input validation.
- Checksum tampering.
- FX variance classification.
- JSON flattening safety và duplicate events.
- Phone normalization.
- Receipt balance/SLA.
- Fintech reconciliation và discount allocation.
- Generator schema/value constraints.

Các test này chứng minh logic helper/validation, chưa chứng minh toàn bộ
Spark/Iceberg/ClickHouse/Airflow runtime.

## 6. Đánh giá Data Quality

### 6.1 Rule DQ hiện tại

File [config_data_quality.yml](src/shared/config_data_quality.yml) có:

- 9 nhóm bảng: Product, Store, Customers, Order Detail, Orders,
  Order Payment, Inventory, Price Book và các rule tương ứng.
- 13 rule DQ cấu hình.
- 1 cross-table reconciliation: order total, detail total và payment total.
- Tổng lõi: **14 kiểm tra** nếu tính 13 row-level rules + 1 reconciliation.

### 6.2 Điểm tốt

- Rule được cấu hình ngoài code bằng YAML.
- Có primary key cho từng rule.
- Record fail được đưa vào quarantine.
- Có deduplication trước khi ghi Silver.
- Có đối soát liên bảng sau khi xử lý các bảng nguồn.

### 6.3 Rủi ro

- `process_table_dq`, `process_passthrough_table` và
  `run_cross_table_reconciliation` bắt `Exception`, chỉ log rồi tiếp tục.
  Điều này có thể làm Airflow task kết thúc với exit code 0 dù DQ bị lỗi.
- Reconciliation xóa record lỗi khỏi ba bảng Silver; đây là hành vi phá hủy
  cần transaction/audit/rollback rõ ràng hơn.
- DQ config mới tập trung POS; các nguồn mở rộng dùng validation riêng trên
  branch khác, chưa có unified DQ contract.

## 7. Đánh giá từng pipeline

| Pipeline | Input/schema | Validation | Transform/load | Idempotency | Kết quả |
|---|---|---|---|---|---|
| Retail POS | Có 16 bảng và JDBC extract | Có DQ YAML | Có Silver/Gold jobs | Có overwrite/partition delete thiết kế | PARTIAL |
| External Rates | JSON dict + filename date | Có syntax validation | Có Bronze archive + MarketDim | Archive hỗ trợ tránh xử lý lại | PARTIAL |
| E-commerce | JSONL event shape | Có validation/flatten tests | Có flatten + Customer 360 | Có dedup event logic | PARTIAL |
| Fintech | CSV header/checksum | Có unit validation | Có reconciliation/payment fact | Có thiết kế split-tender matching | PARTIAL |
| Procurement | Excel 2 sheet + CSV | Có validation | Có receipt/inventory logic | Chưa live verify | PARTIAL |

`PARTIAL` nghĩa là logic/source/test tồn tại, nhưng chưa có live end-to-end
evidence trên stack đang chạy.

## 8. Đánh giá hạ tầng

### 8.1 Đã xác minh

- Ba Docker Compose file parse/config thành công.
- Có resource limits cho một số service, phù hợp chủ trương phased startup.
- Có healthcheck cho SQL Server, MinIO và ClickHouse.
- Có volume cho database/object storage/log.

### 8.2 Chưa đạt hoặc chưa chứng minh

- Makefile gọi `infra/streaming/docker-compose.yml` nhưng file không tồn tại ở
  branch hiện tại.
- Makefile gọi `requirements.txt`, `src/processing/`,
  `src/generator/main.py`, `src/generator/dirty/inject_errors.py` và
  `src/orchestration/plugins/`; các path này không tồn tại ở branch hiện tại.
- README mô tả `ingestion/` và `processing/`, trong khi tree hiện tại chủ yếu
  dùng `jobs/`, `generator/`, `shared/`, `orchestration/`.
- `up-sources` mô tả MSSQL + Postgres + MinIO, nhưng compose hiện tại chỉ định
  nghĩa MSSQL và MinIO.
- Network/DNS liên service và khả năng mount thực tế chưa được live verify.

## 9. Security review

### HIGH

Credential mặc định/hard-coded xuất hiện trong source và compose:

- SQL Server: `ExtractPosToRaw.py` dòng 22 và 76.
- MinIO: `ExtractPosToRaw.py` dòng 28-29, `UtilsSpark.py` dòng 28-29,
  `steward_app/main.py` dòng 34-35.
- ClickHouse: `UtilsSpark.py` dòng 60.
- Airflow admin: `infra/lakehouse/docker-compose.yml` dòng 69.
- Superset admin/secret: `infra/bi/docker-compose.yml` dòng 17-19.

Đây là mật khẩu demo nhưng vẫn cần loại khỏi runtime code và thay bằng secret
injection trước production.

### MEDIUM

- Data Steward cũ fallback sang mock data khi MinIO lỗi
  (`src/steward_app/main.py` dòng 74-75), có thể che giấu outage.
- `superset-init.sh` dùng `|| true`, có thể làm bước tạo admin thất bại nhưng
  script vẫn thành công.

## 10. Các issue theo severity

| ID | Severity | File/line | Mô tả | Tác động | Cách tái hiện | Khuyến nghị |
|---|---|---|---|---|---|---|
| LKH-001 | HIGH | `src/jobs/extract/ExtractPosToRaw.py:91-92` | Lỗi từng bảng chỉ log, không raise/exit fail | DAG có thể thành công khi thiếu bảng Bronze | Làm SQL Server fail một bảng rồi chạy job | Collect errors và raise sau vòng lặp |
| LKH-002 | HIGH | `src/jobs/transform/CleanseAndValidateData.py:137-138,169-170,232-233` | DQ/pass-through/reconciliation nuốt exception | DQ failure thành success-shaped task | Làm Iceberg read/write hoặc SQL fail | Raise exception sau khi log, trả exit code non-zero |
| LKH-003 | HIGH | `src/jobs/extract/ExtractPosIncremental.py:139-140` | Incremental extraction nuốt lỗi bảng | Mất dữ liệu tăng dần nhưng DAG vẫn tiếp tục | Làm JDBC query fail | Fail fast hoặc aggregate failure |
| LKH-004 | HIGH | `src/jobs/extract/ExtractPosToRaw.py:22-29` | JDBC/MinIO credential hard-code | Credential leak và khó rotate | Đọc source/config | Dùng environment/secret manager, không fallback production |
| LKH-005 | HIGH | `infra/lakehouse/docker-compose.yml:69` | Airflow tạo admin bằng password cố định | Admin takeover nếu expose port | Inspect compose config | Secret injection và bootstrap idempotent |
| LKH-006 | MEDIUM | `Makefile:54,100,106,110,122` | Nhiều target tham chiếu path không tồn tại | Onboarding/deployment thất bại | Chạy từng Make target | Đồng bộ Makefile với tree hoặc bổ sung artifact |
| LKH-007 | MEDIUM | `README.md:30-58` | README mô tả layout/service không còn khớp | Người vận hành chạy sai | So sánh README với `git ls-files` | Cập nhật tài liệu trong một change được phê duyệt |
| LKH-008 | MEDIUM | `tests/integration/` current branch | Không có integration test thực thi | Không chứng minh kết nối/data contract runtime | `pytest tests\integration -q` | Thêm smoke tests có service fixture/CI |
| LKH-009 | MEDIUM | `src/jobs/transform/CleanseAndValidateData.py:215-226` | Reconciliation xóa Silver trực tiếp sau khi ghi quarantine | Khó rollback, nguy cơ mất dữ liệu khi partial failure | Lỗi giữa các lệnh DELETE | Transactional strategy, immutable quarantine, replay |
| LKH-010 | LOW | remote `origin/feature/procurement-warehouse` | Track `target/classes/*.class` | Repository phình và artifact drift | `git ls-tree` remote ref | Ignore/remove build output |

## 11. Ma trận PASS/FAIL/BLOCKED/NOT TESTED

| Hạng mục | Trạng thái |
|---|---|
| Python syntax/compile | PASS |
| Unit logic/validation tests | PASS |
| Compose parse/config | PASS |
| Static branch inventory | PASS |
| DQ rule structure | PASS |
| Airflow source structure | PASS |
| Makefile operational completeness | FAIL |
| Documentation/code path consistency | FAIL |
| Secret management | FAIL |
| Integration test execution current branch | NOT TESTED |
| SQL Server live extraction | BLOCKED |
| MinIO Bronze write/read | BLOCKED |
| Iceberg Silver MERGE/DELETE | BLOCKED |
| ClickHouse Gold load/query | BLOCKED |
| Airflow scheduler/task runtime | BLOCKED |
| Data Steward live API | BLOCKED |
| End-to-end replay/idempotency | BLOCKED |

## 12. Điểm kiến trúc

| Tiêu chí | Điểm /10 | Nhận xét |
|---|---:|---|
| Data ingestion | 7 | Nhiều input type và extractor rõ ràng |
| Bronze layer | 7 | MinIO/raw/partition/archive có thiết kế |
| Silver layer | 6 | Có cleansing/DQ/Iceberg nhưng chưa live verify |
| Gold layer | 7 | Có dimensions/facts và ClickHouse DDL |
| Data quality | 7 | 13 rules + reconciliation + unit tests |
| Orchestration | 5 | Có 2 DAG nhưng error propagation còn rủi ro |
| Observability | 4 | Logging có, metrics/alerting chưa đủ |
| Security | 3 | Hard-coded/default credentials |
| Testing | 6 | Unit tốt; integration/live chưa chứng minh |
| Maintainability | 5 | Branch/file naming và docs/config còn lệch |
| Scalability | 6 | Partitioning/resource limits có, multi-source chưa hợp nhất |
| Documentation | 6 | Nhiều tài liệu nhưng có drift và hai layout |

**Điểm trung bình: 5.75/10**

## 13. Top 10 việc cần ưu tiên

1. Loại hard-coded/default credentials khỏi runtime code và compose production.
2. Sửa mọi job để raise/exit non-zero khi extract, DQ hoặc reconciliation lỗi.
3. Chọn một integration branch dựa trên `origin/feature/procurement-warehouse`.
4. Hợp nhất năm pipeline vào contract/orchestration strategy duy nhất.
5. Đồng bộ `Makefile`, README, requirements và layout thật.
6. Bổ sung integration smoke tests chạy được trong CI/Docker.
7. Chạy live test SQL Server → MinIO → Iceberg → ClickHouse.
8. Thiết kế transaction/replay cho reconciliation và quarantine.
9. Bổ sung metrics, alerting, row counts, rejected counts và freshness SLA.
10. Loại `target/classes` và các build artifact khỏi Git.

## 14. Production Go/No-Go

**NO-GO hiện tại.**

Lý do chính:

1. Chưa có bằng chứng live end-to-end.
2. Integration suite hiện tại không chạy test nào.
3. Có nhiều credential hard-coded/default.
4. Một số lỗi runtime bị log rồi bỏ qua, có thể tạo pipeline success giả.
5. Makefile/README tham chiếu path không tồn tại.
6. Các pipeline mở rộng chưa hợp nhất thành một release branch.

Điều kiện tối thiểu để chuyển sang GO:

- Unit + integration + live smoke tests pass từ clean checkout.
- Không còn secret production trong source/default compose.
- Job thất bại phải trả exit code non-zero và Airflow phải bắt được.
- Đã kiểm tra replay cùng ngày và xác nhận row count không nhân đôi.
- Đã chọn và tag một baseline release duy nhất.

## 15. Kết luận

TC MART Data Lakehouse có thiết kế nền tảng tốt và bằng chứng unit test đáng tin
cho các validation/helper logic. Tuy nhiên trạng thái hiện tại phù hợp với
development/demo hoặc integration hardening, chưa phù hợp production. Ưu tiên
cao nhất là hợp nhất baseline, sửa error propagation và secrets, sau đó chạy
đầy đủ live integration trên Docker stack.
