# CHƯƠNG 2: PHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ HỆ THỐNG

Chương này tập trung phân tích toàn diện các yêu cầu nghiệp vụ thực tế của chuỗi bán lẻ đa kênh TC MART, khảo sát chi tiết năm nguồn dữ liệu vận hành đầu vào, mô hình hóa các quy trình tác nghiệp và thiết kế kiến trúc kỹ thuật cho hệ thống Data Lakehouse. 

**Tuyên bố về phương pháp luận và bối cảnh dữ liệu thực nghiệm:**
Trong nghiên cứu kỹ thuật dữ liệu doanh nghiệp, dữ liệu giao dịch bán lẻ và tài chính thực tế luôn thuộc diện bảo mật nghiêm ngặt (Non-Disclosure Agreement - NDA) và chứa thông tin định danh cá nhân nhạy cảm của khách hàng (PII) nên không thể tiếp cận trực tiếp. Nhằm đảm bảo tính thực tiễn cao nhất mà không bị đơn giản hóa bài toán theo dạng các bộ dữ liệu phẳng có sẵn trên mạng, **tác giả đã tự nghiên cứu chu trình vận hành bán lẻ, tự tay thiết kế và lập trình xây dựng toàn bộ hệ thống nguồn giả lập hoàn chỉnh (Synthetic Operational Testbed)**. Hệ thống nguồn này bao gồm: cơ sở dữ liệu quan hệ bán lẻ POS 16 bảng chuẩn 3NF trên Microsoft SQL Server; hệ thống chứng từ kho vận Excel (GRN); biên bản kiểm kê kho định kỳ CSV; tệp sao kê giao dịch cổng thanh toán Fintech CSV; luồng sự kiện thương mại điện tử JSON Lines; và giao diện lập trình ứng dụng REST API tỷ giá/thời tiết.

Việc tác giả chủ động thiết kế cơ sở dữ liệu nguồn và các tệp dữ liệu mẫu đóng vai trò là **Đặc tả hợp đồng dữ liệu đầu vào (Input Data Contract)**, đồng thời cho phép tác giả chủ động cài cắm cả các giao dịch hợp lệ lẫn các kịch bản ngoại lệ bất thường (dữ liệu sai số học, chênh lệch két tiền mặt, sai lệch đối soát cổng thanh toán) nhằm kiểm chứng và đánh giá toàn diện năng lực của các đường ống xử lý dữ liệu, cổng kiểm định chất lượng (Data Quality Gate) và giải thuật đối soát liên nguồn tại Chương 3.

Nội dung chương được cấu trúc chặt chẽ thành 4 phần chính:
- **Mục 2.1**: Khảo sát chi tiết đặc tả kỹ thuật và lược đồ của 5 nguồn dữ liệu đầu vào.
- **Mục 2.2**: Đặc tả các bài toán nghiệp vụ cốt lõi, mô hình phân quyền, sơ đồ phân cấp chức năng, kịch bản Use Case và bộ yêu cầu phi chức năng.
- **Mục 2.3**: Thiết kế kiến trúc tổng thể Data Lakehouse 3 tầng Medallion, cơ chế cách ly dữ liệu lỗi Quarantine Zone, hoạch định ngân sách tài nguyên bộ nhớ cho môi trường Docker và sơ đồ tuần tự nạp dữ liệu lũy đẳng có khóa an toàn.
- **Mục 2.4**: Thiết kế mô hình dữ liệu đa chiều tầng Gold theo lược đồ Galaxy Schema, đặc tả chi tiết 7 bảng chiều SCD Type 2, 5 bảng sự kiện Fact và quy trình hợp nhất dữ liệu chân dung khách hàng Customer 360.

## 2.1. Khảo sát các nguồn dữ liệu

Trong hoạt động vận hành thường nhật của chuỗi siêu thị bán lẻ đa kênh TC MART, dữ liệu nghiệp vụ không được lưu trữ tập trung tại một cơ sở dữ liệu duy nhất mà phát sinh phân tán từ nhiều hệ thống chuyên trách với các định dạng và chu kỳ cập nhật hoàn toàn khác nhau. Tại các điểm bán vật lý (POS), các giao dịch quét mã tính tiền diễn ra liên tục theo thời gian thực; tại trung tâm logistics, thủ kho tiếp nhận các chuyến xe giao hàng từ nhà cung cấp thông qua các tệp bảng tính Excel; các đợt kiểm kê định kỳ đối soát chênh lệch tồn thực tế được xuất ra dưới dạng tệp văn bản CSV; kênh bán hàng trực tuyến (E-Commerce) ghi nhận hành vi đặt hàng qua các luồng sự kiện JSON Lines; trong khi các đối tác tài chính (Fintech) như VNPay, MoMo định kỳ gửi tệp sao kê giao dịch quyết toán vào cuối ngày.

Nhằm thiết lập một nền tảng Data Lakehouse hợp nhất có khả năng tích hợp, làm sạch và phục vụ phân tích đa chiều cho toàn bộ chuỗi cung ứng, mục này tiến hành khảo sát và đặc tả toàn diện năm nguồn dữ liệu đầu vào cốt lõi do tác giả thiết kế. Việc trình bày chi tiết lược đồ quan hệ ERD 16 bảng và cấu trúc các tệp mẫu là cơ sở kỹ thuật bắt buộc để:
1. Xác lập cấu trúc dữ liệu thô (Raw Data Baseline) làm căn cứ đối chiếu cho các đường ống trích xuất dữ liệu lên tầng Bronze.
2. Định nghĩa các ràng buộc nghiệp vụ và điều kiện hợp lệ làm căn cứ xây dựng bộ quy tắc kiểm định chất lượng dữ liệu (Data Quality Rules) tại tầng Silver.
3. Làm rõ các khóa nghiệp vụ tự nhiên (Natural Keys) và nguồn gốc số đo phục vụ công tác mô hình hóa đa chiều tầng Gold.

### 2.1.1. Nguồn cơ sở dữ liệu bán lẻ POS (Microsoft SQL Server)

Cơ sở dữ liệu tác nghiệp tại điểm bán (`retail_pos_db`) được triển khai trên hệ quản trị cơ sở dữ liệu Microsoft SQL Server 2022. Đây là nguồn dữ liệu quan trọng nhất phản ánh dòng tiền và lưu lượng hàng hóa trực tiếp tại 10 cửa hàng trong chuỗi. Lược đồ cơ sở dữ liệu được thiết kế tuân thủ nghiêm ngặt dạng chuẩn ba (3NF) nhằm tối ưu hóa tốc độ ghi nhận giao dịch tại quầy thu ngân (OLTP), loại bỏ dư thừa dữ liệu và đảm bảo tính toàn vẹn tham chiếu.

Cơ sở dữ liệu bao gồm 16 bảng quan hệ, được phân chia thành bốn phân hệ nghiệp vụ cốt lõi:
1. **Phân hệ Giao dịch & Dòng tiền**: Bảng `Orders` (quản lý thông tin đầu đơn hóa đơn), `OrderDetail` (chi tiết từng dòng sản phẩm trong đơn) và `OrderPayment` (chi tiết các lần thanh toán tương ứng cho đơn).
2. **Phân hệ Sản phẩm & Tồn kho**: Bảng `Category` (ngành hàng), `Supplier` (nhà cung cấp), `Product` (thông tin định danh sản phẩm), `ProductBarcode` (bảng quản lý đa mã vạch cho một mặt hàng), `PriceBook` (chính sách giá bán lẻ theo vùng) và `Inventory` (số lượng tồn kho tức thời tại từng quầy kệ).
3. **Phân hệ Nhân sự & Điểm bán**: Bảng `Store` (danh mục chi nhánh cửa hàng), `Employee` (thông tin nhân viên), `Shift` (định nghĩa ca làm việc chuẩn) và `CashierShift` (phiên làm việc thực tế của nhân viên thu ngân tại quầy kèm số tiền kiểm đếm đầu ca, cuối ca).
4. **Phân hệ Khách hàng & Khuyến mãi**: Bảng `Customer` (hồ sơ khách hàng thành viên), `LoyaltyPointHistory` (lịch sử tích lũy và tiêu điểm thưởng) và `Voucher` (mã phiếu giảm giá chiết khấu).

Trong thiết kế nghiệp vụ bán lẻ thực tế, mối quan hệ giữa ba thực thể `Orders`, `OrderDetail` và `OrderPayment` phản ánh nguyên lý tác nghiệp rất quan trọng:
- Một đơn hàng (`Orders`) có quan hệ một-nhiều (1-N) với các dòng hàng (`OrderDetail`). Một khách hàng có thể mua đồng thời nhiều sản phẩm khác nhau trong cùng một giỏ hàng.
- Đồng thời, đơn hàng đó cũng có quan hệ một-nhiều (1-N) với các chứng từ thanh toán (`OrderPayment`). Trong thực tế bán lẻ hiện đại, khách hàng thường xuyên áp dụng hình thức thanh toán chia tách (Split-tender payment): một phần thanh toán bằng tiền mặt, phần còn lại thanh toán bằng chuyển khoản hoặc quét mã ví điện tử.
- **Ràng buộc thiết kế cốt lõi**: `OrderDetail` và `OrderPayment` hoàn toàn độc lập với nhau, chỉ liên kết gián tiếp thông qua khóa ngoại chung `order_id`. Nếu một kỹ sư dữ liệu thực hiện phép nối trực tiếp (SQL Join) giữa hai bảng này ở mức chi tiết đơn hàng, hệ thống sẽ sinh ra tích Đề-các (Cartesian product), dẫn đến hiện tượng nhân bản số dòng dữ liệu và nhân khống doanh thu báo cáo lên nhiều lần. Đây chính là lý do kiến trúc kho dữ liệu phải tách riêng thành hai bảng Fact độc lập tại tầng Gold.

Bên cạnh đó, bảng `ProductBarcode` đóng vai trò bản đồ ánh xạ mã quét quang học: một sản phẩm (`Product`) có thể có nhiều mã vạch khác nhau tương ứng với các đơn vị quy đổi (ví dụ: mã vạch quét theo lon đơn lẻ và mã vạch quét theo lốc 6 lon, trong đó thuộc tính `conversion_rate` thể hiện hệ số quy đổi về đơn vị chuẩn). Khóa tự nhiên (Natural Key) của nguồn là các mã định danh nghiệp vụ do SQL Server tự tăng hoặc sinh mã (`order_id`, `product_id`), cần được phân biệt với khóa thay thế (Surrogate Key) dạng số nguyên độc lập sẽ được sinh ra tại tầng phân tích.

Mối quan hệ tương hỗ và các ràng buộc toàn vẹn khóa ngoại giữa 16 bảng nghiệp vụ POS được trực quan hóa chi tiết trong sơ đồ quan hệ thực thể dưới đây:

#### Hình 2.1: Sơ đồ quan hệ thực thể (ERD) 16 bảng nguồn cơ sở dữ liệu bán lẻ POS

Phân tích sâu cấu trúc liên kết trong Hình 2.1 cho thấy các điểm mấu chốt:
- **Tính bắt buộc và tùy chọn của các liên kết**: Một đơn hàng `Orders` bắt buộc phải gắn liền với một cửa hàng (`store_id`), một nhân viên thu ngân (`employee_id`) và một phiên ca làm việc (`cashier_shift_id`). Tuy nhiên, quan hệ tới `customer_id` và `voucher_id` là tùy chọn (cho phép giá trị NULL), phản ánh thực tế nhiều khách hàng vãng lai không đăng ký hội viên và không áp dụng voucher khuyến mãi. Khi thiết kế kho dữ liệu, các trường hợp khuyết thiếu này phải được ánh xạ về thành viên chưa xác định (Unknown Member) với mã khóa thay thế bằng 0 để tránh đứt gãy liên kết quan hệ.
- **Quản lý đa mã vạch và chính sách giá linh hoạt**: Bảng `PriceBook` cho phép một mặt hàng có các mức giá niêm yết khác nhau tùy theo từng cửa hàng hoặc từng khu vực địa lý, trong khi `Inventory` quản lý số lượng tồn tức thời riêng biệt tại từng chi nhánh theo cặp khóa `(store_id, product_id)`.
- **Ràng buộc kiểm tra tính hợp lệ**: Toàn bộ các bảng nghiệp vụ tại nguồn POS đều có ràng buộc khóa chính (PK) và khóa ngoại (FK) do SQL Server quản lý. Tuy nhiên, các ràng buộc số học về tính hợp lệ giá trị (như số lượng mua phải dương, số tiền thanh toán không được âm, ngày đóng ca phải sau ngày mở ca) cần được thiết lập như một lớp cổng kiểm soát chất lượng dữ liệu (Data Quality Gate) độc lập tại đường ống ETL để ngăn chặn dữ liệu bẩn xâm nhập vào hồ dữ liệu.

Nhằm tối ưu hóa hiệu năng trích xuất dữ liệu hàng ngày mà không làm gián đoạn hệ thống tác nghiệp POS tại các quầy thu ngân, hệ thống áp dụng chiến lược trích xuất kết hợp: trích xuất tăng trưởng dựa trên mốc thời gian (Watermark Timestamp) đối với các bảng giao dịch phát sinh liên tục, và trích xuất ảnh chụp toàn phần (Full Snapshot) đối với các bảng danh mục quy mô nhỏ có tần suất thay đổi thấp. Chi tiết chiến lược trích xuất cho 16 bảng được xác lập như sau:

| STT | Tên bảng nguồn POS | Chiến lược trích xuất | Cột mốc thời gian (Watermark) | Cơ chế xử lý tại Bronze Zone |
|---|---|---|---|---|
| 1 | `Orders` | Tăng trưởng (Incremental) | `created_at`, `updated_at` | Lưu Parquet theo thư mục phân vùng ngày `run_date` |
| 2 | `OrderDetail` | Tăng trưởng (Incremental) | `created_at` | Nối với Orders trích xuất theo ngày `run_date` |
| 3 | `OrderPayment` | Tăng trưởng (Incremental) | `created_at` | Lưu Parquet theo thư mục phân vùng ngày `run_date` |
| 4 | `CashierShift` | Tăng trưởng (Incremental) | `opened_at`, `closed_at` | Lưu Parquet theo ca làm việc chốt trong ngày |
| 5 | `LoyaltyPointHistory`| Tăng trưởng (Incremental) | `created_at` | Lưu Parquet theo thư mục phân vùng ngày `run_date` |
| 6 | `Product` | Ảnh chụp toàn phần (Snapshot)| `updated_at` | Lưu snapshot Parquet đầy đủ mỗi phiên chạy |
| 7 | `ProductBarcode` | Ảnh chụp toàn phần (Snapshot)| `updated_at` | Lưu snapshot Parquet đầy đủ mỗi phiên chạy |
| 8 | `PriceBook` | Ảnh chụp toàn phần (Snapshot)| `updated_at` | Lưu snapshot Parquet đầy đủ mỗi phiên chạy |
| 9 | `Inventory` | Ảnh chụp hàng ngày (Daily Snap)| `last_updated` | Lưu ảnh chụp tồn kho cuối ngày của từng cửa hàng |
| 10 | `Customer` | Tăng trưởng + Snapshot | `created_at`, `updated_at` | Lưu bản ghi mới và sửa đổi phục vụ SCD Type 2 |
| 11 | `Voucher` | Ảnh chụp toàn phần (Snapshot)| `valid_to` | Lưu snapshot danh mục voucher còn hiệu lực |
| 12 | `Store` | Ảnh chụp toàn phần (Snapshot)| `created_at` | Danh mục ít biến động, nạp full snapshot |
| 13 | `Employee` | Ảnh chụp toàn phần (Snapshot)| `updated_at` | Lưu snapshot danh mục nhân sự |
| 14 | `Shift` | Ảnh chụp toàn phần (Snapshot)| N/A | Danh mục ca làm việc cố định |
| 15 | `Category` | Ảnh chụp toàn phần (Snapshot)| `updated_at` | Cây phân cấp ngành hàng, nạp full snapshot |
| 16 | `Supplier` | Ảnh chụp toàn phần (Snapshot)| `updated_at` | Danh mục nhà cung cấp, nạp full snapshot |

### 2.1.2. Nguồn chứng từ kho vận, TMĐT và Fintech

Bên cạnh nguồn cơ sở dữ liệu quan hệ POS, hoạt động của chuỗi bán lẻ TC MART còn phụ thuộc mật thiết vào bốn luồng dữ liệu bán cấu trúc và phi quan hệ từ các đối tác và hệ thống vệ tinh:

#### Hình 2.2: Cấu trúc dữ liệu các nguồn chứng từ kho vận, TMĐT và Fintech

Sơ đồ Hình 2.2 mô tả cấu trúc hướng đối tượng của các thực thể nguồn bên ngoài cơ sở dữ liệu quan hệ. Mỗi nguồn mang đặc thù nghiệp vụ riêng biệt và được tiếp nhận theo các định dạng tệp chuyên biệt:

#### 1. Chứng từ Nhập kho (Goods Receipt Note - GRN - Tệp Excel):
- **Bối cảnh nghiệp vụ**: Khi xe hàng từ nhà cung cấp cập bến kho phân phối trung tâm hoặc cửa hàng, nhân viên thủ kho tiến hành dỡ hàng, kiểm đếm số lượng thực tế và đối chiếu với đơn đặt hàng (Purchase Order). Toàn bộ kết quả tiếp nhận được ghi nhận vào tệp bảng tính Microsoft Excel (`grn_supplier_YYYYMMDD_batchXX.xlsx`) bao gồm hai trang tính (worksheet): `GRN_HEADER` lưu trữ thông tin chung của phiếu nhập kho và `GRN_DETAILS` lưu trữ danh mục chi tiết từng dòng mặt hàng.
- **Cấu trúc trường và ý nghĩa nghiệp vụ**:
  - Tại trang tính Header: Trường `grn_id` là mã phiếu nhập kho duy nhất; `po_number` liên kết tới số hiệu đơn đặt hàng; `supplier_id` xác định nhà cung cấp giao hàng; `expected_delivery_date` là ngày giao hàng đã cam kết theo hợp đồng; và `actual_delivery_date` là ngày giờ thực tế xe hàng đến kho. Khoảng cách giữa hai thời điểm này là căn cứ xác định nhà cung cấp có giao hàng đúng hạn hay không.
  - Tại trang tính Details: Cột `order_quantity` ghi nhận số lượng hàng hóa siêu thị đã đặt mua; `received_quantity` là số lượng thực tế nhà cung cấp vận chuyển đến; `accepted_quantity` là số lượng sản phẩm đạt tiêu chuẩn chất lượng sau kiểm nghiệm để nhập kho; và `rejected_quantity` là số lượng hàng hóa bị hư hỏng, dập nát, cận hạn sử dụng hoặc rách bao bì bị từ chối tiếp nhận và trả lại cho nhà cung cấp ngay tại cửa kho.

#### Bảng 2.1: Cấu trúc dữ liệu mẫu trang tính GRN_HEADER (Tệp Excel grn_supplier_20261018_batch01.xlsx)

| grn_id | po_number | supplier_id | warehouse_id | expected_delivery_date | actual_delivery_date | received_by_employee_id | status |
|---|---|---|---|---|---|---|---|
| `GRN-20261018-001` | `PO-20261015-089` | `SUP-001` (TH True Milk) | `WH-HN-01` | 2026-10-18 08:00:00 | 2026-10-18 08:15:30 | `EMP-042` | COMPLETED |
| `GRN-20261018-002` | `PO-20261016-012` | `SUP-003` (Unilever VN) | `WH-HN-01` | 2026-10-18 09:30:00 | 2026-10-18 10:45:10 | `EMP-042` | COMPLETED |
| `GRN-20261018-003` | `PO-20261017-044` | `SUP-007` (Masan Consumer) | `WH-HN-02` | 2026-10-18 14:00:00 | 2026-10-18 13:50:20 | `EMP-088` | COMPLETED |

#### Bảng 2.2: Cấu trúc dữ liệu mẫu trang tính GRN_DETAILS (Tệp Excel grn_supplier_20261018_batch01.xlsx)

| grn_id | line_no | product_id | order_quantity | received_quantity | accepted_quantity | rejected_quantity | rejection_reason | unit_price_vnd |
|---|---|---|---|---|---|---|---|---|
| `GRN-20261018-001` | 1 | `PROD-001` | 500 | 500 | 500 | 0 | None | 28000 |
| `GRN-20261018-001` | 2 | `PROD-004` | 300 | 300 | 290 | 10 | Dập nát hộp | 32000 |
| `GRN-20261018-002` | 1 | `PROD-012` | 200 | 180 | 180 | 0 | NCC thiếu hàng | 65000 |
| `GRN-20261018-003` | 1 | `PROD-030` | 1000 | 1000 | 985 | 15 | Rách bao bì | 18500 |

#### 2. Biên bản kiểm kê kho định kỳ (Warehouse Inventory Audit - Tệp CSV):
- **Bối cảnh nghiệp vụ**: Hàng tuần hoặc cuối tháng, đội ngũ kiểm toán nội bộ và thủ kho phối hợp quét mã vạch kiểm kê toàn bộ sản phẩm trên các dãy kệ thực tế. Dữ liệu sau đó được đối chiếu với số lượng tồn kho sổ sách đang hiển thị trên hệ thống nhằm phát hiện tình trạng hao hụt, mất cắp hoặc sai lệch số liệu.
- **Cấu trúc trường và ý nghĩa**: Cột `system_quantity` là số tồn lý thuyết theo số sách; `actual_counted_quantity` là số đếm thực tế; `variance_quantity = actual_counted_quantity - system_quantity` phản ánh trực tiếp số lượng chênh lệch (âm là hao hụt, dương là dôi dư); và `variance_reason_code` là mã phân loại nguyên nhân điều tra ban đầu.

#### Bảng 2.3: Cấu trúc dữ liệu mẫu biên bản kiểm kê kho định kỳ (Tệp warehouse_audit_20261018.csv)

| audit_id | store_or_wh_id | audit_date | auditor_employee_id | product_id | system_quantity | actual_counted_quantity | variance_quantity | variance_reason_code |
|---|---|---|---|---|---|---|---|---|
| `AUD-20261018-01` | `STORE-001` | 2026-10-18 | `EMP-015` | `PROD-001` | 120 | 118 | -2 | `HAOHUT_QUAYKE` |
| `AUD-20261018-01` | `STORE-001` | 2026-10-18 | `EMP-015` | `PROD-004` | 85 | 85 | 0 | `KHOP_100PCT` |
| `AUD-20261018-01` | `STORE-001` | 2026-10-18 | `EMP-015` | `PROD-012` | 40 | 38 | -2 | `DAPNAT_HUHONG` |
| `AUD-20261018-02` | `STORE-002` | 2026-10-18 | `EMP-022` | `PROD-008` | 210 | 212 | +2 | `NHAM_BARCODE` |

#### 3. Luồng sự kiện bán hàng Thương mại điện tử (E-Commerce Events - Tệp JSON Lines):
Kênh ứng dụng di động và website ghi nhận chuỗi hành vi mua sắm của khách hàng dưới dạng tệp văn bản JSON Lines (`orders_ecommerce_YYYYMMDD.jsonl`), mỗi dòng là một đối tượng JSON đại diện cho một đơn đặt hàng hoàn chỉnh kèm danh sách dòng hàng và sự kiện thanh toán trực tuyến:

```json
{"order_id": "ECOMM-20261018-001", "session_id": "SES-982104", "customer_phone": "0912345678", "customer_name": "Phạm Quang Phong", "order_time": "2026-10-18T14:32:10Z", "order_status": "DELIVERED", "channel": "MOBILE_APP", "total_amount": 856000, "shipping_fee": 30000, "items": [{"item_id": 1, "product_id": "PROD-001", "product_name": "Sữa tươi TH True Milk 1L", "quantity": 3, "unit_price": 32000, "line_total": 96000}, {"item_id": 2, "product_id": "PROD-025", "product_name": "Hộp quà bánh Trung Thu Kinh Đô", "quantity": 2, "unit_price": 380000, "line_total": 760000}], "payment": {"method": "VNPAY_QR", "transaction_code": "VNPAY-TXN-20261018-001", "amount": 886000, "payment_status": "SUCCESS"}}
```
Dữ liệu online cung cấp thông tin quý giá về định danh khách hàng (`customer_phone`), hành vi đặt hàng theo phiên (`session_id`) và kênh phân phối (`channel`), tạo tiền đề xây dựng mô hình phân tích chân dung khách hàng đa kênh Customer 360.

#### 4. Báo cáo sao kê giao dịch cổng thanh toán Fintech (Fintech Settlement - Tệp CSV):
- **Bối cảnh nghiệp vụ**: Vào 23:30 mỗi đêm, các đối tác cổng thanh toán và ví điện tử (VNPay, MoMo, ZaloPay) gửi về máy chủ đối soát của siêu thị tệp sao kê chi tiết (`settlement_YYYYMMDD_vnpay.csv`) ghi nhận toàn bộ các giao dịch tài chính đã thực hiện qua hạ tầng cổng thanh toán trong ngày.
- **Phân biệt ba cột giá trị tài chính**:
  - `gross_amount`: Tổng giá trị tiền tệ giao dịch ban đầu của khách hàng khi quét mã (đây là số tiền thực tế khách hàng thanh toán cho đơn hàng).
  - `fee_amount`: Phí xử lý giao dịch mà cổng thanh toán khấu trừ (thường dao động từ 1.1% đến 2.2% giá trị giao dịch tùy theo thỏa thuận hợp đồng đại lý).
  - `net_amount`: Số tiền ròng mà đối tác Fintech sẽ giải ngân và chuyển khoản thực tế về tài khoản ngân hàng của công ty TC MART (`net_amount = gross_amount - fee_amount`).
  - **Quy tắc đối soát**: Khi đối chiếu dòng tiền giữa hệ thống bán lẻ POS với sao kê cổng thanh toán Fintech, hệ thống **bắt buộc phải sử dụng cột `gross_amount`** để so khớp với cột `tender_amount_vnd` trên POS. Cột `fee_amount` được đưa vào tài khoản chi phí vận hành tài chính, không dùng để đối trừ trực tiếp vào giá trị đơn hàng bán ra.

#### Bảng 2.4: Cấu trúc dữ liệu mẫu sao kê giao dịch cổng thanh toán Fintech (Tệp settlement_20261018_vnpay.csv)

| partner_transaction_id | pos_reference_id | payment_time | payment_method | gross_amount | fee_amount | net_amount | settlement_status |
|---|---|---|---|---|---|---|---|
| `VNP-20261018-88391` | `TXN-ORD-20261018-001-P2` | 2026-10-18 10:16:02 | `VNPAY_QR` | 106000 | 1590 | 104410 | SETTLED |
| `VNP-20261018-88392` | `TXN-ORD-20261018-004-P1` | 2026-10-18 11:20:45 | `VNPAY_QR` | 450000 | 6750 | 443250 | SETTLED |
| `VNP-20261018-88393` | `TXN-ORD-20261018-012-P1` | 2026-10-18 15:40:12 | `VNPAY_QR` | 1250000 | 18750 | 1231250 | SETTLED |
| `VNP-20261018-88394` | `TXN-ORD-20261018-099-P1` | 2026-10-18 20:10:33 | `VNPAY_QR` | 320000 | 4800 | 315200 | SETTLED |

#### 5. Giao diện lập trình ứng dụng tỷ giá ngoại tệ và thời tiết (REST APIs):
Đối với khách hàng quốc tế thanh toán bằng đồng Đô la Mỹ (USD) hoặc Euro (EUR) tại các siêu thị trung tâm, nhân viên thu ngân áp dụng tỷ giá quy đổi tức thời sang tiền đồng Việt Nam (VND). Hệ thống thiết lập đường ống trích xuất định kỳ từ Open Exchange Rates API để thu thập tỷ giá chính thức hàng ngày, phục vụ kiểm toán chênh lệch tỷ giá với 3 ngưỡng giám sát: biến động bình thường ($\le 1.5\%$), biến động đáng lưu ý ($1.5\% - 3.0\%$) và biến động bất thường nghi vấn gian lận tại quầy ($> 3.0\%$). Bên cạnh đó, OpenWeatherMap API cung cấp dữ liệu thời tiết (nhiệt độ, lượng mưa) phục vụ phân tích tương quan giữa yếu tố thời tiết và nhu cầu tiêu thụ các nhóm hàng nước giải khát, thực phẩm tươi sống.

## 2.2. Đặc tả bài toán nghiệp vụ

Trên cơ sở các nguồn dữ liệu đã khảo sát, mục này phân tích chi tiết bối cảnh vận hành, các yêu cầu chức năng, mô hình tác nhân và phân quyền, sơ đồ phân cấp chức năng (BFD), kịch bản Use Case và bốn bài toán nghiệp vụ trọng tâm cần giải quyết trên nền tảng TC MART Data Lakehouse.

### 2.2.1. Khảo sát hiện trạng và định hướng giải pháp

#### a) Bối cảnh vận hành thực tế và các nút thắt lớn
Một ngày làm việc tiêu biểu của chuỗi bán lẻ TC MART bắt đầu từ 06:00 sáng khi xe giao hàng từ các nhà cung cấp cập bến kho phân phối, nhân viên thủ kho kiểm nghiệm chất lượng và lập phiếu nhập kho GRN trên Excel. Tại các siêu thị, nhân viên thu ngân mở ca, nhận tiền lẻ đầu ca (Float Amount) và bắt đầu phục vụ các lượt khách quét mã mua hàng tại quầy POS. Trong ngày, hàng ngàn đơn hàng phát sinh với các phương thức thanh toán kết hợp (tiền mặt, thẻ, quét mã MoMo/VNPay), đồng thời các đơn hàng online từ ứng dụng di động liên tục đổ về điều phối giao hàng tận nhà. Đến 22:00, các quầy thu ngân thực hiện đóng ca, đếm tiền mặt thực tế trong két để lập biên bản bàn giao ca; và đến 23:30, các đối tác Fintech truyền tải tệp sao kê thanh toán trong ngày về máy chủ.

Trong bối cảnh dòng chảy dữ liệu liên tục đó, mô hình bán lẻ đa kênh đối mặt với bốn nút thắt nghiệp vụ và kỹ thuật lớn:
- **Dữ liệu phân mảnh và không đồng nhất**: Dữ liệu tác nghiệp nằm rải rác trên hệ quản trị SQL Server, các bảng tính Excel, tệp CSV và JSON Lines. Do không có kho lưu trữ tập trung, các phòng ban phải tổng hợp báo cáo thủ công qua email và ghép nối file bằng VLOOKUP, dẫn đến độ trễ thông tin từ 2 đến 3 ngày và nguy cơ sai sót số liệu rất cao.
- **Thất thoát dòng tiền và khó khăn kiểm toán ca thu ngân**: Tại các quầy thu ngân, sự chênh lệch giữa số tiền mặt thực tế kiểm đếm cuối ca với số tiền lý thuyết theo số sách trên máy POS phát sinh thường xuyên do trả nhầm tiền thừa hoặc thu ngân gian lận. Hệ thống cũ thiếu cơ chế tự động hóa tính toán chênh lệch két theo thời gian thực và không có ngưỡng cảnh báo tự động khi phát sinh chênh lệch trọng yếu.
- **Đơn hàng treo và sai lệch đối soát cổng thanh toán**: Tình trạng giao dịch khách hàng quét mã QR trừ tiền thành công trên ứng dụng ngân hàng nhưng hệ thống POS tại quầy bị mất kết nối mạng (dẫn đến đơn hàng bị hủy hoặc nhân viên thu ngân xuất khống hóa đơn) gây khó khăn lớn cho công tác đối chiếu công nợ. Doanh nghiệp thiếu công cụ tự động hóa đối soát chéo liên nguồn giữa POS và tệp sao kê của cổng thanh toán Fintech để phát hiện lệch tiền hoặc đơn hàng treo.
- **Thiếu cơ chế cách ly và xử lý dữ liệu lỗi có kiểm soát**: Dữ liệu từ các nguồn phi cấu trúc thường xuyên chứa các lỗi nghiệp vụ nghiêm trọng (như số lượng mua âm, đơn giá bằng không, chiết khấu vượt giá trị đơn). Quy trình cũ hoặc là từ chối toàn bộ lô dữ liệu làm gián đoạn báo cáo, hoặc nạp thẳng dữ liệu lỗi vào hệ thống làm sai lệch chỉ số kinh doanh.

#### b) Định hướng giải pháp của hệ thống
Để khắc phục triệt để bốn nút thắt trên, đề tài đề xuất thiết lập nền tảng TC MART Data Lakehouse theo mô hình phân tầng Medallion [9] kết hợp các giải pháp chuyên biệt:
- **Hợp nhất dữ liệu tập trung**: Xây dựng kho dữ liệu hồ tích hợp toàn bộ các nguồn dữ liệu phân tán (POS, Excel, CSV, JSONL, API) về một điểm chạm duy nhất tại tầng Bronze trên MinIO, loại bỏ hoàn toàn các ốc đảo thông tin (Data Silos).
- **Tự động hóa kiểm toán ca thu ngân**: Xây dựng bảng sự kiện `FACT_CASHIER_SHIFT` tự động tính toán số dư tiền mặt lý thuyết theo từng ca, đối chiếu với số tiền kiểm đếm thực tế và tự động gắn nhãn mức độ rủi ro thất thoát khi chênh lệch vượt ngưỡng 500.000 VNĐ.
- **Tự động hóa đối soát chéo liên nguồn POS - Fintech**: Hiện thực hóa giải thuật Full Outer Join đối chiếu từng giao dịch theo mã tham chiếu `pos_reference_id` và giá trị `gross_amount`, tự động phân loại giao dịch thành các nhóm khớp chuẩn, lệch tiền, xung đột trạng thái hoặc giao dịch treo.
- **Thiết lập Vùng cách ly dữ liệu lỗi (Quarantine Zone)**: Triển khai cổng kiểm định chất lượng dữ liệu (Data Quality Gate) bằng PySpark; tự động phân luồng các bản ghi vi phạm vào Quarantine Zone độc lập, kết hợp ứng dụng web Java Spring Boot cung cấp giao diện cho chuyên viên quản trị dữ liệu (Data Steward) rà soát, chỉnh sửa và phê duyệt có kiểm toán mà không làm gián đoạn đường ống chính.

### 2.2.2. Tác nhân và mô hình phân quyền theo vai trò (RBAC)

Hệ thống TC MART Data Lakehouse được thiết kế phục vụ bốn nhóm đối tượng tác nhân người dùng với các trách nhiệm và mục tiêu tương tác hàng ngày hoàn toàn khác nhau:
1. **Kỹ sư dữ liệu (Data Engineer)**: Là người chịu trách nhiệm kỹ thuật vận hành toàn bộ nền tảng. Hàng ngày, kỹ sư dữ liệu theo dõi sơ đồ thực thi luồng công việc trên giao diện Apache Airflow, giám sát các tác vụ trích xuất (Extraction), làm sạch (Cleansing) và nạp kho dữ liệu (Gold Loading). Khi phát sinh sự cố nghẽn mạng, xung đột khóa tiến trình (`pipeline_lock`) hoặc tệp nguồn bị lỗi định dạng, kỹ sư dữ liệu can thiệp xử lý và kích hoạt cơ chế chạy bù (Backfilling) theo khoảng thời gian an toàn.
2. **Chuyên viên quản trị dữ liệu (Data Steward)**: Là người đóng vai trò người giám hộ chất lượng dữ liệu. Hàng ngày, Data Steward đăng nhập vào cổng web ứng dụng Java Spring Boot, theo dõi bảng điều khiển danh mục các bản ghi bị bắt lỗi và cách ly tại Quarantine Zone. Data Steward tra cứu nguyên nhân vi phạm, đối chiếu với chứng từ giấy/hóa đơn gốc, thực hiện chỉnh sửa dữ liệu số học hoặc phê duyệt bỏ qua cảnh báo (Ignore Rule) kèm lý do giải trình nghiệp vụ có lưu vết kiểm toán (Audit Trail).
3. **Kế toán kiểm toán & Quản lý cửa hàng (Auditor / Store Manager)**: Là nhóm người dùng nghiệp vụ chuyên trách kiểm soát rủi ro tài chính. Quản lý cửa hàng sử dụng báo cáo đối soát ca thu ngân để xác minh chênh lệch tiền mặt cuối ca của từng nhân viên; trong khi Kiểm toán viên nội bộ khai thác báo cáo đối soát liên nguồn POS - Fintech để phát hiện các giao dịch treo, xử lý hoàn tiền cho khách hàng hoặc gửi yêu cầu tra soát sang ngân hàng/đối tác thanh toán.
4. **Chuyên viên phân tích kinh doanh (Business Analyst)**: Là người dùng cuối khai thác giá trị dữ liệu. Business Analyst thực thi các câu truy vấn phân tích đa chiều trực tiếp trên cơ sở dữ liệu hướng cột ClickHouse và thiết kế các bảng điều khiển trực quan (Dashboard) trên Apache Superset nhằm theo dõi biến động doanh thu, hiệu quả chương trình khuyến mãi, vòng quay tồn kho và chân dung hành vi khách hàng.

Mô hình kiểm soát truy cập và thao tác dữ liệu được thiết kế theo cấu trúc bốn tầng bảo mật chặt chẽ:

#### Hình 2.3: Sơ đồ kiểm soát phân quyền hệ thống 4 tầng

Sơ đồ Hình 2.3 định hình rõ ràng bốn tầng kiểm soát an ninh:
- **Tầng 1 - Xác thực danh tính tập trung (Authentication)**: Đảm bảo toàn bộ người dùng và hệ thống ngoại vi khi kết nối vào nền tảng đều phải xác minh danh tính thông qua tài khoản cá nhân, cơ chế mã thông báo bảo mật (JWT) hoặc chứng thực dịch vụ nội bộ.
- **Tầng 2 - Kiểm soát phạm vi dữ liệu (Data Scope Boundaries)**: Thiết lập phân vùng truy cập theo ranh giới tổ chức. Quản lý chi nhánh chỉ được phép truy xuất dữ liệu thuộc phạm vi cửa hàng mình quản lý, trong khi các chuyên viên phân tích tại trụ sở chính và ban kiểm toán nội bộ được cấp quyền xem dữ liệu tổng hợp toàn chuỗi.
- **Tầng 3 - Phân quyền theo vai trò (Role-Based Access Control - RBAC)**: Phân định rành mạch các quyền xem (Read), chỉnh sửa (Edit), phê duyệt (Approve) và điều phối hệ thống (Execute) cho từng nhóm tác nhân, ngăn chặn triệt để hành vi thao tác vượt thẩm quyền.
- **Tầng 4 - Kiểm soát trạng thái nghiệp vụ & Dấu vết kiểm toán (Audit Trail)**: Mọi thao tác sửa đổi hoặc phê duyệt dữ liệu tại vùng cách ly đều phải thỏa mãn điều kiện trạng thái bản ghi (chỉ bản ghi ở trạng thái `PENDING` mới được chỉnh sửa) và toàn bộ lịch sử thao tác (người sửa, thời điểm, nội dung sửa, lý do) đều được ghi nhận vĩnh viễn vào nhật ký kiểm toán.

Chi tiết ma trận phân quyền theo vai trò được quy định cụ thể như sau:

| Vai trò người dùng | Tầng dữ liệu truy cập | Quyền thao tác tại Quarantine | Quyền truy vấn ClickHouse Gold | Quyền điều phối Airflow |
|---|---|---|---|---|
| **Data Engineer** | Toàn quyền Bronze, Silver, Gold | Giám sát hạ tầng lưu trữ MinIO | Toàn quyền DDL & DML | Kích hoạt, tạm dừng, chạy bù DAG |
| **Data Steward** | Silver (Đọc), Quarantine (Toàn quyền) | Xem, sửa, duyệt Ignore, hủy Discard | Chỉ đọc bảng kiểm định chất lượng | Không có quyền truy cập |
| **Auditor / Store Manager** | Gold (Xem theo chi nhánh) | Chỉ xem báo cáo tổng hợp vi phạm | Đọc FACT_CASHIER_SHIFT, FACT_PAYMENT | Không có quyền truy cập |
| **Business Analyst** | Gold (Toàn chuỗi) | Không có quyền truy cập | Toàn quyền đọc Dimensions & Facts | Không có quyền truy cập |

### 2.2.3. Sơ đồ phân cấp chức năng (BFD - Business Function Diagram)

Cấu trúc chức năng của hệ thống TC MART Data Lakehouse được phân rã theo trách nhiệm nghiệp vụ và các giai đoạn xử lý dữ liệu, tách biệt hoàn toàn khỏi các tác vụ kiểm thử hoặc kịch bản demo:

#### Hình 2.4: Sơ đồ phân cấp chức năng (BFD) của hệ thống TC MART Data Lakehouse

Phân tích sâu cấu trúc phân rã trong Hình 2.4 cho thấy hệ thống được tổ chức thành năm phân hệ chức năng cấp một, phối hợp nhịp nhàng theo chu trình khép kín:
- **Phân hệ 1.0 - Thu thập dữ liệu đa nguồn (Data Ingestion)**: Chịu trách nhiệm kết nối và tiếp nhận dữ liệu từ các hệ thống tác nghiệp. Bao gồm chức năng trích xuất tăng trưởng dữ liệu POS qua kết nối JDBC theo cơ chế Watermark; tiếp nhận chứng từ kho vận Excel (GRN) qua giao diện tệp; thu thập tệp sao kê Fintech và biên bản kiểm kê kho CSV; và nạp dữ liệu thô nguyên bản (Raw Data) vào các khoang lưu trữ Bronze Zone trên MinIO.
- **Phân hệ 2.0 - Kiểm soát chất lượng và Chuẩn hóa (Quality & Cleansing)**: Chịu trách nhiệm thẩm định tính hợp lệ của dữ liệu. Bao gồm việc thực thi các quy tắc kiểm tra lược đồ (Schema Validation); kiểm định tính hợp lệ số học và ràng buộc nghiệp vụ (Data Quality Rules); phân luồng các bản ghi lỗi sang vùng cách ly; đồng thời xử lý chuẩn hóa định dạng, khử trùng lặp và cập nhật lịch sử biến động SCD Type 2 cho các chiều dữ liệu tại tầng Silver.
- **Phân hệ 3.0 - Quản trị dữ liệu ngoại lệ (Data Stewardship)**: Cung cấp giao diện trực quan truy cập trực tiếp nội bộ (định danh người xử lý qua `X-Steward-User` và cưỡng chế lý do kiểm toán) cho chuyên viên quản trị dữ liệu. Bao gồm các chức năng duyệt danh mục bản ghi cách ly (`OPEN`) theo mã vi phạm; kiểm tra ngữ cảnh lỗi; cho phép chỉnh sửa dữ liệu sai sót (`edit`) để tái kiểm định; ghi nhận phê duyệt ngoại lệ kiểm toán (`Phê duyệt ngoại lệ` / `ignore` kèm lý do bắt buộc); và đánh dấu hủy bỏ (`reject`) các bản ghi rác không thể khắc phục.
- **Phân hệ 4.0 - Xây dựng kho dữ liệu phân tích tầng Gold**: Chịu trách nhiệm mô hình hóa và công bố dữ liệu. Bao gồm chức năng dựng các bảng chiều Dimension; tổng hợp và tính toán các chỉ số cho năm bảng sự kiện Fact theo mô hình Galaxy Schema; thực hiện cơ chế nạp bảng tạm Staging và hoán đổi bảng (Atomic Table Swap) an toàn trên ClickHouse; đồng thời thực thi thuật toán hợp nhất dữ liệu khách hàng đa kênh Customer 360.
- **Phân hệ 5.0 - Báo cáo và Phân tích quản trị (Reporting & Analytics)**: Cung cấp các số đo phục vụ kinh doanh, bao gồm báo cáo doanh thu bán lẻ đa kênh; báo cáo đối soát chênh lệch ca thu ngân; báo cáo đối soát chéo cổng thanh toán; báo cáo kiểm toán tỷ giá; và báo cáo hiệu quả giao nhận SLA của nhà cung cấp.

### 2.2.4. Sơ đồ Use Case tổng quát và các sơ đồ phân hệ chi tiết

#### a) Sơ đồ Use Case tổng quát
Sơ đồ Use Case tổng quát phản ánh ranh giới hệ thống toàn diện, thể hiện các mục tiêu tương tác chính giữa bốn nhóm tác nhân người dùng với nền tảng Data Lakehouse:

#### Hình 2.5: Sơ đồ Use Case tổng quát của hệ thống

Phân tích Hình 2.5 cho thấy ranh giới hệ thống (System Boundary) bao bọc toàn bộ các chức năng cốt lõi. Kỹ sư dữ liệu tương tác với nhóm chức năng vận hành pipeline và nạp dữ liệu; Data Steward làm chủ nhóm chức năng rà soát và khắc phục dữ liệu cách ly; Quản lý cửa hàng và Kế toán kiểm toán khai thác các Use Case đối soát tài chính ca thu ngân và đối soát cổng thanh toán; trong khi Business Analyst khai thác các Use Case phân tích doanh thu và hành vi khách hàng. Các tiến trình chạy định kỳ tự động hóa đóng vai trò tác nhân thời gian kích hoạt các luồng xử lý nội bộ.

#### b) Phân hệ Ingestion & Vận hành dữ liệu
Phân hệ Ingestion mô tả chi tiết các tác vụ do Kỹ sư dữ liệu điều phối và giám sát:

#### Hình 2.6: Sơ đồ Use Case chi tiết: Phân hệ Ingestion & Vận hành dữ liệu

Phân tích Hình 2.6 thể hiện quy trình thu thập dữ liệu tự động theo lô hàng ngày: Tác nhân lập lịch Airflow kích hoạt Use Case nạp dữ liệu POS tăng trưởng (`UC01`), trong đó bao gồm quan hệ `<<include>>` với tác vụ chiếm dụng khóa tiến trình lũy đẳng (`pipeline_lock`) để chống chạy đan xen; tiếp theo là tác vụ trích xuất dữ liệu thay đổi và lưu dữ liệu thô vào Bronze Zone dạng Parquet. Khi có sự cố hỏng tệp hoặc mất kết nối, hệ thống kích hoạt quan hệ `<<extend>>` ghi nhận cảnh báo và hỗ trợ Kỹ sư dữ liệu kích hoạt tiến trình chạy bù dữ liệu lịch sử (Backfill).

#### c) Phân hệ Quản trị chất lượng & Cách ly lỗi
Phân hệ Quản trị chất lượng mô tả luồng kiểm soát chất lượng và tương tác nghiệp vụ của Data Steward:

#### Hình 2.7: Sơ đồ Use Case chi tiết: Phân hệ Quản trị chất lượng & Cách ly lỗi

Phân tích Hình 2.7 cho thấy sự tách biệt rõ ràng giữa tiến trình kiểm tra tự động và hành động của con người: Động cơ PySpark tự động chạy bộ quy tắc kiểm tra DQ (`Check Data Quality`). Khi phát hiện bản ghi vi phạm, hệ thống kích hoạt nhánh mở rộng `<<extend>>` chuyển hướng bản ghi vào Vùng cách ly (`Quarantine Store`) với trạng thái `PENDING`. Data Steward đăng nhập hệ thống, tra cứu vi phạm (`UC03`) và có thể thực hiện ba nhánh hành động độc lập: Lưu bản sửa dữ liệu (`Remediate Data`), Duyệt bỏ qua cảnh báo (`Ignore Rule`), hoặc Hủy bỏ bản ghi (`Discard Record`). **Lưu ý thiết kế then chốt**: Việc lưu bản sửa không làm bản ghi tự động nạp vào Silver, mà bản sửa sẽ được pipeline Spark nạp lại và tái kiểm định trong phiên chạy kế tiếp.

### 2.2.5. Các đặc tả Use Case nghiệp vụ trọng tâm

Nhằm làm rõ quy trình tương tác và xử lý dữ liệu, hệ thống thiết lập bốn kịch bản đặc tả chi tiết cho các Use Case quan trọng nhất:

#### Bảng 2.5: Đặc tả use case UC01 – Trích xuất và nạp dữ liệu tăng trưởng hàng ngày

| Thuộc tính | Nội dung đặc tả chi tiết |
|---|---|
| **Mã Use Case** | **UC01** |
| **Tên Use Case** | Trích xuất và nạp dữ liệu tăng trưởng POS hàng ngày (Incremental Ingestion) |
| **Mục tiêu nghiệp vụ** | Tự động hóa việc trích xuất các đơn hàng và giao dịch mới phát sinh trong ngày từ SQL Server POS, làm sạch tại Silver và nạp an toàn vào ClickHouse Gold. |
| **Tác nhân chính** | Tác nhân hệ thống (Apache Airflow Scheduler), Kỹ sư dữ liệu (giám sát) |
| **Kích hoạt** | Lập lịch định kỳ `@daily` vào lúc 01:00 sáng hàng ngày |
| **Tiền điều kiện** | SQL Server, MinIO, Spark và ClickHouse đang hoạt động; khóa `pipeline_lock` không bị chiếm dụng. |
| **Dữ liệu đầu vào** | Bảng `Orders`, `OrderDetail`, `OrderPayment` tại `retail_pos_db` theo ngày `run_date`. |
| **Luồng sự kiện chính** | **Bước 1**: Airflow kích hoạt tác vụ chạy script điều phối `RunPosPipeline.py`. |
| | **Bước 2**: Hệ thống kiểm tra và chiếm dụng khóa tệp độc quyền `/tmp/tcmart_pos_pipeline.lock`. |
| | **Bước 3**: PySpark kết nối SQL Server qua JDBC, trích xuất dữ liệu tăng trưởng theo mốc thời gian và ghi thành các tệp Parquet tại phân vùng `tcmart-bronze/<TableName>/ingest_date=<run_date>/batch_id=<uuid>/`, sau đó ghi tệp đánh dấu hoàn tất `_BATCH_COMMITTED` cho toàn bộ lô trích xuất. |
| | **Bước 4**: PySpark chỉ đọc các lô Bronze đã có `_BATCH_COMMITTED`, thực hiện làm sạch, chuẩn hóa kiểu dữ liệu và kiểm định qua cổng Data Quality Gate (`config_data_quality.yml`). |
| | **Bước 5**: Các bản ghi vi phạm được ghi vào sổ cái cách ly Iceberg `quarantine_records` và xuất tệp JSONL nguyên tử tại `tcmart-quarantine/quarantine_records/`; các bản ghi đạt chuẩn được hợp nhất (`MERGE INTO`) vào Silver Iceberg. |
| | **Bước 6**: Xử lý biến động SCD Type 2 cho các Dimensions và nạp toàn bộ 5 bảng Fact (`FACT_SALES`, `FACT_PAYMENT`, `FACT_LOYALTY`, `FACT_CASHIER_SHIFT`, `FACT_INVENTORY`) vào bảng tạm Staging `gold.<bảng>__stage_<uuid>` trên ClickHouse. |
| | **Bước 7**: Thực thi lệnh hoán đổi bảng nguyên tử `EXCHANGE TABLES gold.<bảng> AND gold.<bảng>__stage_<uuid>` sang bảng Gold chính thức. |
| | **Bước 8**: Giải phóng khóa `pipeline_lock`, ghi nhận nhật ký thành công và gửi thông báo hoàn tất. |
| **Luồng thay thế** | **Trường hợp 2a (Khóa bận)**: Khóa đang bị chiếm bởi một phiên chạy khác: Hệ thống từ chối chạy đan xen, Airflow đưa tác vụ vào hàng đợi thử lại sau 5 phút. |
| | **Trường hợp 4a (Lỗi tệp nguồn)**: Tệp nguồn Parquet bị hỏng: Hệ thống phát cảnh báo, dừng tiến trình và giữ nguyên trạng thái dữ liệu Gold hiện tại. |
| **Dữ liệu đầu ra** | Dữ liệu giao dịch ngày mới được cập nhật vào ClickHouse; nhật ký thực thi được ghi nhận đầy đủ. |
| **Hậu điều kiện** | Dữ liệu tầng Gold phản ánh đầy đủ doanh thu ngày mới; tính lũy đẳng (Idempotency) được bảo toàn tuyệt đối. |

#### Bảng 2.6: Đặc tả use case UC02 – Đối soát chênh lệch ca thu ngân (Cash Variance Audit)

| Thuộc tính | Nội dung đặc tả chi tiết |
|---|---|
| **Mã Use Case** | **UC02** |
| **Tên Use Case** | Đối soát chênh lệch tiền mặt ca thu ngân (Cash Variance Audit) |
| **Mục tiêu nghiệp vụ** | Tự động tính toán số tiền mặt lý thuyết trong két theo dữ liệu hóa đơn, đối chiếu với số tiền kiểm đếm thực tế của nhân viên thu ngân và gắn nhãn mức độ rủi ro thất thoát tài chính. |
| **Tác nhân chính** | Quản lý cửa hàng, Kế toán kiểm toán (Auditor) |
| **Kích hoạt** | Nhân viên thu ngân thực hiện đóng ca trên máy POS và chốt số tiền mặt kiểm đếm cuối ca. |
| **Tiền điều kiện** | Ca làm việc đã hoàn thành đóng ca; dữ liệu `CashierShift` và `OrderPayment` đã được nạp lên hồ dữ liệu. |
| **Dữ liệu đầu vào** | `opening_cash`, `closing_cash`, danh sách các khoản thanh toán bằng `CASH` thành công thuộc ca trong khoảng `[opened_at, closed_at]`. |
| **Luồng sự kiện chính** | **Bước 1**: Động cơ dữ liệu truy vấn toàn bộ các khoản thanh toán tiền mặt (`CASH`) có trạng thái `SUCCESS` của các đơn hàng `COMPLETED` thuộc phiên ca làm việc. |
| | **Bước 2**: Tính toán tổng tiền mặt thu bán hàng trong ca: `cash_sales_gross = SUM(tender_amount_vnd)`. |
| | **Bước 3**: Tính toán số tiền mặt lý thuyết cuối ca: `expected_cash = opening_cash + cash_sales_gross`. |
| | **Bước 4**: Xác định giá trị chênh lệch tiền két: `variance_amount = closing_cash - expected_cash`. |
| | **Bước 5**: Đối chiếu `variance_amount` với các ngưỡng dung sai kiểm toán để phân loại nhãn `audit_status` (`RISK_HIGH_SHORTAGE`, `SHORTAGE`, `BALANCED`, `SURPLUS`). |
| | **Bước 6**: Ghi nhận kết quả đầy đủ 13 cột vào bảng sự kiện `FACT_CASHIER_SHIFT` và hiển thị lên bảng điều khiển kiểm toán trên Apache Superset. |
| **Luồng thay thế** | **Trường hợp 5a (Thiếu hụt trọng yếu)**: Nếu `variance_amount < -500,000 VND`: Gắn cờ cảnh báo `RISK_HIGH_SHORTAGE` và đẩy bản ghi cảnh báo vào vùng kiểm toán để Quản lý cửa hàng và Kế toán kiểm tra. |
| | **Trường hợp 5b (Thiếu hụt nhỏ / Dôi dư)**: Nếu `-500,000 VND <= variance_amount < 0` gắn nhãn `SHORTAGE`; nếu `variance_amount = 0` gắn nhãn `BALANCED`; nếu `variance_amount > 0` gắn nhãn `SURPLUS`. |
| **Dữ liệu đầu ra** | Bản ghi đối soát ca trong `FACT_CASHIER_SHIFT` với đầy đủ số tiền thực tế, tiền lý thuyết, độ lệch và nhãn cảnh báo. |
| **Hậu điều kiện** | Biên bản đối soát ca được lưu trữ phục vụ đối trừ lương hoặc truy thu tài chính cuối tháng. |

#### Bảng 2.7: Đặc tả use case UC03 – Xử lý và phê duyệt dữ liệu cách ly (Data Steward Remediation)

| Thuộc tính | Nội dung đặc tả chi tiết |
|---|---|
| **Mã Use Case** | **UC03** |
| **Tên Use Case** | Xử lý và phê duyệt dữ liệu cách ly (Data Steward Remediation) |
| **Mục tiêu nghiệp vụ** | Cung cấp quy trình có kiểm soát cho chuyên viên quản trị dữ liệu nhằm rà soát, chỉnh sửa số liệu sai hoặc duyệt bỏ qua cảnh báo đối với các bản ghi vi phạm chất lượng dữ liệu. |
| **Tác nhân chính** | Chuyên viên quản trị dữ liệu (Data Steward) |
| **Kích hoạt** | Data Steward mở trực tiếp cổng quản trị web Java Spring Boot trong mạng nội bộ (`http://localhost:8000`, định danh người xử lý qua `X-Steward-User`, điểm cuối giám sát `/health` trả `HTTP 200`). |
| **Tiền điều kiện** | Bản ghi vi phạm đang ở trạng thái `OPEN` trong sổ cái Quarantine Zone trên MinIO (`quarantine_records/<TABLE>.jsonl`). |
| **Dữ liệu đầu vào** | Khóa định danh tổ hợp `(source_table, source_id, rule_code)`, giá trị dữ liệu thô vi phạm (`raw_value`), chứng từ đối chiếu thực tế và lý do giải trình bắt buộc (`reason`). |
| **Luồng sự kiện chính** | **Bước 1**: Data Steward truy cập bảng điều khiển và duyệt danh sách bản ghi lỗi `OPEN` phân trang phía máy chủ trên giao diện ứng dụng web. |
| | **Bước 2**: Xem chi tiết bản ghi, mã quy tắc DQ bị vi phạm (`rule_code`) và thông điệp lỗi (`rule_message`). |
| | **Bước 3**: Đối chiếu thông tin với hóa đơn gốc hoặc phiếu biên nhận thực tế. |
| | **Bước 4**: Thực hiện một trong các thao tác nghiệp vụ: Chỉnh sửa giá trị số liệu hợp lệ (`Edit`) hoặc Ghi nhận ngoại lệ (`Phê duyệt ngoại lệ` / `ignore` để đóng cảnh báo kiểm toán mà không tự ý đưa bản ghi vi phạm vượt rào vào Silver). |
| | **Bước 5**: Bắt buộc nhập lý do nghiệp vụ giải trình (`reason`) và nhấn nút lưu quyết định. |
| | **Bước 6**: Hệ thống ghi nhận quyết định xử lý kèm người thực hiện (`decided_by`), mốc thời gian (`decided_at`) và `reason` thành tệp bất biến dạng append-only `steward_decisions/<sha256>/<epoch_ms>.json` trên MinIO. |
| | **Bước 7**: Trong phiên chạy kế tiếp của Spark, pipeline đọc quyết định mới nhất: các bản ghi `edit` được nạp lại để tái kiểm định DQ (nếu đạt chuẩn chuyển `RESOLVED` và vào Silver); các bản ghi `ignore`/`reject` vẫn bị chặn khỏi Silver và chỉ phục vụ truy vết kiểm toán. |
| **Luồng thay thế** | **Trường hợp 4a (Dữ liệu rác không thể khắc phục)**: Data Steward chọn thao tác hủy bỏ (`Reject`), nhập `reason` bắt buộc; bản ghi được ghi lịch sử `reject` và không bao giờ được nạp vào tầng Silver. |
| | **Trường hợp 7a (Tái kiểm định thất bại)**: Nếu bản ghi đã sửa (`edit`) vẫn vi phạm quy tắc DQ của Spark, hệ thống giữ bản ghi ở trạng thái `OPEN` tại Quarantine để Data Steward tiếp tục xử lý. |
| **Dữ liệu đầu ra** | Quyết định xử lý được lưu trữ; bản ghi hợp lệ sau tái kiểm định được đưa vào tầng Silver. |
| **Hậu điều kiện** | Dữ liệu sạch được bổ sung vào kho phân tích; tính toàn vẹn và dấu vết kiểm toán được bảo tồn trọn vẹn. |

#### Bảng 2.8: Đặc tả use case UC04 – Nạp bảng đa chiều Gold theo cơ chế Staging Swap

| Thuộc tính | Nội dung đặc tả chi tiết |
|---|---|
| **Mã Use Case** | **UC04** |
| **Tên Use Case** | Nạp bảng đa chiều Gold theo cơ chế Staging Swap (Atomic Gold Publishing) |
| **Mục tiêu nghiệp vụ** | Đảm bảo việc nạp dữ liệu phân tích tầng Gold trên ClickHouse diễn ra an toàn, nguyên tử (Atomic), không làm gián đoạn các truy vấn đang chạy của người dùng trên Dashboard. |
| **Tác nhân chính** | Động cơ xử lý phân tán PySpark, Cơ sở dữ liệu ClickHouse |
| **Kích hoạt** | Được gọi tự động ở giai đoạn cuối của pipeline ETL sau khi hoàn thành chuẩn hóa dữ liệu Silver. |
| **Tiền điều kiện** | Bảng đích chính thức trên ClickHouse đang hoạt động bình thường; dữ liệu chuẩn bị nạp đã sẵn sàng tại Silver. |
| **Dữ liệu đầu vào** | Tập dữ liệu Fact và Dimension đã được chuẩn bị đầy đủ khóa thay thế và số đo. |
| **Luồng sự kiện chính** | **Bước 1**: Hệ thống tạo một bảng tạm Staging ngay trong cơ sở dữ liệu `gold` (`gold.<table_name>__stage_<uuid>`) có cùng cấu trúc DDL với bảng đích chính thức. |
| | **Bước 2**: PySpark nạp toàn bộ dữ liệu mới và dữ liệu lịch sử vào bảng tạm Staging. |
| | **Bước 3**: Thực hiện kiểm tra tính toàn vẹn (Data Quality Gate) trên bảng Staging: kiểm tra số dòng nạp khớp kỳ vọng, tính duy nhất của khóa chính (`uniqExact == count`) và không có khóa thay thế NULL. |
| | **Bước 4**: Thực thi câu lệnh hoán đổi bảng nguyên tử: `EXCHANGE TABLES gold.<table_name> AND gold.<table_name>__stage_<uuid>`. |
| | **Bước 5**: ClickHouse thực hiện hoán đổi con trỏ siêu dữ liệu trong bộ nhớ trong vài mili-giây. Người dùng Dashboard nhìn thấy dữ liệu mới tức thời mà không bị gián đoạn. |
| | **Bước 6**: Xóa bỏ bảng tạm sau khi hoàn tất hoán đổi để giải phóng tài nguyên lưu trữ. |
| **Luồng thay thế** | **Trường hợp 3a (Kiểm tra Staging thất bại)**: Bảng Staging bị rỗng hoặc vi phạm tính toàn vẹn khóa: Hệ thống hủy bỏ tiến trình hoán đổi, phát cảnh báo lỗi; bảng đích chính thức vẫn giữ nguyên trạng thái cũ phục vụ người dùng bình thường. |
| **Dữ liệu đầu ra** | Bảng Gold chính thức được cập nhật dữ liệu mới nhất mà không trải qua bất kỳ thời điểm chết (Downtime) nào. |
| **Hậu điều kiện** | Tính toàn vẹn số liệu tầng phân tích được bảo vệ tuyệt đối ngay cả khi tiến trình nạp gặp sự cố giữa chừng. |

### 2.2.6. Đặc tả 4 bài toán nghiệp vụ trọng tâm

Để người đọc dễ dàng theo dõi và kiểm chứng các quy tắc số học, toàn bộ bốn bài toán nghiệp vụ dưới đây được mô hình hóa dựa trên một nhóm dữ liệu minh họa xuyên suốt:

#### a) Quản lý doanh thu thanh toán đa phương thức chia tách (Split-tender Payment)
- **Tình huống phát sinh**: Một khách hàng mua sắm tại siêu thị TC MART có giỏ hàng trị giá lớn. Khách hàng sử dụng voucher giảm giá, sau đó trả một phần bằng tiền mặt có trong ví và quẹt mã QR MoMo cho phần tiền còn lại.
- **Dữ liệu sử dụng**: Bảng `Orders` (chứa tổng tiền hàng `total_amount` và chiết khấu `discount_amount`), `OrderDetail` (chứa từng dòng hàng `line_total`), và `OrderPayment` (chứa từng khoản thanh toán `tender_amount_vnd`).
- **Quy tắc toán học - Quy tắc phân bổ chiết khấu (Discount Allocation Rule)**:
  Chiết khấu của đơn hàng phải được phân bổ tỷ lệ xuống từng dòng hàng dựa trên tỷ trọng thành tiền của dòng đó trên tổng giá trị giỏ hàng:
  $$	ext{line\_discount}_i = 	ext{discount\_amount} 	imes \left( \frac{	ext{line\_total}_i}{\sum_{k=1}^n 	ext{line\_total}_k} 
ight)$$
  $$	ext{line\_net\_amount}_i = 	ext{line\_total}_i - 	ext{line\_discount}_i$$
- **Ví dụ số học minh họa cụ thể xuyên suốt**:
  Xét đơn hàng `#ORD-20261018-001` gồm hai mặt hàng:
  - Dòng 1: 3 hộp sữa tươi TH True Milk 1L, đơn giá 32.000 VNĐ $
ightarrow$ `line_total_1` = 96.000 VNĐ.
  - Dòng 2: 2 chai dầu ăn Simply 1L, đơn giá 65.000 VNĐ $
ightarrow$ `line_total_2` = 130.000 VNĐ.
  - Tổng tiền hàng trước chiết khấu: $	ext{subtotal} = 96.000 + 130.000 = 226.000	ext{ VNĐ}$.
  - Khách áp dụng mã voucher `VOUCHER-20K` giảm giá 20.000 VNĐ $
ightarrow$ Số tiền thực tế khách phải trả: $	ext{total\_due} = 226.000 - 20.000 = 206.000	ext{ VNĐ}$.
  - Phân bổ chiết khấu xuống từng dòng hàng:
    - Dòng 1: $	ext{discount}_1 = 20.000 	imes (96.000 / 226.000) = 8.496	ext{ VNĐ} 
ightarrow 	ext{line\_net}_1 = 87.504	ext{ VNĐ}$.
    - Dòng 2: $	ext{discount}_2 = 20.000 	imes (130.000 / 226.000) = 11.504	ext{ VNĐ} 
ightarrow 	ext{line\_net}_2 = 118.496	ext{ VNĐ}$.
  - Thanh toán chia tách: Khách hàng thanh toán bằng 2 khoản:
    - Khoản 1: Tiền mặt (`CASH`) = 100.000 VNĐ.
    - Khoản 2: Ví điện tử (`MOMO_QR`) = 106.000 VNĐ.
    - Tổng thanh toán: $100.000 + 106.000 = 206.000	ext{ VNĐ}$ (cân bằng 100% với số tiền phải trả).
- **Thiết kế lưu trữ tại kho dữ liệu Gold**:
  - `FACT_SALES` lưu hai dòng tương ứng hai mặt hàng với doanh thu thuần lần lượt là 87.504 VNĐ và 118.496 VNĐ (tổng là 206.000 VNĐ).
  - `FACT_PAYMENT` lưu hai dòng tương ứng hai khoản tiền 100.000 VNĐ và 106.000 VNĐ (tổng thanh toán là 206.000 VNĐ).
  - Hai bảng Fact tách biệt giúp trả lời độc lập: "Doanh thu sữa TH True Milk là bao nhiêu?" (lấy từ `FACT_SALES`) và "Doanh thu qua ví MoMo là bao nhiêu?" (lấy từ `FACT_PAYMENT`) mà không bao giờ bị nhân đôi số liệu.
- **Phạm vi thực nghiệm (Trung thực học thuật)**: Mô hình dữ liệu và logic `BuildFactPayment.py` đã hỗ trợ đầy đủ giao dịch thanh toán chia tách (đã kiểm thử đơn vị với kịch bản 1 đơn gồm 2 phương thức thanh toán sinh 2 `payment_key` duy nhất). Trên tập dữ liệu mẫu sinh từ `02_nap_du_lieu_mau_pos.sql` hiện tại, mỗi đơn hàng phát sinh một phương thức thanh toán; việc mở rộng bộ sinh nguồn POS nhiều phương thức trên cùng một hóa đơn được định vị ở nhóm **Đề xuất mở rộng**.

#### b) Kiểm toán chênh lệch két tiền mặt và giám sát tỷ giá ngoại tệ
- **Tình huống phát sinh**: Cuối ca làm việc, nhân viên thu ngân mở két đếm toàn bộ tiền mặt và nhập vào hệ thống để bàn giao cho ca sau hoặc nộp về phòng tài vụ.
- **Công thức kiểm toán chênh lệch két**:
  $$	ext{expected\_cash} = 	ext{opening\_cash} + 	ext{cash\_sales\_gross} - 	ext{cash\_refund}$$
  $$	ext{variance\_amount} = 	ext{closing\_cash\_actual} - 	ext{expected\_cash}$$
- **Ví dụ số học minh họa cụ thể xuyên suốt**:
  Xét ca làm việc chiều của thu ngân Nguyễn Văn A tại quầy 02 (`STORE-001`):
  - Số tiền lẻ nhận đầu ca: `opening_cash` = 1.000.000 VNĐ.
  - Tổng tiền mặt thu bán hàng trong ca (tính từ các đơn thanh toán `CASH` thành công): `cash_sales_gross` = 4.500.000 VNĐ.
  - Tiền hoàn trả khách bằng tiền mặt: `cash_refund` = 0 VNĐ.
  - Số tiền mặt lý thuyết trong két phải có: $	ext{expected\_cash} = 1.000.000 + 4.500.000 - 0 = 5.500.000	ext{ VNĐ}$.
  - Số tiền kiểm đếm thực tế của thu ngân khi đóng ca: `closing_cash` = 4.900.000 VNĐ.
  - Chênh lệch két: $	ext{variance\_amount} = 4.900.000 - 5.500.000 = -600.000	ext{ VNĐ}$.
  - Do mức thiếu hụt âm 600.000 VNĐ vượt ngưỡng cảnh báo trọng yếu 500.000 VNĐ, hệ thống tự động gán nhãn trạng thái `RISK_HIGH_SHORTAGE` và gửi cảnh báo tới Quản lý siêu thị và Kiểm toán viên. Cần lưu ý: Số liệu này cung cấp bằng chứng cho quá trình xác minh (thu ngân trả nhầm tiền thừa hoặc chưa nhập phiếu đổi trả), không vội vàng quy kết ngay thành hành vi tham ô gian lận.

Dữ liệu kết xuất bàn giao ca từ máy POS được minh họa cụ thể tại Bảng 2.9:

#### Bảng 2.9: Cấu trúc dữ liệu mẫu đối soát ca thu ngân (`FACT_CASHIER_SHIFT`)

| shift_id | store_id | employee_id | opened_at | closed_at | opening_cash | cash_sales_gross | expected_cash | closing_cash | variance_amount | audit_status |
|---|---|---|---|---|---|---|---|---|---|---|
| `1001` | `1` | `12` | 2026-10-18 06:00:00 | 2026-10-18 14:00:00 | 1000000 | 4500000 | 5500000 | 4900000 | -600000 | `RISK_HIGH_SHORTAGE` |
| `1002` | `1` | `18` | 2026-10-18 14:00:00 | 2026-10-18 22:00:00 | 1000000 | 6200000 | 7200000 | 7200000 | 0 | `BALANCED` |
| `1003` | `2` | `45` | 2026-10-18 06:00:00 | 2026-10-18 14:00:00 | 800000 | 3800000 | 4600000 | 4620000 | +20000 | `SURPLUS` |

- **Giám sát tỷ giá ngoại tệ (Phạm vi Đề xuất mở rộng)**:
  Hệ thống thiết kế công thức tính độ lệch tương đối giữa tỷ giá thu ngân áp dụng tại quầy ($Rate_{pos}$) với tỷ giá tham chiếu từ nguồn ngoại tệ ($Rate_{api}$):
  $$\text{rate\_deviation\_pct} = \left| \frac{\text{Rate}_{pos} - \text{Rate}_{api}}{\text{Rate}_{api}} \right| \times 100\%$$
  - $\le 1.5\%$: Biên độ biến động tỷ giá bình thường, hệ thống chấp nhận giao dịch.
  - $1.5\% - 3.0\%$: Biến động tỷ giá đáng lưu ý, gắn nhãn cảnh báo để kế toán theo dõi.
  - $> 3.0\%$: Biến động bất thường nghiêm trọng, gắn cờ `SUSPICIOUS_FX_RATE` để kiểm toán điều tra.
  - *Ghi chú phạm vi*: Trong bộ dữ liệu thực nghiệm hiện tại của TC MART, 100% giao dịch POS sử dụng đồng nội tệ (`VND`, `exchange_rate = 1.0`). Module `AuditFxAndWeather.py` đã được cài đặt logic kiểm toán và kiểm thử đơn vị; việc tích hợp gọi API tỷ giá thực tế (Open Exchange Rates API) cho giao dịch `USD`/`EUR` thuộc phạm vi **Đề xuất mở rộng**.

#### c) Quản trị tiếp nhận tồn kho và thỏa thuận mức dịch vụ (SLA) nhà cung cấp
Đánh giá hiệu quả cung ứng của nhà cung cấp dựa trên dữ liệu phiếu nhập kho GRN thông qua 3 chỉ số thành phần:
- **Tỷ lệ đáp ứng số lượng hàng (Quantity Fulfillment Rate)**:
  $$SLA_{quantity} = \frac{\sum 	ext{received\_quantity}}{\sum 	ext{order\_quantity}} 	imes 100\%$$
- **Tỷ lệ nghiệm thu chất lượng hàng hóa (Quality Acceptance Rate)**:
  $$SLA_{quality} = \frac{\sum 	ext{accepted\_quantity}}{\sum 	ext{received\_quantity}} 	imes 100\%$$
- **Tỷ lệ giao hàng đúng hạn (On-time Delivery Rate)**:
  $$SLA_{ontime} = \frac{N_{	ext{on\_time\_deliveries}}}{N_{	ext{total\_deliveries}}} 	imes 100\%$$
  *(Một chuyến giao hàng được coi là đúng hạn khi $	ext{actual\_delivery\_date} \le 	ext{expected\_delivery\_date} + 30	ext{ phút dung sai kẹt xe}$).*
- **Ví dụ tính toán**: Từ tệp `GRN-20261018-001` tại Bảng 2.1 và 2.2:
  - Tổng số lượng đặt: $500 + 300 = 800$ hộp.
  - Tổng số lượng giao: $500 + 300 = 800$ hộp $
ightarrow SLA_{quantity} = 800 / 800 = 100\%$.
  - Số lượng nghiệm thu đạt chuẩn: $500 + 290 = 790$ hộp (10 hộp bị từ chối do móp méo) $
ightarrow SLA_{quality} = 790 / 800 = 98.75\%$.
  - Thời gian dự kiến: 08:00:00; Thời gian thực tế: 08:15:30 $
ightarrow$ Giao hàng đúng hạn.

#### d) Đối soát chéo điểm bán POS và cổng thanh toán Fintech
- **Tình huống phát sinh**: Khách hàng quét mã VNPay trừ tiền thành công, nhưng do rớt mạng cục bộ, máy POS không in được hóa đơn. Cuối ngày, kế toán cần đối chiếu tệp sao kê từ VNPay với dữ liệu POS để khớp nối doanh thu.
- **Giải thuật đối soát**: Thực hiện phép nối ngoài toàn phần (Full Outer Join) giữa giao dịch thanh toán POS và sao kê cổng thanh toán dựa trên mã tham chiếu chung (`pos_reference_id`):

#### Hình 2.8: Sơ đồ tuần tự quy trình đối soát chéo liên nguồn POS và Fintech

Phân tích Hình 2.8 cho thấy giải thuật tự động phân loại giao dịch thành năm nhóm trạng thái rõ ràng:
1. `MATCHED_CLEAN`: Giao dịch có mặt ở cả hai phía POS và Fintech, khớp hoàn toàn về giá trị tiền `gross_amount` và trạng thái thành công $
ightarrow$ Nạp vào Silver nạp thẻ thanh toán an toàn.
2. `AMOUNT_MISMATCH`: Khớp mã giao dịch nhưng số tiền ghi nhận tại POS khác số tiền sao kê của cổng thanh toán $
ightarrow$ Gắn nhãn lệch tiền, chuyển kế toán kiểm tra lại hóa đơn gốc.
3. `STATUS_CONFLICT`: Mã khớp nhưng một phía ghi nhận `SUCCESS`, phía còn lại ghi `FAILED` $
ightarrow$ Gắn cờ xung đột trạng thái thanh toán.
4. `MISSING_IN_POS`: Cổng thanh toán ghi nhận giao dịch thành công nhưng POS không có bản ghi tương ứng (đơn hàng treo) $
ightarrow$ Cảnh báo khách hàng đã bị trừ tiền nhưng chưa nhận hàng để nhân viên liên hệ hỗ trợ hoặc hoàn tiền.
5. `MISSING_IN_GATEWAY`: POS ghi nhận đơn hàng thành công qua VNPay nhưng tệp sao kê của VNPay chưa thấy xuất hiện. Cần lưu ý: Trường hợp này có thể do giao dịch phát sinh sát giờ chốt sổ nửa đêm (23:55) và được cổng thanh toán đẩy sang kỳ quyết toán ngày hôm sau (T+1), hoặc do thu ngân xuất khống hóa đơn. Hệ thống gắn nhãn theo dõi và chờ đối soát chu kỳ tiếp theo trước khi kết luận.

### 2.2.7. Yêu cầu phi chức năng

Hệ thống TC MART Data Lakehouse được thiết kế đáp ứng các tiêu chuẩn phi chức năng nghiêm ngặt nhằm đảm bảo tính ổn định và toàn vẹn dữ liệu trong môi trường sản xuất:

| Nhóm yêu cầu | Chỉ tiêu thiết kế | Cơ chế kiểm chứng trong thiết kế | Tình huống minh họa cụ thể |
|---|---|---|---|
| **Tính lũy đẳng (Idempotency)** | 100% các job batch | Ghi đè phân vùng thời gian `run_date` và cơ chế khóa file lock | Nếu tác vụ nạp ngày 18/10 bị lỗi mạng giữa chừng, khi Airflow chạy lại cùng ngày đó, hệ thống sẽ ghi đè toàn bộ phân vùng ngày 18/10 thay vì cộng dồn, đảm bảo doanh thu báo cáo không bao giờ bị nhân đôi. |
| **Tính toàn vẹn dữ liệu Gold** | Zero Downtime & Zero Corruption | Công bố dữ liệu bằng bảng tạm Staging và `EXCHANGE TABLES` nguyên tử | Trong suốt 15 phút Spark đang nạp Fact Sales mới vào bảng Staging, người dùng trên Dashboard vẫn truy vấn bảng chính thức bình thường. Lệnh hoán đổi diễn ra trong vài mili-giây, người dùng không bao giờ thấy trạng thái bảng rỗng. |
| **Ngân sách tài nguyên** | $\le 7.28$ GB RAM Docker | Cấu hình giới hạn bộ nhớ cứng (mem_limit) cho từng container | Đảm bảo toàn bộ 10 container (Spark, ClickHouse, MinIO, Airflow, PostgreSQL, Java App) vận hành ổn định trên máy trạm 16GB RAM mà không gây treo máy hay kích hoạt trình hủy tiến trình (OOM Killer). |
| **Bảo mật và Kiểm toán** | Lịch sử bất biến 100% | Ghi nhận Audit Trail cho mọi thao tác tại vùng Quarantine | Data Steward khi duyệt Ignore Rule cho bản ghi lỗi bắt buộc phải nhập lý do giải trình; hệ thống lưu vĩnh viễn ID người duyệt, thời điểm và nội dung sửa để phục vụ thanh tra nội bộ. |

## 2.3. Thiết kế kiến trúc tổng thể, vùng cách ly lỗi và phân bổ tài nguyên Docker

Để đáp ứng đầy đủ các yêu cầu nghiệp vụ và kỹ thuật đã phân tích, mục này thiết kế kiến trúc kỹ thuật tổng thể cho hệ thống TC MART Data Lakehouse theo mô hình phân tầng Medallion kết hợp Vùng cách ly dữ liệu lỗi (Quarantine Zone); thiết lập cơ chế khóa tiến trình lũy đẳng; và quy hoạch hạn mức tài nguyên bộ nhớ tối ưu cho môi trường Docker.

### 2.3.1. Sơ đồ kiến trúc tổng thể hệ thống (Architecture Blueprint)

Hệ thống được thiết kế theo mô hình kiến trúc Data Lakehouse hiện đại gồm ba tầng logic Medallion (Bronze - Silver - Gold), kết hợp hệ sinh thái lưu trữ đối tượng tương thích Amazon S3, động cơ tính toán phân tán trong bộ nhớ và cơ sở dữ liệu phân tích hướng cột tốc độ cao:

#### Hình 2.9: Sơ đồ kiến trúc tổng thể hệ sinh thái đa nguồn TC MART Data Lakehouse

Phân tích sâu luồng dữ liệu (Data Journey) trong sơ đồ Hình 2.9 cho thấy đường đi mạch lạc của một bản ghi giao dịch từ nguồn phát sinh đến tầng phân tích phục vụ:
1. **Tầng Nguồn đa dạng (Source Systems)**: Bao gồm cơ sở dữ liệu quan hệ bán lẻ POS SQL Server, các tệp bảng tính chứng từ nhập kho Excel (GRN), tệp sao kê Fintech và kiểm kê kho CSV, luồng sự kiện thương mại điện tử JSON Lines và các dịch vụ giao diện lập trình ứng dụng REST API tỷ giá/thời tiết.
2. **Tầng Bronze (Raw Storage Zone)**: Đóng vai trò kho lưu trữ thô nguyên bản được triển khai trên khoang chứa `tcmart-bronze` của MinIO [13]. Dữ liệu từ các nguồn được trích xuất và nạp vào Bronze mà không làm biến đổi cấu trúc hay nội dung. Dữ liệu bảng được tổ chức lưu trữ dưới dạng định dạng cột Apache Parquet phân vùng theo ngày thu thập `run_date`, trong khi các tệp Excel, CSV, JSONL được bảo tồn nguyên vẹn định dạng gốc. Tầng Bronze mang tính bất biến (Immutable), đóng vai trò bản sao lưu lịch sử cho phép tái tạo lại toàn bộ quy trình khi cần thay đổi thuật toán hoặc khắc phục sự cố.
3. **Tầng Động cơ xử lý phân tán (Apache Spark Engine)**: PySpark [3], [6] đóng vai trò động cơ tính toán trung tâm chạy trên môi trường bộ nhớ phân tán. Spark nạp dữ liệu từ Bronze, thực thi các bước làm sạch, chuẩn hóa kiểu dữ liệu, thẩm định lược đồ và kiểm định chất lượng dữ liệu thông qua cổng Data Quality Gate.
4. **Vùng cách ly dữ liệu lỗi (Quarantine Zone)**: Tọa lạc tại khoang chứa `tcmart-quarantine` trên MinIO. Bất kỳ bản ghi nào vi phạm các quy tắc nghiệp vụ số học đều bị PySpark tách luồng và đẩy vào Quarantine Zone dưới dạng Parquet kèm siêu dữ liệu lỗi. Ứng dụng web Java Spring Boot cung cấp giao diện cho chuyên viên quản trị dữ liệu (Data Steward) xem xét, chỉnh sửa và phê duyệt có kiểm soát.
5. **Tầng Silver (Cleaned & Conformed Zone)**: Dữ liệu đạt chuẩn sau khi vượt qua cổng DQ Gate được nạp vào khoang chứa `tcmart-silver` trên MinIO dưới định dạng bảng bảng mở Apache Iceberg [11]. Tầng Silver xử lý khử trùng lặp bản ghi, quản trị lịch sử biến động cho các bảng chiều theo chuẩn SCD Type 2 và thực thi các giải thuật đối soát liên nguồn (Fintech reconciliation).
6. **Tầng Gold (Serving & Analytical Zone)**: Được lưu trữ trên hệ quản trị cơ sở dữ liệu phân tích hướng cột ClickHouse [7], [10]. Dữ liệu từ Silver được mô hình hóa theo cấu trúc Galaxy Schema gồm 7 bảng chiều và 5 bảng sự kiện Fact. Dữ liệu được nạp vào ClickHouse thông qua cơ chế bảng tạm Staging và lệnh hoán đổi bảng nguyên tử `EXCHANGE TABLES`, đảm bảo tính sẵn sàng cao và không bao giờ làm gián đoạn các truy vấn đang chạy trên Apache Superset.
7. **Tầng Điều phối luồng công việc (Apache Airflow)**: Apache Airflow [12] giữ vai trò nhạc trưởng trung tâm, lập lịch định kỳ tự động hóa hàng ngày, quản lý các đồ thị có hướng không chu trình (DAG) và kiểm soát phụ thuộc giữa các tác vụ.

### 2.3.2. Thiết kế vùng cách ly dữ liệu lỗi (Quarantine Zone) & Vòng đời bản ghi

#### a) Danh mục quy tắc kiểm soát chất lượng dữ liệu
Nhằm bảo vệ kho dữ liệu phân tích khỏi các số liệu rác hoặc dữ liệu sai lệch, hệ thống thiết lập bộ quy tắc kiểm định chất lượng dữ liệu (DQ Rules) tự động thực thi tại đường ống Spark:

#### Bảng 2.10: Danh mục mã lỗi và chính sách xử lý tại vùng cách ly Quarantine Zone

| Mã vi phạm (Rule Code) | Mức độ nghiêm trọng | Ràng buộc nghiệp vụ kiểm tra | Hành động tự động của Pipeline | Chính sách xử lý của Data Steward |
|---|---|---|---|---|
| `DQ_ERR_INVALID_QUANTITY` | CỰC KỲ CAO (CRITICAL) | Số lượng mua `quantity > 0` và `quantity <= 1000` | Cách ly dòng hàng vi phạm vào Quarantine | Kiểm tra hóa đơn gốc, sửa số lượng đúng |
| `DQ_ERR_NEGATIVE_AMOUNT` | CỰC KỲ CAO (CRITICAL) | Đơn giá và thành tiền `unit_price >= 0`, `line_total >= 0` | Cách ly dòng hàng vi phạm vào Quarantine | Cập nhật lại đơn giá từ danh mục chuẩn |
| `DQ_ERR_DISCOUNT_EXCEEDS` | CAO (HIGH) | Chiết khấu dòng `line_discount <= line_total` | Cách ly bản ghi vi phạm | Điều chỉnh chiết khấu không vượt giá trị dòng |
| `DQ_ERR_UNMATCHED_FK` | TRUNG BÌNH (MEDIUM) | Khóa ngoại `customer_id` hoặc `voucher_id` không tồn tại | Gán mã thành viên chưa xác định (ID = 0) | Rà soát thông tin hội viên, cập nhật đúng mã |
| `DQ_ERR_INVALID_DATE` | CAO (HIGH) | Ngày kết thúc ca `closed_at >= opened_at` | Cách ly phiên ca thu ngân | Xác minh nhật ký đăng nhập, sửa lại giờ đóng ca |
| `DQ_ERR_EXCEED_TOLERANCE` | CẢNH BÁO (WARNING) | Chênh lệch tiền két ca thu ngân `variance > 500k` | Nạp vào Gold kèm cờ cảnh báo rủi ro | Chuyển biên bản cho Kế toán và Quản lý cửa hàng |

#### b) Máy trạng thái vòng đời bản ghi cách ly (Quarantine Lifecycle State Machine)
Mỗi bản ghi khi bị chuyển hướng vào vùng cách ly đều trải qua một vòng đời quản trị chặt chẽ được quản lý thông qua máy trạng thái năm nấc:

#### Hình 2.10: Sơ đồ máy trạng thái vòng đời bản ghi cách ly lỗi (Quarantine State Machine)

Phân tích sâu luồng chuyển dịch trạng thái trong Hình 2.10 (đồng bộ với `QuarantineStore.py`, `MaintainQuarantineLifecycle.py` và ứng dụng Java Spring Boot Data Steward):
- **Trạng thái 1 – `OPEN` (Đang mở, chờ xử lý)**: Khi động cơ PySpark phát hiện bản ghi vi phạm quy tắc DQ (khai báo trong `src/shared/config_data_quality.yml`, ví dụ `DQ_OD_01` số lượng `<= 0` hoặc `DQ_CUST_02` điểm tích lũy vượt ngưỡng), bản ghi được ghi vào sổ cái Iceberg `tcmart_catalog.default.quarantine_records` với trạng thái mặc định `OPEN` và xuất tệp JSONL nguyên tử (`quarantine_records/<TABLE>.jsonl`) lên MinIO. Bản ghi vi phạm bị chặn lại, không đi tiếp vào tầng Silver.
- **Tương tác của Data Steward qua giao diện web Java Spring Boot (truy cập trực tiếp nội bộ, định danh người xử lý qua `X-Steward-User` và giám sát sức khỏe qua `/health`)**: Data Steward xem chi tiết bản ghi `OPEN`, đối chiếu chứng từ gốc và thực hiện một trong ba nhánh quyết định (mọi nhánh đều **bắt buộc nhập lý do `reason`** và ghi thành tệp lịch sử bất biến append-only `steward_decisions/<sha256>/<epoch_ms>.json` kèm `decided_by` và `decided_at`):
  - **Nhánh Chỉnh sửa (`edit`)**: Data Steward chỉnh sửa trường dữ liệu hợp lệ dựa trên chứng từ gốc và lưu quyết định. Thao tác này **chưa đưa bản ghi vào tầng Silver** mà đánh dấu chờ pipeline tái kiểm định (`EDITED_PENDING_RECHECK`).
  - **Nhánh Phê duyệt ngoại lệ (`Phê duyệt ngoại lệ` / `ignore`)**: Ghi nhận xác nhận ngoại lệ kiểm toán có lý do giải trình trên giao diện Steward để đóng cảnh báo vận hành. Theo nguyên tắc bảo toàn chất lượng dữ liệu, thao tác này **không tự ý đưa bản ghi vi phạm vượt rào vào tầng Silver** mà chỉ lưu dấu vết kiểm toán bất biến.
  - **Nhánh Hủy bỏ (`reject`)**: Áp dụng cho bản ghi rác không thể khắc phục; đóng hồ sơ và loại bỏ khỏi đường ống nạp Silver.
- **Tiến trình Tái kiểm định tự động (Automated Re-validation)**: Trong phiên chạy kế tiếp của `CleanseAndValidateData.py`, Spark đọc quyết định mới nhất trong `steward_decisions/<sha256>/`, tái kiểm định toàn bộ quy tắc DQ đối với bản ghi `edit`. Nếu đạt chuẩn, bản ghi được chuyển sang trạng thái **`RESOLVED`** và hợp nhất vào tầng Silver; nếu vẫn vi phạm, bản ghi giữ nguyên trạng thái `OPEN`.
- **Bảo trì vòng đời tự động (`EXPIRED` và `OUTDATED`)**: Cuối mỗi phiên DAG `tcmart_daily_incremental`, tác vụ `MaintainQuarantineLifecycle.py` tự động rà soát sổ cái `quarantine_records`:
  - **`EXPIRED` (Hết hạn SLA)**: Tự động chuyển các bản ghi nằm ở trạng thái `OPEN` quá **30 ngày** chưa được xử lý sang trạng thái `EXPIRED`.
  - **`OUTDATED` (Lỗi thời)**: Tự động chuyển các bản ghi `OPEN` sang trạng thái `OUTDATED` khi bảng Silver tương ứng đã có phiên bản hợp lệ mới hơn cho cùng định danh nghiệp vụ `(source_table, source_id)`.
  - Sau khi cập nhật, tác vụ xuất lại toàn bộ snapshot `quarantine_records/<TABLE>.jsonl` chỉ gồm các bản ghi còn `OPEN` để giao diện Data Steward luôn phản ánh đúng thực tế.

### 2.3.3. Bảng phân bổ hạn mức tài nguyên bộ nhớ cho máy trạm 16GB RAM

Do toàn bộ hệ thống được triển khai bằng Docker Compose trên máy trạm đơn thể cấu hình **16 GB RAM (macOS Intel x86_64)**, việc hoạch định hạn mức bộ nhớ cứng (`mem_limit`, `mem_reservation`) và tách pha khởi động cho từng dịch vụ là yêu cầu kỹ thuật sống còn nhằm tránh tràn bộ nhớ (Out-of-Memory – OOM Crash):

#### Bảng 2.11: Bảng phân bổ hạn mức tài nguyên bộ nhớ Docker Containers (7 container thực tế)

| STT | Container thực tế | Image | Pha vận hành | Vai trò trong hệ sinh thái | `mem_limit` | `mem_reservation` |
|---|---|---|---|---|---:|---:|
| 1 | `tcmart-mssql` | `mcr.microsoft.com/mssql/server:2022-latest` | Pha 1 (`sources`) | CSDL nguồn OLTP 16 bảng POS (`retail_pos_db`) | `1.50 GB` | `1.00 GB` |
| 2 | `tcmart-minio` | `minio/minio:RELEASE.2024-03-15T01-07-19Z` | Pha 1 (`sources`) | Kho lưu trữ đối tượng Bronze/Silver/Quarantine | `0.50 GB` | `0.25 GB` |
| 3 | `tcmart-clickhouse` | `clickhouse/clickhouse-server:24.3` | Pha 2 (`lakehouse`) | CSDL phân tích hướng cột Gold (`database gold`) | `1.50 GB` | `1.00 GB` |
| 4 | `tcmart-airflow-db` | `postgres:15-alpine` | Pha 2 (`lakehouse`) | CSDL siêu dữ liệu của Apache Airflow | `0.25 GB` | `0.125 GB` |
| 5 | `tcmart-airflow` | Custom `apache/airflow:2.9.3` | Pha 2 (`lakehouse`) | Điều phối DAG (webserver + scheduler) & chạy PySpark `local[2]` dùng 6 JAR offline tại `/opt/spark-jars` | `2.50 GB` | `1.00 GB` |
| 6 | `tcmart-steward` | Custom Java 17 Spring Boot | Pha 2 (`lakehouse`) | Ứng dụng web Data Steward (Audit Trail + `/health`) | `0.50 GB` | `0.25 GB` |
| 7 | `tcmart-superset` | `apache/superset:3.1.0` | Pha 3 (`bi`) | Nền tảng trực quan hóa BI (4 dashboards, 21 charts, auto-import) | `0.75 GB` | `0.50 GB` |
| **TỔNG** | **7 Container (vận hành theo pha)** | | | **Tổng hạn mức cộng gộp (không bật đồng thời Pha 2 & Pha 3)** | **7.50 GB** | **4.125 GB** |

Để đảm bảo an toàn tài nguyên trên máy 16 GB RAM, hệ thống áp dụng chiến lược khởi động theo pha qua `Makefile` (tuyệt đối không bật đồng thời `tcmart-airflow` và `tcmart-superset`):
- **Pha 1 (`make up-sources`)**: Khởi động `tcmart-mssql` và `tcmart-minio`, đồng thời tự động kiểm tra/khởi tạo đủ 16 bảng nguồn POS.
- **Pha 2 (`make up-lakehouse`)**: Khởi động `tcmart-clickhouse`, `tcmart-airflow-db`, `tcmart-airflow` (chạy PySpark `local[2]` giới hạn `512m` driver/executor, `shuffle.partitions=4`, nạp sẵn 6 connector JAR tại `/opt/spark-jars` không phụ thuộc mạng) và `tcmart-steward`.
- **Pha 3 (`make up-bi`)**: Sau khi pipeline ETL hoàn tất và đã dừng `tcmart-airflow`/`tcmart-airflow-db`/`tcmart-mssql`/`tcmart-steward` để giải phóng >3 GB RAM, hệ thống bật `tcmart-superset` kết nối trực tiếp `tcmart-clickhouse` (tổng chỉ ~1.2 GB RAM) để khai thác 4 Dashboard phân tích.

### 2.3.4. Thiết kế luồng xử lý dữ liệu và kịch bản tuần tự có khóa an toàn

Nhằm ngăn chặn triệt để hiện tượng xung đột tài nguyên hoặc chạy đan xen nhiều phiên xử lý đồng thời làm nhân bản dữ liệu, quy trình nạp dữ liệu tăng trưởng hàng ngày được thiết kế với cơ chế khóa tiến trình lũy đẳng (Idempotent Pipeline Lock) [2]:

#### Hình 2.11: Sơ đồ tuần tự quy trình nạp dữ liệu tăng trưởng Idempotent có khóa an toàn

Phân tích sâu kịch bản thực thi tuần tự trong Hình 2.11:
1. **Kiểm tra và chiếm dụng khóa độc quyền**: Vào 01:00 sáng hàng ngày, Airflow Scheduler kích hoạt tác vụ nạp dữ liệu POS. Bước đầu tiên của tiến trình là kiểm tra sự tồn tại của tệp khóa `/tmp/tcmart_pos_pipeline.lock`. Nếu khóa chưa tồn tại, tiến trình tạo tệp khóa và ghi mã định danh phiên chạy (PID) vào tệp. Nếu khóa đang bị chiếm dụng bởi một phiên chạy khác, tiến trình ngay lập tức từ chối chạy, phát tín hiệu bận và yêu cầu Airflow đưa tác vụ vào hàng đợi thử lại (Retry) sau 5 phút.
2. **Trích xuất tăng trưởng và lưu trữ Bronze Zone**: Spark kết nối tới SQL Server, đọc các bản ghi mới hoặc sửa đổi phát sinh trong ngày `run_date`, ghi vào khoang chứa `tcmart-bronze` dưới dạng tệp Parquet theo `ingest_date` / `batch_id`, rồi ghi dấu commit `_BATCH_COMMITTED` khi đủ 16/16 bảng.
3. **Làm sạch, kiểm định DQ và phân luồng**: Spark chỉ đọc các lô đã có `_BATCH_COMMITTED`, chuẩn hóa tên/định dạng và chạy qua bộ quy tắc DQ Gate. Các bản ghi lỗi được ghi vào sổ cái Iceberg `quarantine_records` và xuất JSONL lên `tcmart-quarantine`; các bản ghi hợp lệ được hợp nhất vào các bảng Iceberg tại `tcmart-silver` và cập nhật lịch sử SCD Type 2.
4. **Công bố dữ liệu Gold bằng kỹ thuật Staging Swap**: Dữ liệu các bảng Dim và 5 bảng Fact từ Silver được Spark nạp vào bảng tạm trung gian trong cùng database Atomic `gold.<bảng>__stage_<uuid>`. Sau khi kiểm tra tính toàn vẹn trên bảng tạm (số dòng, tính duy nhất khóa chính, không NULL khóa thay thế), lệnh `EXCHANGE TABLES gold.<bảng> AND gold.<bảng>__stage_<uuid>` được thực thi tức thời trên ClickHouse.
5. **Giải phóng khóa và ghi nhận hoàn tất**: Hệ thống xóa tệp khóa `/tmp/tcmart_pos_pipeline.lock`, ghi nhận nhật ký thành công và gửi thông báo hoàn thành phiên chạy.

## 2.4. Thiết kế mô hình dữ liệu tầng Gold

Để đáp ứng các yêu cầu phân tích kinh doanh đa chiều, báo cáo tài chính và trực quan hóa bảng điều khiển với thời gian phản hồi ở mức mili-giây, tầng Gold của hệ thống TC MART Data Lakehouse được thiết kế dựa trên phương pháp luận mô hình hóa dữ liệu chiều của Ralph Kimball [1]. 

Trong các doanh nghiệp bán lẻ quy mô nhỏ với chỉ một quy trình tác nghiệp duy nhất, mô hình hình sao đơn giản (Star Schema) với một bảng sự kiện trung tâm có thể đáp ứng được nhu cầu. Tuy nhiên, đối với một chuỗi bán lẻ đa kênh hiện đại như TC MART, các biến cố nghiệp vụ diễn ra độc lập tại nhiều điểm chạm khác nhau: bán hàng tại quầy, thanh toán đa phương thức, kiểm kê và xuất nhập kho, bàn giao ca thu ngân, và tích lũy điểm thưởng thành viên. Nếu cố tình gộp toàn bộ các quy trình này vào một bảng sự kiện duy nhất, kho dữ liệu sẽ phải đối mặt với sự phân mảnh hạt dữ liệu (Grain Mismatch), sinh ra các giá trị rỗng (NULL) khổng lồ và làm sai lệch nghiêm trọng các phép tính tổng lũy kế. 

Do đó, đề tài lựa chọn thiết kế theo mô hình **Galaxy Schema (Fact Constellation Schema - Lược đồ Chòm sao)**: xây dựng nhiều bảng sự kiện Fact độc lập phản ánh từng quy trình kinh doanh riêng biệt, nhưng cùng chia sẻ và kết nối với một tập hợp các bảng chiều chuẩn hóa dùng chung (Conformed Dimensions).

#### Hình 2.12: Sơ đồ quan hệ thực thể mô hình dữ liệu đa chiều Galaxy Schema tầng Gold

Phân tích sâu cấu trúc liên kết đa chiều trong sơ đồ Hình 2.12:
- **Tập hợp bảy bảng chiều dùng chung (Conformed Dimensions)**: Bao gồm `DIM_DATE` (chiều thời gian), `DIM_STORE` (chiều cửa hàng), `DIM_PRODUCT` (chiều sản phẩm), `DIM_CUSTOMER` (chiều khách hàng), `DIM_EMPLOYEE` (chiều nhân viên), `DIM_PAYMENT_METHOD` (chiều phương thức thanh toán) và `DIM_VOUCHER` (chiều mã giảm giá). Các bảng chiều này cung cấp ngữ cảnh phân tích nhất quán xuyên suốt toàn bộ các báo cáo trong doanh nghiệp.
- **Tập hợp năm bảng sự kiện (Fact Tables) với hạt dữ liệu (Grain) rành mạch**:
  1. `FACT_SALES`: Hạt dữ liệu là **một dòng sản phẩm trên một hóa đơn bán lẻ** (`order_id`, `line_no`). Bảng này phản ánh chi tiết mặt hàng nào được bán, số lượng bao nhiêu, giá bán niêm yết, chiết khấu được phân bổ và doanh thu thuần tương ứng. Trả lời các câu hỏi: "Mặt hàng sữa TH True Milk 1L đạt doanh thu bao nhiêu trong tháng 10?", "Cửa hàng nào có lượng tiêu thụ dầu ăn cao nhất?".
  2. `FACT_PAYMENT`: Hạt dữ liệu là **một giao dịch thanh toán thành công theo một phương thức cụ thể** (`order_id`, `payment_method_key`). Bảng này ghi nhận chính xác dòng tiền thanh toán thực tế của khách hàng (tiền mặt, thẻ tín dụng, quét mã VNPay/MoMo). Trả lời các câu hỏi: "Tỷ trọng thanh toán qua ví điện tử chiếm bao nhiêu phần trăm tổng doanh thu?", "Doanh thu thanh toán thẻ tại chi nhánh Cầu Giấy là bao nhiêu?".
  3. `FACT_INVENTORY`: Hạt dữ liệu là **ảnh chụp tồn kho định kỳ cuối ngày của từng sản phẩm tại từng cửa hàng** (Periodic Snapshot Fact). **Quy tắc nghiệp vụ sống còn về số đo**: Số lượng tồn kho cuối ngày (`closing_stock_qty`) và giá trị tồn kho (`inventory_value_vnd`) là các thước đo cộng dồn bán phần (Semi-Additive Measures). Chúng có thể cộng dồn trên chiều sản phẩm hoặc chiều cửa hàng, nhưng **tuyệt đối không được phép cộng dồn trên chiều thời gian**. Ví dụ: Cửa hàng số 01 có 100 hộp sữa vào ngày 19/10 và 90 hộp vào ngày 20/10; khi lập báo cáo tồn kho 2 ngày, hệ thống lấy số dư của ngày mới nhất (90 hộp), tuyệt đối không được cộng gộp $100 + 90 = 190$ hộp làm sai lệch số liệu tồn kho thực tế!
  4. `FACT_CASHIER_SHIFT`: Hạt dữ liệu là **một phiên làm việc hoàn chỉnh của một nhân viên thu ngân tại quầy** (Periodic Snapshot theo ca). Bảng ghi nhận số tiền đầu ca, tổng thu tiền mặt trong ca, số tiền kiểm đếm thực tế khi đóng ca, độ lệch két (`variance_amount`) và mã nhãn cảnh báo rủi ro.
  5. `FACT_LOYALTY`: Hạt dữ liệu là **một sự kiện biến động điểm thưởng của hội viên** (Transaction Fact), ghi nhận số điểm được cộng tích lũy từ đơn hàng hoặc số điểm trừ đi khi đổi quà.

### 2.4.1. Đặc tả 7 bảng chiều (Dimensions) hỗ trợ SCD Type 2

Các bảng chiều trong mô hình đa chiều được đặc tả chi tiết với đầy đủ khóa nghiệp vụ, khóa thay thế nhân tạo và các thuộc tính phân tích:

#### Bảng 2.12: Đặc tả chi tiết 7 bảng chiều trong mô hình dữ liệu đa chiều

| Tên bảng chiều | Khóa thay thế (Surrogate Key) | Khóa tự nhiên (Business Key) | Thuộc tính phân tích chính | Cơ chế quản trị lịch sử biến động |
|---|---|---|---|---|
| `DIM_DATE` | `date_key` (`Int32`, `YYYYMMDD`) | `full_date` (`Date32`) | `day`, `month`, `month_name`, `quarter`, `year`, `week_of_year`, `day_of_week`, `day_name`, `is_weekend`, `is_holiday` | Chiều tĩnh (Static Dimension), sinh sẵn 2020–2030 (4.018 dòng, 60 ngày lễ dương lịch & âm lịch VN) |
| `DIM_STORE` | `store_key` (`Int64`) | `store_id` (`Int32`) | `store_code`, `store_name`, `address`, `city`, `region`, `phone`, `status`, `opened_date` | SCD Type 2 (`effective_from`, `effective_to`, `is_current`, `row_hash`) |
| `DIM_PRODUCT` | `product_key` (`Int64`) | `product_id` (`Int32`) | `product_code`, `product_name`, `category_id`, `category_name`, `supplier_id`, `supplier_name`, `unit`, `status` | SCD Type 2: Theo dõi thay đổi danh mục, nhà cung cấp, trạng thái |
| `DIM_CUSTOMER` | `customer_key` (`Int64`) | `customer_id` (`Int32`) | `customer_code`, `full_name`, `phone`, `email`, `gender`, `date_of_birth`, `loyalty_tier`, `loyalty_point_balance`, `status` | SCD Type 2: Theo dõi biến động hạng thẻ & thông tin hội viên |
| `DIM_EMPLOYEE` | `employee_key` (`Int64`) | `employee_id` (`Int32`) | `employee_code`, `full_name`, `position`, `phone`, `email`, `store_id`, `status` | SCD Type 2: Theo dõi luân chuyển cửa hàng, vị trí công tác |
| `DIM_PAYMENT_METHOD` | `payment_method_key` (`Int64`) | `payment_method_id` (`Int32`) / `method_code` | `method_code`, `method_name`, `provider`, `status` | Chuẩn hóa có cột phiên bản (`effective_from`, `effective_to`, `is_current`, `row_hash`) |
| `DIM_VOUCHER` | `voucher_key` (`Int64`) | `voucher_id` (`Int32`) / `voucher_code` | `voucher_code`, `voucher_name`, `discount_type`, `discount_value`, `min_order_value`, `max_discount_amount`, `valid_from`, `valid_to`, `status` | Chuẩn hóa có cột phiên bản (`effective_from`, `effective_to`, `is_current`, `row_hash`) |

#### Cơ chế quản trị lịch sử biến động SCD Type 2:
Ngoại trừ `DIM_DATE` là bảng chiều thời gian tĩnh được khởi tạo sẵn, sáu bảng chiều còn lại đều áp dụng kỹ thuật quản trị lịch sử thay đổi chậm dạng hai (Slowly Changing Dimensions Type 2). Mỗi bảng chiều được bổ sung bốn trường kỹ thuật cốt lõi:
- `effective_from`: Mốc thời gian (Timestamp) bắt đầu có hiệu lực của phiên bản thuộc tính.
- `effective_to`: Mốc thời gian hết hiệu lực của phiên bản (được gán bằng giá trị NULL hoặc `9999-12-31 23:59:59` cho phiên bản đang hiện hành).
- `is_current`: Cờ chỉ thị nhị phân (1 là phiên bản hiện tại, 0 là phiên bản lịch sử cũ).
- `row_hash`: Chuỗi băm mật mã học MD5 tính toán từ toàn bộ các thuộc tính nghiệp vụ cần theo dõi. Khi nạp dữ liệu từ Bronze sang Silver, Spark tính toán giá trị `row_hash` mới và so sánh với phiên bản đang hiện hành trong kho dữ liệu:
  - Nếu `row_hash` không đổi: Bỏ qua, không sinh thêm bản ghi.
  - Nếu `row_hash` thay đổi: Hệ thống đóng phiên bản cũ bằng cách cập nhật `effective_to = current_timestamp()` và `is_current = 0`; đồng thời chèn một dòng mới với khóa thay thế `surrogate_key` mới, gán `effective_from = current_timestamp()`, `effective_to = NULL` và `is_current = 1`.

#### Nguyên tắc tra cứu khóa chiều theo thời điểm phát sinh sự kiện (Point-in-Time Lookup):
Khi nạp các bảng sự kiện Fact (như `FACT_SALES`), hệ thống không tra cứu khóa thay thế của sản phẩm hay khách hàng dựa trên phiên bản hiện hành (`is_current = 1`), mà thực hiện so khớp dựa trên thời điểm phát sinh giao dịch $T_{event}$:
$$T_{event} \in [	ext{effective\_from}, 	ext{effective\_to})$$
Cơ chế này đảm bảo tính đúng đắn lịch sử tuyệt đối: nếu một nhân viên chuyển công tác từ Cửa hàng Đống Đa sang Cửa hàng Cầu Giấy vào ngày 01/10/2026, toàn bộ các đơn hàng do nhân viên này bán trong tháng 09/2026 vẫn được ghi nhận doanh thu chính xác cho Cửa hàng Đống Đa, không bị chuyển dịch sai lệch sang Cửa hàng Cầu Giấy.

Bên cạnh đó, toàn bộ các bảng chiều đều khởi tạo sẵn bản ghi đầu tiên có khóa `surrogate_key = 0` đại diện cho **Thành viên chưa xác định (Unknown Member)** với các thuộc tính mang giá trị `UNKNOWN`. Khi đơn hàng bán lẻ có trường khách hàng hoặc voucher bị NULL, Fact sẽ liên kết an toàn tới khóa `0` thay vì lưu giá trị NULL. Đối với các khóa ngoại khác NULL nhưng không tìm thấy phiên bản hiệu lực trong bảng Dimension, hàm `UtilsSpark.lookup_dim_key` ném ngoại lệ `ValueError` (fail-fast, tuyệt đối không tự bịa Surrogate Key); ngoại lệ duy nhất có kiểm soát theo chuẩn Kimball (Quarantined Dimension Member) là khi `customer_id` đang nằm trong danh sách cách ly `OPEN` của `CUSTOMERS` tại Quarantine — khi đó giao dịch vẫn được ánh xạ có chủ đích về `customer_key = 0` kèm nhật ký cảnh báo để không làm thất thoát doanh thu hay dòng tiền trên các bảng Fact.

### 2.4.2. Đặc tả 5 bảng sự kiện (Fact Tables) tầng Gold

Năm bảng sự kiện tầng Gold được cấu trúc chặt chẽ trên ClickHouse (`infra/lakehouse/clickhouse/01_tao_bang_kho_du_lieu_gold.sql`) với động cơ `MergeTree`, phân loại số đo và thiết lập khóa sắp xếp (Primary Sort Key) tối ưu hóa tốc độ quét bộ nhớ:

#### Bảng 2.13: Đặc tả chi tiết 5 bảng sự kiện (Fact Tables) tầng Gold (khớp DDL thực tế)

| Tên bảng sự kiện | Hạt dữ liệu (Grain) | Khóa chính & Khóa ngoại (`Foreign Keys`) | Các thước đo & thuộc tính định lượng (`Measures`) | Khóa sắp xếp ClickHouse (`ORDER BY`) |
|---|---|---|---|---|
| `FACT_SALES` | 1 dòng sản phẩm trên đơn hàng bán hoàn tất (`COMPLETED` + thanh toán `SUCCESS`) | `sales_key`, `date_key`, `product_key`, `store_key`, `customer_key`, `employee_key`, `voucher_key`, `order_id`, `order_code` | `quantity` (Cộng được), `unit_price`, `gross_amount`, `discount_amount`, `net_amount` (Cộng được) | `(date_key, store_key, sales_key)` |
| `FACT_PAYMENT` | 1 giao dịch thanh toán trên đơn hàng (từ `ORDER_PAYMENT`, cả `CASH`/điện tử và `SUCCESS`/`FAILED`) | `payment_key`, `date_key`, `store_key`, `customer_key`, `order_id`, `payment_method_key` | `payment_amount` (Cộng được), `exchange_rate`, `amount_original`, `currency_code`, `status` | `(date_key, store_key, payment_key)` |
| `FACT_INVENTORY` | Ảnh chụp tồn kho định kỳ của từng sản phẩm tại từng cửa hàng | `inventory_key`, `date_key`, `product_key`, `store_key` | `quantity_on_hand` (Cộng được bán phần), `quantity_reserved`, `reorder_point`, `last_updated` | `(date_key, store_key, product_key)` |
| `FACT_CASHIER_SHIFT` | 1 phiên làm việc hoàn chỉnh của nhân viên thu ngân (13 cột) | `shift_key`, `date_key`, `store_key`, `employee_key`, `shift_id` | `opened_at`, `closed_at`, `opening_cash`, `cash_sales_gross`, `expected_cash`, `closing_cash`, `variance_amount`, `audit_status` (`RISK_HIGH_SHORTAGE`, `SHORTAGE`, `BALANCED`, `SURPLUS`) | `(date_key, store_key, shift_key)` |
| `FACT_LOYALTY` | 1 giao dịch tích/tiêu điểm thưởng hội viên | `loyalty_key`, `date_key`, `customer_key`, `store_key`, `reference_order_id` | `transaction_type`, `points_change` (Cộng được), `points_balance` (Cộng được bán phần) | `(date_key, customer_key, loyalty_key)` |

Khóa sắp xếp `ORDER BY` trong bảng đặc tả ClickHouse đặt `date_key` và `store_key` lên đầu theo đúng mẫu truy vấn phân tích chuỗi thời gian và so sánh chi nhánh trên Apache Superset, giúp ClickHouse tận dụng tối đa chỉ mục thưa (Sparse Index) để bỏ qua nhanh các phân đoạn dữ liệu (Granules) ngoài phạm vi lọc.

### 2.4.3. Bảng phân tích hợp nhất chân dung khách hàng đa kênh (Customer 360)

Trong môi trường bán lẻ đa kênh, một khách hàng thường xuyên tương tác đồng thời qua nhiều kênh: mua trực tiếp tại siêu thị (kênh Offline POS) và đặt hàng qua ứng dụng di động hoặc website (kênh Online E-Commerce). Để cung cấp góc nhìn toàn diện 360 độ về giá trị khách hàng cho bộ phận Tiếp thị và Chăm sóc khách hàng, hệ thống xây dựng bảng phân tích hợp nhất `dim_customer_360`:

#### Hình 2.13: Sơ đồ luồng xử lý hợp nhất chân dung khách hàng đa kênh Customer 360

Phân tích sâu quy trình hợp nhất trong Hình 2.13:
1. **Chuẩn hóa số điện thoại định danh**: Do số điện thoại là thông tin liên lạc duy nhất xuất hiện ở cả hai kênh, hệ thống áp dụng hàm chuẩn hóa Regex để đưa toàn bộ số điện thoại về định dạng chuẩn 10 chữ số của Việt Nam: loại bỏ toàn bộ khoảng trắng, dấu chấm, dấu gạch nối và chuyển đổi các đầu số quốc tế `+84` hoặc `84` về đầu số `0` (ví dụ: `+84.912.345.678` $
ightarrow$ `0912345678`).
2. **Khớp nối định danh xác định (Deterministic Identity Resolution)**: Thực hiện phép nối ngoài toàn phần (Full Outer Join) giữa tập dữ liệu khách hàng POS và khách hàng E-Commerce dựa trên số điện thoại chuẩn hóa. Hệ thống xác định chỉ dấu `is_omnichannel_customer = 1` nếu khách hàng có giao dịch mua sắm ở cả hai kênh.
3. **Tổng hợp số đo chi tiêu**: Tính toán tổng chi tiêu quan sát thực tế từ kênh trực tiếp (`total_offline_spend`), tổng chi tiêu từ kênh trực tuyến (`total_online_spend`) và tổng giá trị khách hàng quan sát được:
   $$	ext{total\_clv} = 	ext{total\_offline\_spend} + 	ext{total\_online_spend}$$
   **Lưu ý học thuật quan trọng**: Giá trị `total_clv` trong thiết kế hiện tại là tổng số tiền chi tiêu lịch sử thực tế mà khách hàng đã thanh toán qua các giao dịch thành công. Đây là một số đo hồi cứu (Descriptive Metric), cần được phân biệt rõ với chỉ số giá trị vòng đời dự báo (Predictive Customer Lifetime Value - pCLV) hoặc mô hình dự báo tỷ lệ rời bỏ (Churn Prediction) vốn đòi hỏi các thuật toán học máy chuyên sâu sẽ được đề xuất tại Chương 5.

### 2.4.4. Bảng tổng hợp phân định trạng thái triển khai và kiểm chứng (Trung thực học thuật)

Tuân thủ nguyên tắc phân định rành mạch bốn mức độ hoàn thiện (`Đã kiểm thử`, `Đã triển khai`, `Đã thiết kế`, `Đề xuất`) để phục vụ thẩm định đồ án:

#### Bảng 2.14: Tổng hợp trạng thái triển khai và kiểm chứng các phân hệ trong Chương 2

| STT | Phân hệ / Tính năng thiết kế | Trạng thái | Căn cứ thực nghiệm / Ghi chú phạm vi |
|---|---|---|---|
| 1 | Nguồn SQL Server 16 bảng CamelCase + Bronze `_BATCH_COMMITTED` | **Đã kiểm thử** | Đã chạy Full Load & Incremental Load; `01_init_sources.py` xác minh đủ 16 bảng gồm `ProductBarcode` |
| 2 | Silver Apache Iceberg + Bộ quy tắc DQ (`config_data_quality.yml`) | **Đã kiểm thử** | Kiểm chứng bằng unit test, integration test (`TestIcebergLive`) và chạy E2E trên Airflow |
| 3 | 12 bảng Gold ClickHouse (7 DIM SCD2 + 5 FACT) & Atomic Staging Swap | **Đã kiểm thử** | Đã chạy 2 lần `tcmart_daily_incremental` liên tiếp, chứng minh lũy đẳng 100% (`Run A == Run B`, sai lệch = `0`) |
| 4 | Đối soát thanh toán điện tử POS ↔ Fintech (loại bỏ `CASH`) | **Đã kiểm thử** | Đã chạy E2E trên DAG `tcmart_daily_incremental`; xác nhận `0` giao dịch `CASH` bị gắn `MISSING_IN_GATEWAY` |
| 5 | Vòng đời Quarantine (`EXPIRED` 30 ngày / `OUTDATED`) + Data Steward Audit Trail & Fast Revalidate | **Đã kiểm thử** | Tích hợp `MaintainQuarantineLifecycle` & `FastRevalidateSteward` vào Airflow; 23 Java tests + `TestStewardLive` PASS |
| 6 | Trực quan hóa Apache Superset (4 Dashboards, 21 Charts, Auto-import) | **Đã kiểm thử** | 21/21 chart trả dữ liệu thật, 100% KPI khớp tuyệt đối ClickHouse; auto-import đã kiểm chứng |
| 7 | Tích hợp luồng Procurement GRN/Audit & E-commerce `Customer360` | **Đã triển khai** | Có mã nguồn xử lý và unit/integration test độc lập; chưa nối thành DAG lịch chạy tự động chung với POS |
| 8 | Split-tender đa phương thức trên nguồn POS, Tỷ giá FX (USD/EUR) qua Open Exchange Rates API thật, Procurement Gold (`FACT_GOODS_RECEIPT`) | **Đề xuất** | Định vị là hướng phát triển mở rộng tại Chương 5; tập dữ liệu mẫu POS hiện tại dùng 100% VND và 1 phương thức/đơn |

## Tóm tắt chương 2

Chương 2 đã hoàn thành toàn diện công tác phân tích nghiệp vụ và thiết kế kiến trúc kỹ thuật hệ thống cho đề tài **TC MART Data Lakehouse** bám sát các tiêu chuẩn kỹ thuật phần mềm và kỹ thuật dữ liệu doanh nghiệp hiện đại:
1. **Khảo sát dữ liệu đa nguồn**: Đã phân tích chi tiết đặc tả kỹ thuật, lược đồ quan hệ chuẩn 3NF của 16 bảng cơ sở dữ liệu POS trên SQL Server (Hình 2.1) cùng các chứng từ kho vận Excel GRN, biên bản kiểm kê CSV, luồng sự kiện TMĐT JSON Lines và tệp sao kê quyết toán Fintech (Hình 2.2).
2. **Đặc tả bài toán nghiệp vụ**: Đã phân tích 4 vai trò tác nhân với mô hình phân quyền bảo mật 4 tầng (Hình 2.3); xây dựng sơ đồ phân cấp chức năng BFD 5 khối (Hình 2.4); thiết lập sơ đồ Use Case tổng quát và 2 phân hệ chi tiết (Hình 2.5 - 2.7) kèm 4 kịch bản đặc tả chi tiết (UC01 - UC04); đồng thời hình thức hóa 4 bài toán nghiệp vụ trọng tâm (Split-tender, Ca thu ngân, SLA kho vận, Đối soát chéo Fintech kèm Sequence Diagram Hình 2.8) dựa trên một bộ ví dụ số học minh họa xuyên suốt.
3. **Thiết kế kiến trúc và cách ly lỗi**: Đã thiết lập bản thiết kế kiến trúc tổng thể Data Lakehouse 3 tầng Medallion tích hợp Vùng cách ly lỗi Quarantine Zone trên MinIO (Hình 2.9); mô hình hóa máy trạng thái vòng đời bản ghi cách ly (`OPEN`, `RESOLVED`, `EXPIRED` 30 ngày, `OUTDATED`) có sự tương tác của ứng dụng web Java Spring Boot Data Steward cưỡng chế lý do giải trình và nhật ký kiểm toán bất biến (Hình 2.10); hoạch định ngân sách tài nguyên bộ nhớ tối ưu theo 3 pha cho 7 container Docker trên máy trạm 16 GB RAM (Bảng 2.11); và đặc tả quy trình nạp dữ liệu lũy đẳng có khóa an toàn (Hình 2.11).
4. **Mô hình hóa dữ liệu đa chiều tầng Gold**: Đã thiết kế hoàn chỉnh lược đồ Galaxy Schema trên ClickHouse (Hình 2.12) gồm 7 bảng chiều chuẩn hóa quản trị lịch sử biến động SCD Type 2, 5 bảng sự kiện Fact khớp 100% DDL thực tế và phân định rành mạch 4 mức trạng thái hoàn thiện (Bảng 2.14).

Toàn bộ các thiết kế kiến trúc, mô hình dữ liệu, quy tắc kiểm định chất lượng và giải thuật đối soát trong Chương 2 là kim chỉ nam trực tiếp để hiện thực hóa mã nguồn các đường ống dữ liệu tại Chương 3.
