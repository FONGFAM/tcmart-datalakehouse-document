# Đánh giá Chương 2 về nghiệp vụ và thiết kế hệ thống TC MART Data Lakehouse

- **Ngày đánh giá:** 20/11/2026.
- **Tài liệu được đánh giá:** [02_Chuong_2_Nghiep_Vu_Va_Thiet_Ke_He_Thong.docx](02_Chuong_2_Nghiep_Vu_Va_Thiet_Ke_He_Thong.docx).
- **Nguồn đối chiếu:** mã nguồn và cấu hình trong `project/tcmart_datalakehouse/`, nằm cùng cấp với kho `document/`.
- **Phạm vi:** nội dung trích xuất toàn bộ Chương 2, 13 hình nhúng trong Word và các module liên quan được kiểm tra bằng đọc mã nguồn.
- **Giới hạn:** chưa chạy kiểm thử hoặc hệ thống thực tế trong lượt đánh giá; chưa render toàn bộ trang Word để xác nhận ngắt trang, kích thước chữ và bố cục khi in. Có mã nguồn không đồng nghĩa chức năng đã được kiểm thử thành công.

## 1. Kết luận đánh giá

Chương 2 có khung trình bày phù hợp cho đồ án kỹ thuật dữ liệu: khảo sát nghiệp vụ, yêu cầu chức năng, tác nhân, Use Case, nguồn dữ liệu, kiến trúc Medallion, Quarantine và mô hình đa chiều. Các bài toán được chọn có giá trị thực tiễn trong bán lẻ đa kênh.

Tuy nhiên, chưa nên dùng nguyên trạng làm bản báo cáo cuối cùng. Tồn tại những khác biệt đáng kể giữa mô tả nghiệp vụ, bảng đặc tả, sơ đồ và mã nguồn hiện tại. Những sai khác quan trọng nhất liên quan đến mô hình Gold, việc sử dụng Soda Core, cơ chế Ignore Rule, chiến lược nạp Gold và mức độ triển khai phân quyền.

Hướng xử lý phù hợp là giữ cấu trúc chương, xác định rõ phạm vi hệ thống, đồng bộ nội dung kỹ thuật và hoàn thiện chuỗi truy vết từ yêu cầu đến tiêu chí nghiệm thu trước khi chỉnh hình thức.

## 2. Quy ước mức độ và trạng thái

| Mức độ | Ý nghĩa |
|---|---|
| P0 | Cần sửa trước khi hoàn thiện báo cáo vì ảnh hưởng bản chất thiết kế hoặc tính đúng đắn của kết luận. |
| P1 | Cần bổ sung hoặc thống nhất để thiết kế đủ rõ và có thể kiểm chứng. |
| P2 | Cần cải thiện cách diễn đạt, hình minh họa và khả năng đọc. |

Mỗi chức năng cần được xác định theo một trong bốn trạng thái: **đề xuất**, **đã thiết kế**, **đã triển khai**, **đã kiểm thử**. Không dùng bằng chứng ở trạng thái trước để khẳng định trạng thái sau.

## 3. Đánh giá hình phân quyền bốn tầng

### 3.1. Mức độ phù hợp với mục 2.1.2

Hình 2.1 phù hợp về chủ đề với mục phân tích tác nhân và phân quyền. Tuy nhiên, hình chưa đủ căn cứ để được trình bày như cơ chế kiểm soát đã triển khai đầy đủ.

Ba tầng đầu mô tả xác thực, phạm vi dữ liệu và quyền theo vai trò. Tầng cuối mô tả điều kiện thao tác theo trạng thái bản ghi và dấu vết kiểm toán, thuộc kiểm soát nghiệp vụ. Có thể kết hợp các nội dung này, nhưng tên “Mô hình kiểm soát truy cập và thao tác dữ liệu” phản ánh phạm vi chính xác hơn “Phân quyền bốn tầng”.

### 3.2. Các điểm cần sửa

| Vấn đề | Nhận xét | Đề xuất | Ưu tiên |
|---|---|---|---|
| Xác thực tập trung JWT/token | Chưa xác định đơn vị cấp token, nơi kiểm tra token và cách áp dụng xuyên các dịch vụ. Chưa tìm thấy phần triển khai tương ứng trong ứng dụng Java đã kiểm tra. | Ghi là đề xuất nếu chưa triển khai; mô tả kiến trúc xác thực nếu giữ trong phạm vi thiết kế. | P0 |
| Giới hạn theo chi nhánh | Chưa làm rõ ánh xạ tài khoản–chi nhánh và nơi thực thi bộ lọc dữ liệu. | Bổ sung chính sách và cơ chế thực thi; tránh thể hiện như tính năng hiện có khi chưa có bằng chứng. | P1 |
| Điều kiện bản ghi PENDING | Cần thống nhất với trạng thái thực tế và quy trình lưu quyết định trong code. | Tách quyền thao tác khỏi điều kiện nghiệp vụ cho phép thao tác. | P1 |
| Bằng chứng đăng nhập | UC03 có bước đăng nhập nhưng mã Java đã kiểm tra chưa thể hiện chức năng xác thực tương ứng. | Phân biệt yêu cầu đề xuất và luồng hiện thực. | P0 |
| Bố cục hình | Hình dài, nhiều khoảng trắng; khi thu nhỏ để chèn trang dọc sẽ khó đọc. | Dùng ma trận vai trò × chức năng × phạm vi dữ liệu, kết hợp sơ đồ ngắn gọn nếu cần. | P2 |

**Tên hình đề xuất nếu giữ ở mức định hướng:** “Hình 2.1. Mô hình đề xuất kiểm soát truy cập và thao tác dữ liệu”.

## 4. Đánh giá mô tả nghiệp vụ

### 4.1. Điểm phù hợp

- Đã lựa chọn các bài toán có liên hệ với dữ liệu bán lẻ: thanh toán nhiều phương thức, kiểm toán ca thu ngân, nhập kho và kiểm kê, đối soát POS–Fintech.
- Đã mô tả nhiều định dạng nguồn, gồm cơ sở dữ liệu quan hệ, Excel, CSV và JSON Lines.
- Đã đưa ra các quy tắc số học và dữ liệu mẫu để hỗ trợ giải thích quy trình xử lý.
- Đã xác định vai trò Data Steward trong xử lý dữ liệu ngoại lệ.

### 4.2. Những điểm cần điều chỉnh

| Vị trí | Phát hiện | Hướng chỉnh sửa | Ưu tiên |
|---|---|---|---|
| 2.1.1 | Dùng “khảo sát thực tế”, “thường xuyên phát sinh” nhưng chưa nêu phương pháp và bằng chứng khảo sát. | Bổ sung nguồn khảo sát hoặc xác định đây là bối cảnh nghiệp vụ mô phỏng. | P1 |
| 2.1.1 | Khẳng định thay thế hoàn toàn các silo dữ liệu. | Mô tả hệ thống tích hợp dữ liệu phục vụ phân tích; các hệ thống nguồn vẫn tiếp tục vận hành. | P1 |
| 2.1.1 | Khẳng định bảo toàn tuyệt đối dòng tiền. | Đổi thành hỗ trợ đối soát, phát hiện sai lệch và cung cấp bằng chứng cho quá trình xác minh. | P1 |
| 2.2.3 | Diễn giải chênh lệch tiền mặt âm thành thất thoát và quy trách nhiệm ngay. | Gọi là thiếu tiền cần xác minh; phân biệt dấu hiệu, nguyên nhân và kết luận kiểm toán. | P1 |
| 2.2.3 | Gọi giao dịch không có trong sao kê là giao dịch xuất khống. | Bổ sung khả năng dữ liệu đến muộn, khác kỳ quyết toán và sai mã tham chiếu trước khi kết luận. | P1 |
| 2.1.2 | Gộp đối soát công nợ nhà cung cấp với SLA giao hàng. | Tách công nợ và hiệu quả giao nhận; xác định dữ liệu và chỉ số tương ứng. | P1 |
| Split-tender | Chưa phân biệt voucher giảm giá và phương tiện thanh toán. | Xác định voucher làm giảm số tiền phải trả hay là công cụ thanh toán; tránh tính trùng. | P0 |

### 4.3. Lỗi số liệu trong ví dụ đơn hàng online

Ví dụ JSON tại mục 2.2.2 có hai dòng hàng:

- `3 × 32.000 = 96.000` đồng.
- `2 × 380.000 = 760.000` đồng.

Tổng tiền dòng hàng là **856.000 đồng**, trong khi `total_amount` ghi **1.381.000 đồng**. Nếu đây là mẫu hợp lệ, cần sửa tổng tiền hoặc giải thích thành phần bổ sung. Nếu là mẫu lỗi chủ đích, phải gắn nhãn và nêu kết quả DQ mong đợi.

### 4.4. Giới hạn của bài toán SLA nhà cung cấp

Dữ liệu GRN hiện hỗ trợ đánh giá số lượng đặt, số lượng giao, số lượng được chấp nhận và bị từ chối. Để đánh giá giao hàng đúng hạn, thiết kế cần có ngày hoặc thời điểm cam kết giao hàng và quy tắc xử lý giao từng phần.

Cần định nghĩa chỉ số theo số phiếu, số lượng hay giá trị hàng; đồng thời phân biệt mức đáp ứng số lượng, chất lượng nghiệm thu và mức độ đúng hạn.

## 5. Đánh giá phân tích yêu cầu và Use Case

### 5.1. Thiếu chuỗi truy vết

Chương đã có BFD, Use Case và bảng đặc tả, nhưng chưa liên kết đủ rõ theo chuỗi:

**Bài toán kinh doanh → yêu cầu → dữ liệu đầu vào → quy tắc xử lý → bảng đích → báo cáo → tiêu chí nghiệm thu.**

Nên bổ sung ma trận truy vết để mỗi yêu cầu có mã định danh, dữ liệu chứng minh, đầu ra và điều kiện đánh giá hoàn thành.

### 5.2. Những điểm cần sửa trong sơ đồ

| Hình | Phát hiện | Đề xuất |
|---|---|---|
| 2.3–2.5 | Ranh giới hệ thống và vị trí của Airflow/PySpark như tác nhân chưa được giải thích nhất quán. | Xác định đang mô hình hóa toàn hệ thống hay từng phân hệ; chỉ đặt tác nhân ngoài ranh giới đang xét. |
| 2.4 | Các nguồn cùng include “Ghi nhận Raw Parquet”, trong khi dữ liệu file có thể được giữ nguyên định dạng tại Bronze. | Đổi thành “Lưu dữ liệu thô vào Bronze”, mô tả riêng định dạng theo nguồn. |
| 2.5 | Chỉnh sửa dữ liệu include phê duyệt Ignore Rule, khiến hai hành động bị hiểu là luôn phụ thuộc nhau. | Tách sửa dữ liệu và ghi quyết định ngoại lệ; mô tả hậu điều kiện riêng. |
| 2.5 | Quan hệ extend giữa kiểm tra DQ và cách ly cần rà lại theo ý nghĩa UML. | Nếu cách ly là nhánh mở rộng có điều kiện của kiểm tra DQ, hướng extend phải từ hành vi mở rộng tới Use Case cơ sở. |
| 2.12 | Gộp thao tác xóa phân vùng với công bố dữ liệu an toàn. | Đồng bộ sơ đồ với cơ chế staging và EXCHANGE TABLES thực tế. |
| 2.13 | Trộn đối soát thanh toán, chênh lệch két và tỷ giá trong cùng nhánh xử lý. | Tách các quy tắc theo dữ liệu, khóa đối soát và kết quả riêng. |

### 5.3. Hoàn thiện đặc tả Use Case

Các đặc tả cần phân biệt tác nhân khởi tạo, tác nhân giám sát và thành phần nội bộ thực thi. Cần bổ sung xử lý dữ liệu đến muộn, chạy lại, lỗi đọc nguồn và lỗi công bố dữ liệu. Với Use Case nghiệp vụ, nên thể hiện kết quả mà người dùng cần trước khi mô tả chi tiết tên script và lệnh kỹ thuật.

## 6. Sai khác giữa thiết kế và mã nguồn

Các đường dẫn dưới đây được tính từ gốc `project/tcmart_datalakehouse/`.

| Nội dung trong Word | Kết quả đối chiếu | Bằng chứng chính | Ưu tiên |
|---|---|---|---|
| Gold có FACT_ORDER_PAYMENT, FACT_INVENTORY_SNAPSHOT, FACT_DAILY_RECONCILIATION. | DDL hiện có FACT_PAYMENT, FACT_INVENTORY, FACT_LOYALTY, FACT_SALES và FACT_CASHIER_SHIFT. | `infra/lakehouse/clickhouse/01_tao_bang_kho_du_lieu_gold.sql` | P0 |
| Khóa chiều dùng hậu tố `_sk`. | DDL/code dùng các khóa như `store_key`, `product_key`, `customer_key`. | DDL Gold và `src/jobs/load_gold/BuildDimensions.py` | P1 |
| Các Fact phân vùng tháng. | DDL đã kiểm tra chưa có các PARTITION BY như bảng đặc tả. | DDL Gold | P0 |
| DQ được thực thi bằng Soda Core. | Luồng POS đọc YAML và đánh giá điều kiện bằng biểu thức PySpark; chưa thấy tích hợp Soda tương ứng. | `src/jobs/transform/CleanseAndValidateData.py`, `src/shared/config_data_quality.yml`, `requirements.txt` | P0 |
| Trích xuất SQL Server bằng CDC. | Code dùng timestamp khi có trường phù hợp và full snapshot cho một số bảng. | `src/jobs/extract/ExtractPosIncremental.py` | P0 |
| Airflow chạy lúc 01:00. | DAG hiện khai báo `schedule="@daily"`, chưa khớp mô tả lịch 01:00. | `src/orchestration/dags/DagDailyIncremental.py` | P1 |
| Khóa luôn ở `/tmp/tcmart_pos_pipeline.lock`. | Đây là giá trị mặc định của runner; môi trường Docker cấu hình đường dẫn khác qua biến môi trường. | `src/orchestration/RunPosPipeline.py`, `infra/lakehouse/docker-compose.yml` | P1 |
| Lệch tỷ giá trên 2% là bất thường. | Code dùng ba mức: ≤1,5%, >1,5% đến 3%, và >3%. | `src/jobs/transform/AuditFxAndWeather.py` | P0 |
| Fintech có bốn trạng thái với tên RECON_MATCHED/ERR_*. | Code có MATCHED_CLEAN, AMOUNT_MISMATCH, STATUS_CONFLICT, MISSING_IN_POS, MISSING_IN_GATEWAY và nhánh UNKNOWN. | `src/jobs/transform/ReconcileFintechPayments.py` | P1 |
| Mã lỗi chuẩn là ERR_*. | Quy tắc POS và các module sử dụng nhiều mã DQ_*. | `src/shared/config_data_quality.yml`, các module transform | P1 |
| Airflow điều phối mọi nguồn như sơ đồ. | Runner được DAG POS gọi chưa bao gồm toàn bộ các job đa nguồn. | `src/orchestration/RunPosPipeline.py` | P0 |
| RAM Airflow là 2,5 GB; tổng bảng đủ đại diện hệ thống. | Compose đặt Airflow 1,5 GB và còn có PostgreSQL metadata chưa được tính trong bảng. | `infra/lakehouse/docker-compose.yml` | P1 |

### 6.1. Mô hình Gold chưa thống nhất

Sai khác không chỉ là tên bảng. Báo cáo đưa fact đối soát vào mô hình nhưng bỏ FACT_LOYALTY đang có trong DDL. Cần xác định đây là mô hình đích đề xuất hay mô hình hiện tại. Nếu là đề xuất, phải nêu khoảng cách triển khai; nếu mô tả hệ thống hiện có, phải sửa Hình 2.10 và các bảng đặc tả.

Mục “7 bảng chiều hỗ trợ SCD Type 2” cũng mâu thuẫn với bảng phía dưới: DIM_DATE được ghi là chiều tĩnh, DIM_PAYMENT_METHOD và DIM_VOUCHER là Type 1, trong khi tổng kết chương lại gọi toàn bộ bảy chiều là SCD Type 2. Cần chốt và đối chiếu riêng từng chiều.

### 6.2. Ignore Rule và vòng đời Quarantine

UC03 và Hình 2.9 mô tả duyệt, bỏ qua quy tắc rồi đưa bản ghi vào Silver. Trong code Java, API approve lưu quyết định ignore và trả thông báo rằng bản ghi không được chấp nhận vào Silver. Luồng kiểm tra DQ POS vẫn đánh giá các quy tắc; bản sửa cần được kiểm tra lại.

Bằng chứng chính:

- `src/steward_app_java/src/main/java/vn/tcmart/datasteward/QuarantineController.java`.
- `src/steward_app_java/src/main/java/vn/tcmart/datasteward/MinioService.java`.
- `src/jobs/transform/CleanseAndValidateData.py`.

Luồng phù hợp với mã đã kiểm tra:

1. Data Steward xem dữ liệu vi phạm và lưu bản sửa hoặc quyết định xử lý.
2. Pipeline đọc quyết định khi chạy lại.
3. Dữ liệu sửa được kiểm tra lại theo quy tắc DQ.
4. Dữ liệu đạt chuẩn mới được đưa vào Silver; dữ liệu không đạt tiếp tục bị cách ly.

Code có các hàm đánh giá EXPIRED và OUTDATED trong `src/shared/QuarantineStore.py`, nhưng chưa thấy chúng được gọi trong luồng thực thi chính đã kiểm tra. Không nên khẳng định cơ chế tự động vận hành chỉ dựa trên sự tồn tại của hàm. RE_ENQUEUE và Cold Archive trong hình cũng cần bằng chứng triển khai riêng.

### 6.3. Công bố Gold bằng staging

UC04 và Hình 2.12 trộn hai chiến lược: xóa phân vùng rồi nạp lại và hoán đổi bảng. Việc xóa trước rồi nạp không đủ bảo đảm người dùng luôn nhìn thấy dữ liệu đầy đủ.

`src/shared/GoldPublish.py` hiện thực cơ chế:

1. Tạo bảng staging theo cấu trúc bảng đích.
2. Nạp dữ liệu đã chuẩn bị vào staging.
3. Kiểm tra số dòng, số khóa duy nhất và khóa null.
4. Thực hiện `EXCHANGE TABLES`.
5. Dọn bảng staging sau công bố.

Cần mô tả bảo đảm nguyên tử ở phạm vi **từng bảng**. Code không cung cấp giao dịch nguyên tử chung cho toàn bộ các bảng Gold. Kiểm tra số dòng và khóa cũng không đồng nghĩa đã thực hiện checksum toàn bộ nội dung.

### 6.4. Đối soát ca thu ngân

Word mô tả công thức có tiền hoàn trả và cảnh báo trọng yếu trên 500.000 đồng. `src/jobs/load_gold/BuildFactCashierShift.py` đã kiểm tra hiện tính từ ca đóng và các thanh toán CASH thành công thuộc đơn COMPLETED, chưa thể hiện đầy đủ khoản hoàn tiền và cảnh báo như đặc tả.

Cần xác định rõ hoàn tiền là yêu cầu mở rộng hay đã có nguồn dữ liệu và logic triển khai. Không dùng công thức tổng quát để khẳng định code đã xử lý đầy đủ trường hợp đó.

### 6.5. Khóa đối soát Fintech

Hình 2.13 ghi khóa join `pos_reference_id = partner_trans_id`, trong khi code chuẩn bị khóa tham chiếu phía POS từ transaction_code hoặc TXN-order_id rồi so với pos_reference_id trong sao kê.

Cần đồng bộ khóa và định nghĩa grain. Với đơn hàng có nhiều phương thức hoặc nhiều lần thử thanh toán, khóa theo đơn hàng đơn thuần có nguy cơ tạo khớp nối nhiều–nhiều. Thiết kế cần nêu cách xử lý giao dịch trùng, đối tác, trạng thái và kỳ quyết toán.

## 7. Những phần thiết kế cần bổ sung

| Nội dung | Thông tin cần có |
|---|---|
| Nguồn tỷ giá/thời tiết | Schema, nhà cung cấp, thời điểm hiệu lực, đơn vị, dữ liệu giả lập hay lấy từ API, chính sách khi thiếu dữ liệu. |
| Ánh xạ nguồn–đích | Bảng/trường nguồn, biến đổi, trường đích, khóa, quy tắc null và lỗi. |
| Dữ liệu đến muộn | Sao kê đến sau lịch chạy, sửa ca cũ, sửa giao dịch và cách chạy bù. |
| Lịch sử chiều | Khóa nghiệp vụ/thay thế, khoảng hiệu lực, unknown member và tra khóa theo thời điểm sự kiện. |
| KPI | Công thức, đơn vị, grain, phạm vi thời gian và điều kiện loại trừ. |
| Tồn kho | Phân biệt tồn cuối kỳ và biến động; không cộng tồn qua nhiều ngày như doanh thu. |
| Customer 360 | Quy tắc hợp nhất định danh, trường hợp dùng chung/thiếu số điện thoại, phạm vi chỉ số và mức độ triển khai. |
| Yêu cầu phi chức năng | Chỉ tiêu đo được về thời gian xử lý, quy mô dữ liệu, chạy lại, phục hồi và chất lượng dữ liệu. |
| Phân quyền | Ma trận quyền, phạm vi truy cập, nơi thực thi và bằng chứng kiểm tra quyền. |

Hình Customer 360 đang mô tả thêm AOV, churn risk và bảng CUSTOMER_360 trên ClickHouse. Cần đối chiếu từng đầu ra với code/DDL thay vì coi toàn bộ các ô trong hình là chức năng đã hiện thực.

## 8. Hình thức trình bày và chất lượng hình minh họa

Nhận xét dưới đây dựa trên ảnh được trích xuất, chưa phải kết luận toàn bộ bố cục Word sau render.

- Hình 2.1 dài và nhiều khoảng trắng; nên rút gọn hoặc thay bằng ma trận.
- Hình 2.2 rất rộng; nên tách nhóm chức năng hoặc dùng trang ngang.
- Hình 2.8 dài, chữ nhỏ và có nhãn chưa khớp triển khai như Streaming Ingest, CDC, Soda Core; cần sửa nội dung trước khi vẽ lại.
- Hình 2.10 và hai sequence diagram cần cân nhắc trang ngang hoặc chia thành các hình có phạm vi rõ.
- Các mục Customer 360 và luồng tuần tự cần đoạn giải thích đầu vào, đầu ra, giả định, quyết định thiết kế và giới hạn.
- Nội dung trích xuất còn các chuỗi LaTeX như `\text{...}`, `\sum` và `ext{...}`. Cần kiểm tra bản hiển thị Word và chuyển sang công thức Word nếu chúng đang hiện dưới dạng văn bản thô.
- Các khẳng định “tuyệt đối”, “không bao giờ”, “hoàn thành toàn diện” cần thay bằng phạm vi bảo đảm cụ thể và bằng chứng tương ứng.

## 9. Thứ tự chỉnh sửa đề xuất

### Bước 1. Chốt phạm vi và trạng thái

Xác định dữ liệu mô phỏng, nguồn thực, chức năng hiện có và thiết kế hướng phát triển. Giữ sự phân biệt này xuyên suốt chương.

### Bước 2. Đồng bộ các nội dung P0

Sửa mô hình Gold, cơ chế DQ, Ignore Rule, staging swap, chiến lược incremental và phạm vi điều phối Airflow. Cập nhật đồng thời văn bản, bảng và sơ đồ liên quan.

### Bước 3. Hoàn thiện phân tích nghiệp vụ

Chuẩn hóa quy tắc split-tender, đối soát ca, Fintech và SLA. Bổ sung giả định, trường hợp ngoại lệ và dữ liệu mẫu hợp lệ/lỗi.

### Bước 4. Bổ sung thiết kế có thể kiểm chứng

Lập ma trận nguồn–đích, định nghĩa grain, quy tắc khóa, lịch sử chiều, dữ liệu đến muộn và tiêu chí nghiệm thu.

### Bước 5. Chuẩn hóa hình và Word

Vẽ lại hình nền trắng với ký hiệu nhất quán, chỉnh công thức, dẫn chiếu và ngắt trang. Render và kiểm tra từng trang trước khi chốt bản nộp.

## 10. Thông tin và bằng chứng cần bổ sung

- Nguồn, phương pháp và kết quả khảo sát nếu giữ cách diễn đạt “khảo sát thực tế”.
- Quyết định chọn mô hình Gold hiện tại hay mô hình đích mở rộng.
- Định nghĩa voucher, hoàn tiền, kỳ đối soát và giao hàng đúng hạn.
- Bằng chứng xác thực, kiểm tra vai trò và giới hạn chi nhánh nếu đưa vào phạm vi triển khai.
- Log chạy lại cùng dữ liệu, đối chiếu kết quả Gold và tình huống thất bại khi staging chưa công bố.
- Bằng chứng chạy tự động EXPIRED/OUTDATED và chính sách lưu lịch sử nếu giữ các chức năng này.
- Cấu hình, log và số đo RAM thực tế; tổng mem_limit chỉ là cấu hình giới hạn, không chứng minh tiêu thụ RAM hay vận hành ổn định.
- Bản render Word để đánh giá đầy đủ chất lượng bố cục và khả năng đọc hình khi in.

## 11. Câu hỏi phản biện có thể gặp

1. Các tình huống nghiệp vụ được khảo sát thực tế hay được xây dựng để mô phỏng?
2. Vì sao mô hình Gold trong báo cáo khác bảng được tạo trong DDL?
3. Soda Core được gọi ở đâu và quy tắc được thực thi như thế nào?
4. Bấm Ignore Rule có làm bản ghi lỗi đi vào Silver không?
5. EXPIRED/OUTDATED được kích hoạt bởi tiến trình nào?
6. Khi bảng chiều đã công bố nhưng bảng Fact thất bại, dashboard nhìn thấy trạng thái nào?
7. Một đơn hàng thanh toán nhiều lần được đối soát theo khóa nào để tránh nhân bản dòng?
8. Không tìm thấy giao dịch trong sao kê có đủ căn cứ kết luận gian lận không?
9. Thiết kế xử lý sao kê đến muộn và cập nhật ca thu ngân cũ như thế nào?
10. Tại sao sử dụng ngưỡng tỷ giá 2% trong báo cáo nhưng code dùng 1,5% và 3%?
11. Người dùng bị ngăn truy cập dữ liệu chi nhánh khác ở thành phần nào?
12. Dữ liệu và tiêu chí nào chứng minh hệ thống đáp ứng yêu cầu hiệu năng và tài nguyên?

## 12. Kết luận sử dụng

Chương 2 nên được giữ làm nền tảng để hoàn thiện, nhưng cần chỉnh sửa nội dung trước khi chuẩn hóa hình thức. Ưu tiên cao nhất là làm cho yêu cầu, bảng đặc tả, sơ đồ và code cùng mô tả một phạm vi hệ thống nhất quán. Những chức năng chưa hiện thực vẫn có thể trình bày trong thiết kế, với điều kiện ghi rõ là đề xuất và giải thích khoảng cách triển khai.
