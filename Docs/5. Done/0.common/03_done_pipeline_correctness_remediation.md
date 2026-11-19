# 1. Hoàn thành sửa tính đúng đắn pipeline

**Tác vụ:** PLAN-PIPELINE-CORRECTNESS-20261021.

- **Tên task:** Sửa luồng POS, DQ/quarantine, Gold/SCD2, Procurement, Data Steward và khả năng kiểm thử/tái lập.
- **Loại task:** `fixbug`.
- **Người thực hiện:** Codex.
- **Thời gian hoàn thành:** `2026-10-21 13:32` (Asia/Ho_Chi_Minh).
- **Trạng thái:** HOÀN THÀNH phạm vi code và nghiệm thu đã xác định; plan 11/11 checkbox.
- **Tham chiếu Nghiệp vụ:** `Docs/3. Business/0.common/01_business_pipeline_correctness_remediation.md`.
- **Tham chiếu Plan:** `Docs/4. Plan/0.common/0.7_plan_pipeline_correctness_remediation.md`.
- **Tham chiếu Test:** `Docs/6. Test/0.common/01_test_pipeline_correctness_remediation.md`.
- **Tham chiếu Diagram:** `Docs/1. Diagram/0.common/04_pipeline_correctness_remediation.mmd`.
- **Git Commit:** Chưa tạo commit; thay đổi ở working tree trên nền `3d42fd1`. Không có yêu cầu commit/push trong tác vụ.

## 1.1. Chi tiết thực hiện

### 1.1.1. POS và Silver

- Mapping JDBC khớp 16 tên bảng SQL Server, dùng chung hợp đồng trong `src/shared/pos_contract.py`.
- Hai extractor truyền lỗi nguồn/đích lên caller. Bronze lưu batch bất biến theo ngày, batch_id và thời điểm ingest; DQ đọc recursive, chọn phiên bản mới nhất theo PK.
- Daily hybrid: nguồn có updated_at đọc tăng dần; OrderDetail/OrderPayment/CashierShift được snapshot đầy đủ vì không có timestamp sửa đáng tin cậy.
- Sửa đối soát `total_amount = SUM(line_total)`, tổng giảm giá đầu phiếu bằng tổng giảm giá dòng, chỉ dùng thanh toán SUCCESS. PENDING/CANCELLED/REFUNDED không được tính doanh thu Gold.
- Null predicate được coi là lỗi; kiểm tra công thức dòng và PK. MERGE Silver, xóa phiên bản đã chấp nhận nếu phiên bản mới vi phạm DQ.
- Quarantine MERGE theo `(source_table, source_id, rule_code)`, trạng thái open/resolved; audit đếm entity thay vì đếm số rule vi phạm.

### 1.1.2. Gold và SCD2

- `src/shared/gold_publish.py`: ghi bảng staging, kiểm schema, row count, unique/null keys rồi `EXCHANGE TABLES` trong database Atomic. Lỗi prepare không xóa bảng đang phục vụ.
- SCD2 giữ lịch sử và dùng surrogate key riêng theo phiên bản; lookup Fact theo khoảng hiệu lực `[effective_from, effective_to)`.
- Chuẩn hóa baseline hash cũ, thêm loyalty_tier nullable khi nguồn chưa có; timestamp Product tính cả thay đổi Category/Supplier.
- Sales dùng gross từ quantity * unit_price, discount dòng và net từ line_total; không trừ giảm giá hai lần.
- Cashier chỉ dùng successful CASH trên đơn COMPLETED, công bố các ca đã đóng.
- Inventory giữ snapshot ngày cũ, upsert cùng ngày theo business grain. Không tự coi warehouse_id là store_id.
- DIM_DATE dùng publisher an toàn, không gọi Docker CLI trong job.

### 1.1.3. Data Steward và Procurement

- Java đọc snapshot JSONL xuất từ Iceberg, không đọc trực tiếp file dữ liệu Iceberg và không fallback mock khi kết nối lỗi.
- Quyết định sửa/bỏ qua/từ chối lưu riêng theo composite identity, có hiệu lực sau reload; original/observed payload ngăn quyết định cũ che hoặc ghi đè thay đổi nguồn mới.
- Edit phải qua DQ kiểm tra lại trước khi vào Silver. Ignore/reject không chấp nhận dữ liệu lỗi vào Silver.
- Controller/UI truyền đủ bảng, ID, rule; JSON serialize/validate bằng Jackson. Endpoint, credential và bucket cấu hình bằng env.
- Procurement kiểm tra cột thực sự được sử dụng, chọn đúng ngày/tất cả batch, đọc Bronze mặc định và chọn file sửa mới nhất theo tên. Chế độ `--source local` giữ khả năng dùng drop/archive.
- GRN upsert theo `(grn_number, line_no)`, header theo grn_number, audit theo audit_id. Lỗi lưu không bị nuốt; chỉnh valid → invalid → corrected được kiểm thử thật bằng Iceberg/MinIO.

### 1.1.4. Điều phối và môi trường

- Hai DAG gọi runner có shared file lock bao trọn lượt chạy; bỏ xóa Gold đầu DAG, thêm DIM_DATE, Inventory và Audit trong chuỗi thực thi.
- Compose truyền credential xuyên suốt; thêm readiness Postgres, giám sát scheduler và script khởi động fail rõ ràng.
- Makefile bỏ các tham chiếu tài nguyên không tồn tại; bootstrap không reseed database đã tồn tại.
- Dependency chung tương thích Airflow 2.9.3; Docker build bắt buộc `pip check`. Thêm `.dockerignore` và tùy chọn pip wheel mirror cho dependency lớn.

## 1.2. Kết quả nghiệm thu

| Kiểm tra | Kết quả |
|---|---|
| Python unit regression | 34/34 đạt sau chốt dependency |
| Java unit/controller/template | 18/18 đạt, không failures/errors |
| ClickHouse live staging/replay/failure preservation | 5/5 đạt trong database ngẫu nhiên riêng |
| Iceberg/MinIO MERGE, correction và snapshot resolution | 2/2 đạt khi chạy lại riêng |
| Java HTTP/MinIO persistence và composite identity | 1/1 đạt trong bucket ngẫu nhiên riêng |
| Maven executable JAR | BUILD SUCCESS tại `/tmp/tcmart-steward-validation/` |
| Ba Docker Compose | config validation đạt |
| Airflow DagBag | Hai DAG, import_errors rỗng |
| Airflow Docker image | Build thành công, pip check đạt |
| Spark trong image mới | Spark 3.5.1 thực thi range/count thành công |
| JS, shell syntax, git diff check, host pip check | Đạt |

- Một lượt nghiệm thu bổ sung gặp 403 tại hai ca Iceberg. Kiểm tra kết nối ký S3 sau đó trả 200 và chạy lại riêng đạt 2/2; không sửa code để bỏ qua lỗi. Chi tiết các vòng chạy được giữ trong Test/Plan.
- Các database/bucket thử nghiệm đã được dọn. HTTP mirror và container smoke tạm đã kết thúc.
- Tài liệu cũ và compiled artifacts Git theo dõi được giữ nguyên. Không restart bốn container dự án đang chạy.

## 1.3. Giới hạn và điều kiện sử dụng

- Chưa chạy JDBC end-to-end trên SQL Server hoặc replay toàn bộ dữ liệu POS thật. Không coi kết quả synthetic là nghiệm thu dữ liệu sản xuất.
- Công bố nguyên tử theo từng bảng Gold; không có giao dịch nguyên tử bao trọn mọi fact/dimension.
- Lịch sử SCD đã trùng/overlap, update sai thứ tự hoặc Inventory legacy có SK không ánh xạ được sẽ fail rõ ràng. Cần kiểm kê/migration riêng, không tự xóa lịch sử để làm pipeline xanh.
- `FACT_PAYMENT`, `FACT_LOYALTY`, nguồn mới, ML và dashboard mới nằm ngoài đợt sửa lỗi này.
- Image nghiệm thu mang tag `tcmart-airflow:remediation-test`; dịch vụ đang chạy chưa được triển khai lại bằng image mới.

## 1.4. Rollback

- Xem `git diff` và danh sách file mới trước khi hoàn tác; đối chiếu baseline `3d42fd1`.
- Chỉ hoàn tác các thay đổi thuộc đợt này, không dùng `git reset --hard` hoặc `git clean` khi có công việc mới của người dùng.
- Không cần rollback dữ liệu thật vì tác vụ không replay/migration kho thật. Không chạy lại seed SQL để rollback.
