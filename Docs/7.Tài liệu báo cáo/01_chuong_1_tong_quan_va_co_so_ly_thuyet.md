# CHƯƠNG 1: TỔNG QUAN VÀ CƠ SỞ LÝ THUYẾT

---

## 1.1. Tổng quan phân tích dữ liệu ngành bán lẻ

### 1.1.1. Quy trình vận hành và đặc trưng dữ liệu chuỗi siêu thị bán lẻ
Trong nền kinh tế số hiện đại, ngành bán lẻ đã có bước chuyển dịch sâu sắc từ các cửa hàng tạp hóa truyền thống sang mô hình chuỗi bán lẻ hiện đại với chuỗi cung ứng phức tạp và mạng lưới điểm bán phân tán. Trong phạm vi nghiên cứu của đề tài, chuỗi cửa hàng TC MART được xây dựng như một mô hình doanh nghiệp giả định (giả tưởng) nhằm phản ánh đầy đủ các quy chuẩn vận hành của một hệ thống bán lẻ hiện đại. Toàn bộ tập dữ liệu giao dịch, danh mục hàng hóa và đối soát tài chính đều là dữ liệu mô phỏng (synthetic data) được sinh tự động phục vụ nghiên cứu và kiểm thử hệ thống, không liên quan đến số liệu thực của bất kỳ tổ chức thương mại nào. Quy trình vận hành của mô hình này xoay quanh 4 trục nghiệp vụ cốt lõi:

![Hình 1.1: Quy trình vận hành chuỗi bán lẻ hiện đại](Hình ảnh/Hình 1.1 - Quy Trình Vận Hành Chuỗi Bán Lẻ Hiện Đại.png)
*Hình 1.1: Quy trình vận hành chuỗi bán lẻ hiện đại*

**Nghiệp vụ Mua hàng và Nhập kho:** Tiếp nhận hàng hóa từ các nhà cung cấp, đối chiếu số lượng thực tế giao nhận với đơn đặt hàng thông qua chứng từ Phiếu nhập kho, quản lý vị trí lưu trữ và tiến hành kiểm kê định kỳ nhằm phát hiện chênh lệch tồn kho.

**Nghiệp vụ Bán hàng tại Điểm bán (POS):** Thực hiện quét mã vạch sản phẩm, áp dụng chính sách giá niêm yết, chiết khấu khuyến mãi, ghi nhận phiên làm việc theo ca của nhân viên thu ngân và phát hành hóa đơn bán lẻ cho khách hàng.

**Nghiệp vụ Bán hàng Trực tuyến (E-Commerce):** Tiếp nhận đơn đặt hàng từ ứng dụng di động hoặc sàn thương mại điện tử, ghi nhận luồng sự kiện hành vi của người dùng và điều phối đơn vị vận chuyển giao hàng tận nơi.

**Nghiệp vụ Thanh toán và Tài chính:** Xử lý thanh toán đa phương thức (tiền mặt, thẻ ngân hàng, ví điện tử), chốt két tiền mặt cuối ca thu ngân và thực hiện đối soát tài chính định kỳ với các tổ chức trung gian thanh toán.

Đặc thù nổi bật của dữ liệu bán lẻ nằm ở tần suất giao dịch dày đặc và liên tục. Giá trị của mỗi giao dịch đơn lẻ có thể nhỏ, nhưng tổng số lượng bản ghi phát sinh tăng trưởng rất nhanh theo thời gian, đòi hỏi hạ tầng lưu trữ và tính toán phải bảo đảm tính toàn vẹn và nhất quán tuyệt đối.

### 1.1.2. Các bài toán số liệu nghiệp vụ nhạy cảm trong bán lẻ
Khác với các hệ thống phân tích thông thường, dữ liệu bán lẻ phản ánh trực tiếp dòng tiền và tài sản hàng hóa, do đó chứa đựng nhiều ràng buộc nghiệp vụ tài chính khắt khe:

**Bài toán sai lệch tiền mặt ca thu ngân:** Vào cuối mỗi ca làm việc, nhân viên thu ngân kiểm đếm thực tế số tiền mặt có trong két. Số tiền này bắt buộc phải được đối chiếu với tổng tiền mặt mà hệ thống điểm bán ghi nhận tự động trong suốt ca trực. Sự chênh lệch giữa tiền thực tế và tiền trên hệ thống phản ánh nguy cơ thất thoát tài chính hoặc gian lận nội bộ cần được phát hiện và cảnh báo tức thì.

**Bài toán thanh toán đa phương thức trên một đơn hàng:** Khách hàng có xu hướng kết hợp nhiều hình thức thanh toán cho cùng một hóa đơn (ví dụ: sử dụng phiếu giảm giá, trả một phần tiền mặt và thanh toán phần còn lại qua ví điện tử). Việc hạch toán và phân bổ doanh thu đòi hỏi hệ thống phải bóc tách chi tiết từng dòng giao dịch thanh toán thành phần gắn liền với mã hóa đơn gốc.

**Bài toán đối soát giao dịch điện tử:** Khi thanh toán qua ví điện tử hoặc cổng thanh toán số, máy POS ghi nhận trạng thái giao dịch thành công dựa trên tín hiệu tức thời. Tuy nhiên, dòng tiền thực tế chỉ chính thức được chuyển vào tài khoản doanh nghiệp sau khi thực hiện đối soát với tệp sao kê định kỳ từ đối tác trung gian. Hiện tượng nghẽn mạng hoặc lỗi đồng bộ có thể dẫn đến việc hóa đơn đã phát hành nhưng sao kê không có mã giao dịch (hoặc ngược lại), gây nguy cơ thất thoát doanh thu hoặc khiếu nại từ khách hàng.

**Bài toán hao hụt kho và nghiệm thu giao hàng:** Trong quá trình nhập hàng từ nhà cung cấp, số lượng hàng hóa thực tế được giao thường xuyên có chênh lệch so với số lượng nghiệm thu đạt chuẩn chất lượng và số lượng phế phẩm phải trả lại. Mối quan hệ cân bằng bắt buộc phải luôn được thỏa mãn:

> **Số lượng giao thực tế = Số lượng nghiệm thu đạt chuẩn + Số lượng phế phẩm trả lại**

Bất kỳ sự mất cân đối nào trong phương trình trên đều tiềm ẩn nguy cơ sai lệch sổ sách kế toán kho và thất thoát tài sản của doanh nghiệp.

**Bài toán chênh lệch tỷ giá quy đổi ngoại tệ:** Tại các điểm bán phục vụ khách du lịch chấp nhận thanh toán bằng ngoại tệ, việc áp dụng tỷ giá nội bộ chênh lệch so với tỷ giá quy đổi niêm yết chính thức của ngân hàng nhà nước tại thời điểm thanh toán có thể tạo kẽ hở làm biến động doanh thu thực tế.

---

## 1.2. Quá trình phát triển kiến trúc dữ liệu từ Data Warehouse đến Data Lakehouse

Nhằm giải quyết bài toán quản trị và phân tích dữ liệu với quy mô ngày càng mở rộng, các thế hệ kiến trúc dữ liệu đã liên tục phát triển nhằm khắc phục những rào cản về chi phí, khả năng mở rộng và chất lượng thông tin:

![Hình 1.2: Quá trình phát triển kiến trúc dữ liệu từ Data Warehouse đến Data Lakehouse](Hình ảnh/Hình 1.2 - Tiến Hóa Kiến Trúc Dữ Liệu DWH Sang Data Lakehouse.png)
*Hình 1.2: Quá trình phát triển kiến trúc dữ liệu từ Data Warehouse đến Data Lakehouse*

### 1.2.1. Kiến trúc kho dữ liệu truyền thống Data Warehouse
Kho dữ liệu truyền thống (tiêu biểu như các giải pháp của Oracle, Microsoft SQL Server DWH, Teradata) được thiết kế xoay quanh nguyên lý **Schema-on-Write**: toàn bộ dữ liệu bắt buộc phải được làm sạch, chuyển đổi và định nghĩa cấu trúc chặt chẽ trước khi được nạp vào kho lưu trữ.

**Ưu điểm của kho dữ liệu:** Bảo đảm tính toàn vẹn giao dịch theo tiêu chuẩn ACID (Atomicity, Consistency, Isolation, Durability); được tối ưu hóa chuyên sâu cho các truy vấn báo cáo tài chính và nghiệp vụ có cấu trúc xác định.

**Hạn chế của kho dữ liệu:** Chi phí đầu tư và duy trì rất cao do tích hợp chặt chẽ việc lưu trữ với tài nguyên tính toán trên các phần cứng chuyên dụng; kém linh hoạt với dữ liệu bán cấu trúc hiện đại (như tệp JSON hay bảng tính động); quy trình trích xuất chuyển đổi cứng nhắc đòi hỏi tái thiết kế hệ thống mỗi khi nguồn dữ liệu có biến động.

### 1.2.2. Kiến trúc hồ dữ liệu Data Lake
Sự bùng nổ của dữ liệu lớn đã thúc đẩy sự ra đời của mô hình Data Lake (dựa trên nền tảng Hadoop HDFS hoặc các hệ thống Object Storage như AWS S3, MinIO). Data Lake áp dụng cơ chế **Schema-on-Read**: tiếp nhận và lưu trữ toàn bộ dữ liệu thô nguyên bản ở mọi định dạng (cấu trúc, bán cấu trúc, phi cấu trúc) với chi phí thấp.

**Ưu điểm của hồ dữ liệu:** Khả năng mở rộng dung lượng lưu trữ không giới hạn; lưu giữ toàn bộ dữ liệu thô nguyên vẹn phục vụ nghiên cứu dài hạn và các mô hình học máy.

**Hạn chế của hồ dữ liệu:** Thiếu hụt tính toàn vẹn giao dịch (ACID) dẫn đến rủi ro đọc dữ liệu không nhất quán; nguy cơ biến thành vũng lầy dữ liệu (Data Swamp) do thiếu cơ chế kiểm định chất lượng tự động; tốc độ truy vấn phân tích tổng hợp trên tập dữ liệu lớn rất chậm do tệp tin không được tối ưu chuyên biệt.

### 1.2.3. Kiến trúc Data Lakehouse và mô hình phân tầng Medallion
**Data Lakehouse** là bước tiến hóa kết hợp ưu điểm nổi bật nhất của cả hai mô hình tiền nhiệm: tận dụng hạ tầng lưu trữ đối tượng chi phí thấp, linh hoạt của Data Lake, đồng thời tích hợp tầng quản trị siêu dữ liệu giao dịch để bảo đảm tính toàn vẹn ACID, quản soát chất lượng dữ liệu nghiêm ngặt và hỗ trợ công cụ phân tích tốc độ cao của Data Warehouse (Michael Armbrust et al., CIDR 2021). Nguyên lý cốt lõi của Data Lakehouse bao gồm:

**Tách biệt tài nguyên lưu trữ và tính toán:** Cho phép mở rộng độc lập dung lượng ổ đĩa với sức mạnh xử lý của cụm máy chủ, tối ưu hóa triệt để chi phí đầu tư phần cứng.

**Bảo đảm giao dịch ACID và Snapshot Isolation:** Hỗ trợ tính năng đọc ghi đồng thời mà không gây tranh chấp hoặc suy giảm hiệu năng dữ liệu.

**Quản trị lược đồ dữ liệu chặt chẽ (Schema Enforcement and Evolution):** Ngăn ngừa tình trạng nạp dữ liệu sai cấu trúc nhưng vẫn cho phép cập nhật lược đồ một cách an toàn.

*Bảng 1.1: So sánh đặc tính giữa Data Warehouse, Data Lake và Data Lakehouse*

| Tiêu chí so sánh | Data Warehouse | Data Lake | Data Lakehouse (Đề tài nghiên cứu) |
| :--- | :--- | :--- | :--- |
| **Định dạng dữ liệu tiếp nhận** | Chỉ chấp nhận dữ liệu có cấu trúc cố định | Chấp nhận mọi định dạng (cấu trúc, bán cấu trúc, phi cấu trúc) | Tiếp nhận linh hoạt dữ liệu cấu trúc và bán cấu trúc đa nguồn |
| **Chi phí lưu trữ dữ liệu** | Rất tốn kém do gắn liền phần cứng chuyên dụng | Rất thấp nhờ công nghệ lưu trữ đối tượng (Object Storage) | Chi phí tối ưu nhờ công nghệ lưu trữ đối tượng MinIO |
| **Bảo đảm tính toàn vẹn ACID** | Hỗ trợ toàn diện và chặt chẽ | Thiếu hụt hoặc phụ thuộc vào ứng dụng ngoài | Hỗ trợ đầy đủ thông qua cơ chế quản trị siêu dữ liệu |
| **Kiểm soát chất lượng dữ liệu** | Kiểm tra trước khi ghi (Schema-on-Write) | Không kiểm tra tập trung, dễ gây suy giảm chất lượng | Kiểm soát phân tầng tự động qua cổng kiểm định chất lượng |
| **Tốc độ xử lý truy vấn OLAP** | Rất nhanh trên bảng dữ liệu chuẩn hóa | Chậm khi thực hiện các phép tổng hợp dữ liệu lớn | Tối ưu vượt trội nhờ cơ sở dữ liệu hướng cột ClickHouse |
| **Cơ chế quản trị bản ghi lỗi** | Hủy bỏ toàn bộ lô dữ liệu khi gặp lỗi | Lưu trữ lẫn lộn dữ liệu đúng và sai | Cách ly bản ghi lỗi vào Quarantine Zone để xử lý độc lập |

Trong kiến trúc Data Lakehouse, dữ liệu được xử lý, làm sạch và làm giàu dần thông qua **Mô hình phân tầng Medallion (Medallion Architecture)** bao gồm ba tầng logic:

![Hình 1.3: Mô hình phân tầng Medallion trong kiến trúc Data Lakehouse (Nguồn: Databricks)](Hình ảnh/Hình 1.3 - Mô Hình Phân Tầng Medallion Trong Data Lakehouse.png)
*Hình 1.3: Mô hình phân tầng Medallion trong kiến trúc Data Lakehouse (Nguồn: Databricks)*

**Tầng Bronze (Vùng dữ liệu thô - Raw Zone):** Tiếp nhận và lưu trữ toàn bộ dữ liệu trích xuất từ các hệ thống nguồn mà **không làm biến đổi cấu trúc hay nội dung**. Dữ liệu tại tầng Bronze mang tính bất biến và được tổ chức phân vùng theo thời gian thu thập (`year=YYYY/month=MM/day=DD/`). Tầng này đóng vai trò bản sao lịch sử, cho phép tái tạo lại toàn bộ quy trình khi cần thay đổi quy tắc tính toán hoặc phục hồi sự cố.

**Tầng Silver (Vùng dữ liệu sạch - Cleaned and Conformed Zone):** Dữ liệu từ Bronze được đưa vào động cơ xử lý phân tán để kiểm tra tính tuân thủ lược đồ, chuyển đổi kiểu dữ liệu chuẩn mực, loại bỏ các bản ghi trùng lặp và chuẩn hóa dữ liệu. Đặc biệt, hệ thống triển khai cổng kiểm định chất lượng dữ liệu (Data Quality Gate) nhằm tự động chuyển hướng các bản ghi vi phạm quy tắc nghiêm ngặt vào **Vùng cách ly (Quarantine Zone)**, đồng thời quản lý lịch sử biến động theo chuẩn SCD Type 2.

**Tầng Gold (Vùng phân tích nghiệp vụ - Curated / Marts Zone):** Dữ liệu đạt chuẩn từ tầng Silver được mô hình hóa theo cấu trúc Star Schema hoặc các Data Mart chuyên ngành, lưu trữ trực tiếp trên cơ sở dữ liệu phân tích hướng cột. Tầng này phục vụ trực tiếp các truy vấn báo cáo quản trị và bảng điều khiển nghiệp vụ với thời gian phản hồi ở mức mili-giây.

---

## 1.3. Phương pháp luận mô hình hóa dữ liệu chiều

Để tổ chức tầng Gold phục vụ tối ưu cho phân tích nghiệp vụ bán lẻ, đề tài áp dụng **Phương pháp luận mô hình hóa dữ liệu chiều của Ralph Kimball**.

### 1.3.1. Khái niệm bảng sự kiện Fact và bảng chiều Dimension
Mô hình chiều phân chia thông tin thành hai nhóm thực thể căn bản:

**Bảng Chiều (Dimension Tables):** Lưu trữ các thuộc tính ngữ cảnh mô tả các khía cạnh đối tượng thực hiện, địa điểm phát sinh, thực thể liên quan và thời điểm giao dịch. Ví dụ: bảng chiều sản phẩm mô tả tên hàng, nhóm hàng, đơn vị tính; bảng chiều cửa hàng mô tả mã chi nhánh, địa chỉ, người quản lý; bảng chiều thời gian cung cấp các thuộc tính ngày, tháng, quý, năm và chỉ dấu ngày lễ. Bảng chiều được quản trị bằng hai loại khóa: Khóa tự nhiên (Natural / Business Key) phát sinh từ hệ thống nghiệp vụ nguồn; và Khóa thay thế (Surrogate Key) là một định danh nhân tạo dạng số nguyên độc lập với nguồn giúp tối ưu hóa hiệu năng kết nối bảng.

**Bảng Sự kiện (Fact Tables):** Lưu trữ các thước đo định lượng sinh ra từ các biến cố nghiệp vụ trong thực tế. Các thước đo trong bảng sự kiện được phân loại thành 3 nhóm:

**Thước đo cộng dồn đầy đủ (Fully Additive Measures):** Có thể tính tổng trên mọi chiều phân tích (ví dụ: số lượng bán, doanh thu thành tiền).

**Thước đo cộng dồn bán phần (Semi-Additive Measures):** Chỉ có thể tính tổng trên một số chiều nhất định nhưng không áp dụng được cho chiều thời gian (ví dụ: số lượng tồn kho cuối ngày).

**Thước đo không thể cộng dồn (Non-Additive Measures):** Không thể áp dụng phép cộng trực tiếp mà phải tính toán thông qua tỷ lệ hoặc công thức đặc thù (ví dụ: tỷ suất lợi nhuận biên, đơn giá chiết khấu).

Về mặt cấu trúc nghiệp vụ, các bảng sự kiện được triển khai theo 3 dạng hình thái: **Bảng sự kiện giao dịch (Transaction Fact)** ghi nhận từng biến cố riêng lẻ tại thời điểm phát sinh (như giao dịch bán hàng); **Bảng sự kiện ảnh chụp định kỳ (Periodic Snapshot Fact)** ghi nhận trạng thái số liệu tại các mốc thời gian cố định (như số dư tiền két cuối ca, mức tồn kho cuối ngày); và **Bảng sự kiện tích lũy (Accumulating Snapshot Fact)** theo dõi toàn bộ vòng đời của một quy trình xuyên suốt nhiều mốc thời gian (như quy trình nhập kho từ đặt hàng đến nghiệm thu).

### 1.3.2. Mô hình hình sao Star Schema và ưu thế trong xử lý phân tích
Trong nghiên cứu này, cấu trúc **Star Schema** được lựa chọn làm chuẩn thiết kế cho các bảng tại tầng phân tích:

![Hình 1.4: Cấu trúc mô hình hình sao trong xử lý phân tích OLAP](Hình ảnh/Hình 1.4 - Cấu Trúc Mô Hình Hình Sao Trong Phân Tích OLAP.png)
*Hình 1.4: Cấu trúc mô hình hình sao trong xử lý phân tích OLAP*

**Đặc điểm cấu trúc:** Bảng sự kiện (Fact) được đặt ở vị trí trung tâm, liên kết trực tiếp với các bảng chiều (Dimension) xung quanh thông qua các cặp khóa thay thế.

**Tối giản số lượng phép kết nối bảng:** Truy vấn phân tích chỉ cần liên kết bảng sự kiện với một vài bảng chiều liên quan, loại bỏ hoàn toàn các phép nối nhiều tầng phức tạp của cơ sở dữ liệu quan hệ chuẩn hóa bậc 3 (3NF), từ đó tăng tốc độ xử lý từ hàng chục đến hàng trăm lần.

**Tính trực quan cao với người dùng phân tích:** Cấu trúc rõ ràng giúp người dùng nghiệp vụ và các ứng dụng trực quan hóa dữ liệu dễ dàng nhận biết các chỉ số đo lường và các trục phân tích để thao tác kéo thả báo cáo một cách thuận tiện.

### 1.3.3. Quản trị biến động thuộc tính lịch sử với kỹ thuật SCD
Trong vận hành bán lẻ, thuộc tính của các đối tượng thường xuyên có sự thay đổi: khách hàng cập nhật địa chỉ giao hàng, cửa hàng thay đổi người quản lý, hoặc sản phẩm được điều chỉnh đơn giá vốn và cách phân loại ngành hàng. Nếu cập nhật đè lên thông tin cũ, các báo cáo phân tích doanh thu trong quá khứ sẽ bị sai lệch ngữ cảnh lịch sử.

Đề tài áp dụng kết hợp hai kỹ thuật quản trị biến động chiều (Slowly Changing Dimensions - SCD) của Kimball: **SCD Type 1 (Ghi đè giá trị)** áp dụng cho các thuộc tính không có nhu cầu lưu vết lịch sử; và **SCD Type 2 (Thêm bản ghi lịch sử mới)** áp dụng cho các thực thể chiều cốt lõi đòi hỏi tính chính xác lịch sử tuyệt đối (như sản phẩm, khách hàng, cửa hàng).

![Hình 1.5: Cơ chế quản trị dữ liệu biến động lịch sử SCD Type 2](Hình ảnh/Hình 1.5 - Cơ Chế Quản Trị Biến Động Dữ Liệu SCD Type 2.png)
*Hình 1.5: Cơ chế quản trị dữ liệu biến động lịch sử SCD Type 2*

Quy trình quản trị biến động SCD Type 2 được thực thi qua các bước kỹ thuật chặt chẽ:

**Nhận diện biến động bằng chuỗi mã băm (Hash Key CDC):** Để tối ưu hóa hiệu năng và tránh việc so sánh tuần tự từng cột dữ liệu giữa nguồn và đích, hệ thống áp dụng thuật toán sinh mã băm tổng hợp (MD5 hoặc SHA-256) trên toàn bộ các thuộc tính nghiệp vụ cần theo dõi. Khi nạp dữ liệu, hệ thống chỉ cần so sánh mã băm của bản ghi nguồn với mã băm hiện hành trong kho đích để nhận biết tức thì sự thay đổi.

**Đóng hiệu lực của phiên bản cũ:** Khi phát hiện có sự sai khác về mã băm, bản ghi hiện hành trong bảng chiều đích sẽ được cập nhật thời điểm kết thúc hiệu lực bằng thời điểm phát sinh thay đổi và chuyển cờ trạng thái hiệu lực hiện hành về giá trị ngừng hoạt động.

**Khởi tạo và chèn phiên bản mới:** Một bản ghi mới được khởi tạo với một khóa thay thế hoàn toàn mới, mang giá trị thuộc tính vừa cập nhật, thiết lập thời điểm bắt đầu hiệu lực là thời điểm ghi nhận thay đổi, thời điểm kết thúc hiệu lực được gán mốc vô hạn định trong tương lai (ngày 31 tháng 12 năm 9999) và bật cờ trạng thái hiệu lực hiện hành.

Phương pháp này giúp bảo toàn tuyệt đối bức tranh lịch sử: các hóa đơn bán lẻ trong quá khứ liên kết chính xác với phiên bản thuộc tính tại thời điểm giao dịch phát sinh, trong khi các hóa đơn mới liên kết với phiên bản cập nhật mà không gây ra bất kỳ sự xung đột logic nào.

---

## 1.4. Khảo sát các công nghệ cốt lõi trong hệ thống

Dựa trên các yêu cầu kỹ thuật của bài toán và điều kiện tài nguyên phần cứng, hệ thống lựa chọn hệ sinh thái các công nghệ mã nguồn mở hiện đại:

### 1.4.1. Hệ thống lưu trữ đối tượng phân tán MinIO
**Vai trò trong kiến trúc:** Giữ vai trò hạ tầng lưu trữ gốc cho toàn bộ Data Lakehouse, quản trị các khoang lưu trữ độc lập dành cho tầng dữ liệu thô (Bronze), dữ liệu sạch (Silver) và vùng cách ly (Quarantine).

**Tương thích toàn diện với Amazon S3 API:** MinIO cung cấp giao diện lập trình tương thích hoàn toàn với chuẩn S3 REST API, cho phép các công cụ tính toán như Apache Spark sử dụng thư viện Hadoop-AWS để đọc ghi dữ liệu một cách trong suốt, bảo đảm khả năng mở rộng lên đám mây công cộng trong tương lai mà không đòi hỏi chỉnh sửa logic mã nguồn.

**Cơ chế ghi khối dữ liệu lớn (Multipart Upload):** Cho phép chia nhỏ các tệp dữ liệu dung lượng lớn thành các phân đoạn độc lập và tải lên song song, giúp tối ưu hóa băng thông mạng và tự động phục hồi khi gặp lỗi đường truyền.

**Bảo toàn tính bất biến (Object Immutability):** Dữ liệu nạp vào tầng Bronze được quản lý theo cơ chế WORM (Write Once, Read Many), ngăn chặn nguy cơ sửa đổi ngoài ý muốn và bảo đảm độ tin cậy tuyệt đối cho dữ liệu gốc.

### 1.4.2. Định dạng tệp lưu trữ hướng cột Apache Parquet
Apache Parquet là định dạng lưu trữ tiêu chuẩn cho dữ liệu tại tầng Silver và Quarantine, được thiết kế chuyên biệt cho các tác vụ phân tích dữ liệu quy mô lớn:

![Hình 1.6: Cấu trúc giải phẫu tệp lưu trữ hướng cột Apache Parquet (Nguồn: Apache Parquet Specification)](Hình ảnh/Hình 1.6 - Cấu Trúc Giải Phẫu Tệp Lưu Trữ Apache Parquet.png)
*Hình 1.6: Cấu trúc giải phẫu tệp lưu trữ hướng cột Apache Parquet (Nguồn: Apache Parquet Specification)*

Cấu trúc nội tại của một tệp Parquet theo tiêu chuẩn đặc tả chính thức từ Apache Parquet bao gồm các thành phần phân tầng chặt chẽ:

**Tiêu đề tệp (Header):** Bắt đầu bằng 4 byte định danh nhị phân (`PAR1`) để xác thực định dạng tệp.

**Nhóm dòng (Row Groups):** Dữ liệu bảng được phân vùng ngang thành các khối dữ liệu độc lập (thường có kích thước từ 128MB đến 1GB), đóng vai trò là đơn vị phân chia tác vụ xử lý song song cho các worker trong cụm Apache Spark.

**Khối cột (Column Chunks):** Bên trong mỗi Row Group, dữ liệu được phân chia dọc theo từng cột cụ thể. Các giá trị của cùng một thuộc tính được lưu trữ liền kề nhau trên đĩa.

**Trang dữ liệu (Pages):** Mỗi Column Chunk được chia nhỏ thành các trang dữ liệu (kích thước xấp xỉ 1MB). Trang dữ liệu là đơn vị cơ sở áp dụng các thuật toán nén (như Snappy) và các kỹ thuật mã hóa nâng cao: Mã hóa từ điển (Dictionary Encoding) thay thế các chuỗi lặp lại bằng số nguyên nhỏ gọn; Mã hóa độ dài chạy (Run-Length Encoding) và Đóng gói bit (Bit-Packing) tối ưu hóa các giá trị số và cờ nhị phân liên tiếp.

**Siêu dữ liệu chân tệp (File Footer Metadata):** Được ghi ở cuối tệp, lưu trữ định nghĩa lược đồ cấu trúc, vị trí byte offset của từng Column Chunk, và các chỉ số thống kê phân vùng (giá trị nhỏ nhất, giá trị lớn nhất, số lượng giá trị rỗng). Nhờ đó, engine thực hiện Cắt tỉa cột (Column Pruning) và Đẩy điều kiện lọc xuống nguồn (Predicate Pushdown) để bỏ qua hàng loạt khối dữ liệu mà không cần giải nén tệp.

### 1.4.3. Động cơ tính toán phân tán Apache Spark
Apache Spark đóng vai trò trung tâm xử lý dữ liệu của hệ thống, thực thi các thuật toán trích xuất đa nguồn, kiểm tra tính toàn vẹn, làm phẳng dữ liệu bán cấu trúc, đối soát tài chính và cập nhật biến động SCD Type 2:

![Hình 1.7: Quy trình tối ưu hóa truy vấn Catalyst Optimizer trong Apache Spark (Nguồn: Databricks)](Hình ảnh/Hình 1.7 - Quy Trình Tối Ưu Hóa Truy Vấn Catalyst Optimizer Trong Apache Spark.png)
*Hình 1.7: Quy trình tối ưu hóa truy vấn Catalyst Optimizer trong Apache Spark (Nguồn: Databricks)*

Hiệu năng xử lý vượt trội của Spark xuất phát từ bộ tối ưu hóa truy vấn Catalyst Optimizer trải qua 4 giai đoạn logic:

**Phân tích cú pháp (Analysis):** Biểu thức SQL hoặc tác vụ DataFrame được phân tích thành cây cú pháp trừu tượng ban đầu (*Unresolved Logical Plan*). Bộ Analyzer sử dụng danh mục siêu dữ liệu (*SessionCatalog*) để kiểm tra sự tồn tại của các bảng, các thuộc tính cột và hợp thức hóa kiểu dữ liệu.

**Tối ưu hóa logic dựa trên luật (Logical Optimization):** Áp dụng hàng trăm quy tắc biến đổi đại số quan hệ: Đẩy điều kiện lọc (Predicate Pushdown) xuống gần tầng lưu trữ gốc; Cắt tỉa thuộc tính (Column Pruning) loại bỏ các cột không dùng; Tính toán hằng số tĩnh (Constant Folding) đơn giản hóa biểu thức số học cố định.

**Lập kế hoạch thực thi vật lý (Physical Planning):** Bộ tối ưu hóa sinh ra nhiều phương án thực thi vật lý khả dĩ và sử dụng mô hình chi phí (Cost-Based Optimizer - CBO) dựa trên dung lượng bảng để chọn phương án tối ưu (ví dụ: tự động lựa chọn giải thuật Broadcast Hash Join thay vì Sort-Merge Join khi bảng có dung lượng nhỏ).

**Sinh mã máy tối ưu với dự án Tungsten (Code Generation):** Áp dụng kỹ thuật Whole-Stage Code Generation, gom toàn bộ chuỗi toán tử tính toán trong một phân đoạn thành một hàm mã máy Java bytecode duy nhất chạy trên JVM, tối đa hóa hiệu suất sử dụng bộ nhớ đệm CPU (L1/L2 Cache) và loại bỏ chi phí chuyển đổi ngữ cảnh hàm.

### 1.4.4. Cơ sở dữ liệu phân tích hướng cột ClickHouse
ClickHouse là nền tảng lưu trữ và phục vụ truy vấn phân tích (Serving Layer) tại tầng Gold, đạt được tốc độ truy vấn phân tích hàng đầu thế giới nhờ sự kết hợp giữa kiến trúc lưu trữ hướng cột và động cơ bảng MergeTree:

![Hình 1.8: Cấu trúc chỉ mục thưa Sparse Index và hạt Granule trong ClickHouse MergeTree (Nguồn: ClickHouse)](Hình ảnh/Hình 1.8 - Cấu Trúc Chỉ Mục Thưa Sparse Index Và Hạt Granule Trong ClickHouse MergeTree.png)
*Hình 1.8: Cấu trúc chỉ mục thưa Sparse Index và hạt Granule trong ClickHouse MergeTree (Nguồn: ClickHouse)*

**Cấu trúc hạt dữ liệu (Granules):** Dữ liệu trong một phần bảng (Data Part) được sắp xếp vật lý trên đĩa theo khóa sắp xếp (`ORDER BY`). ClickHouse chia dữ liệu thành các khối logic gọi là hạt dữ liệu (*Granule*), với kích thước mặc định chuẩn mực là 8.192 dòng. Hạt dữ liệu là đơn vị đọc dữ liệu tối thiểu và không thể chia nhỏ hơn khi thực thi song song.

**Chỉ mục thưa (Sparse Primary Index):** Khác với cơ sở dữ liệu giao dịch lập chỉ mục trên từng dòng riêng lẻ (Dense Index), ClickHouse chỉ ghi nhận giá trị khóa chính của dòng đầu tiên trong mỗi hạt dữ liệu vào tệp chỉ mục `primary.idx`. Toàn bộ chỉ mục của một bảng hàng trăm triệu dòng có dung lượng chỉ vài megabyte và luôn luôn nằm thường trực trong bộ nhớ RAM.

**Tệp ánh xạ dấu mốc (Marks Mapping):** Tệp `column.mrk` đóng vai trò cầu nối, ánh xạ vị trí của từng dấu mốc trong chỉ mục RAM tới tọa độ byte vật lý chính xác của khối dữ liệu nén tương ứng trong tệp lưu trữ đĩa `column.bin`.

**Cơ chế cắt tỉa hạt dữ liệu (Granule Pruning):** Khi truy vấn có điều kiện lọc trên khóa chính, ClickHouse thực hiện thuật toán tìm kiếm nhị phân trực tiếp trên chỉ mục thưa trong RAM với độ phức tạp O(log N). Hệ thống loại bỏ toàn bộ các hạt dữ liệu nằm ngoài phạm vi, chỉ nạp đúng các hạt thỏa mãn từ đĩa vào bộ nhớ và giải nén tức thời bằng tập chỉ lệnh SIMD.

**Họ động cơ gộp dữ liệu chuyên dụng:** Động cơ ReplacingMergeTree tự động khử trùng lặp các bản ghi có cùng khóa định danh trong quá trình sáp nhập nền (Background Merge) phục vụ nạp dữ liệu lũy đẳng; trong khi SummingMergeTree tự động tính tổng lũy kế cho các cột số đo khi sáp nhập các dòng trùng khóa.

### 1.4.5. Nền tảng điều phối luồng công việc Apache Airflow
Apache Airflow đóng vai trò bộ điều phối trung tâm quản lý toàn bộ vòng đời thực thi, lập lịch trình tự động và kiểm soát mối quan hệ phụ thuộc giữa các công việc xử lý dữ liệu:

![Hình 1.9: Kiến trúc thành phần và luồng điều phối trong Apache Airflow (Nguồn: Apache Airflow)](Hình ảnh/Hình 1.9 - Kiến Trúc Thành Phần Và Luồng Điều Phối Trong Apache Airflow.png)
*Hình 1.9: Kiến trúc thành phần và luồng điều phối trong Apache Airflow (Nguồn: Apache Airflow)*

Hệ thống điều phối của Apache Airflow được vận hành thông qua sự phối hợp đồng bộ giữa 5 thành phần chính:

**Bộ lập lịch (Airflow Scheduler):** Tiến trình daemon chạy ngầm liên tục quét thư mục chứa các tệp mã nguồn Python định nghĩa đồ thị có hướng không chu trình (DAG). Scheduler theo dõi trạng thái các tác vụ, kiểm tra các điều kiện tiên quyết và đẩy các tác vụ đã sẵn sàng sang bộ thực thi.

**Bộ thực thi (Executor):** Cơ chế chịu trách nhiệm phân bổ tác vụ tới các worker thực thi. Trong môi trường thử nghiệm tài nguyên giới hạn, LocalExecutor được sử dụng để tối ưu hóa bộ nhớ; trong khi môi trường phân tán lớn có thể mở rộng sang CeleryExecutor hoặc KubernetesExecutor.

**Cơ sở dữ liệu siêu dữ liệu (Metadata Database):** Sử dụng PostgreSQL để lưu trữ trạng thái tập trung của toàn bộ hệ thống: lịch sử thực thi các phiên chạy (DAG Runs), trạng thái của từng tác vụ (Task Instances), các biến cấu hình (Variables), thông tin kết nối an toàn (Connections), và dữ liệu trao đổi trung gian (XComs).

**Giao diện quản trị (Webserver):** Ứng dụng web xây dựng trên Flask cung cấp giao diện trực quan cho phép kỹ sư dữ liệu theo dõi sơ đồ thực thi luồng công việc, xem xét nhật ký lỗi chi tiết và chủ động kích hoạt chạy bù dữ liệu lịch sử (Backfilling).

**Đặc tính lũy đẳng trong thiết kế luồng xử lý:** Các tác vụ trong pipeline được thiết kế tuân thủ nguyên lý lũy đẳng (Idempotency): việc thực thi lại một tác vụ cho cùng một mốc thời gian logic nhiều lần luôn mang lại cùng một kết quả duy nhất mà không làm nhân bản hoặc sai lệch dữ liệu trong hồ.

### 1.4.6. Nền tảng trực quan hóa dữ liệu Apache Superset
**Vai trò trong kiến trúc:** Cung cấp giao diện trực quan hóa thông tin và bảng điều khiển nghiệp vụ phục vụ người dùng cuối khai thác báo cáo.

**Tầng ngữ nghĩa và tập dữ liệu ảo (Semantic Layer):** Cho phép các chuyên viên phân tích định nghĩa các chỉ số đo lường kinh doanh phức tạp (doanh thu thuần, tỷ lệ hao hụt kho, tỷ lệ thanh toán thẻ) một lần duy nhất và tái sử dụng nhất quán trên toàn bộ các biểu đồ.

**Kết nối hiệu năng cao với ClickHouse:** Sử dụng chuẩn SQLAlchemy và driver ClickHouse Connect để thực thi truy vấn trực tiếp xuống cơ sở dữ liệu phân tích hướng cột, tận dụng trọn vẹn tốc độ phản hồi mili-giây.

**Tối ưu hóa bộ nhớ đệm (Query Caching):** Tích hợp bộ đệm nhớ Redis để lưu trữ kết quả của các truy vấn báo cáo thường gặp, giảm tải tính toán cho cơ sở dữ liệu và tăng tốc độ tải trang.

### 1.4.7. Ứng dụng quản trị dữ liệu cách ly với Java Spring Boot
**Vai trò trong kiến trúc:** Cung cấp giao diện ứng dụng nghiệp vụ phục vụ vai trò Người giám hộ dữ liệu (Data Steward) để theo dõi, đánh giá và xử lý các bản ghi vi phạm bị cách ly tại Quarantine Zone.

**Kiến trúc phân lớp chuẩn mực:** Xây dựng dựa trên kiến trúc 3 lớp Controller - Service - Repository mang lại tính module hóa cao, bảo mật chặt chẽ và khả năng mở rộng bền vững.

**Tích hợp sâu với MinIO Java SDK:** Cho phép ứng dụng duyệt danh sách các đối tượng tệp lỗi trong khoang lưu trữ cách ly, đọc nội dung tệp Parquet lỗi lên giao diện, và phân loại mã vi phạm nghiệp vụ.

**Quy trình xử lý ngoại lệ nghiệp vụ:** Cung cấp 3 thao tác xử lý có kiểm toán (Audit Trail): Phê duyệt cưỡng bức (Force Approve) khi có chứng từ giải trình nghiệp vụ hợp lệ; Hủy bỏ (Discard) đối với các bản ghi rác không thể khắc phục; và Sửa đổi tái nạp (Reprocess) đưa bản ghi đã chuẩn hóa trở lại luồng xử lý của Spark.

### 1.4.8. Hệ sinh thái công nghệ tổng thể TC MART Data Lakehouse
Sự kết hợp giữa 7 công nghệ cốt lõi tạo nên một chu trình xử lý dữ liệu khép kín, hiện đại và tối ưu tài nguyên:

![Hình 1.10: Hệ sinh thái công nghệ cốt lõi TC MART Data Lakehouse](Hình ảnh/Hình 1.10 - Hệ Sinh Thái Công Nghệ Cốt Lõi TC MART Data Lakehouse.png)
*Hình 1.10: Hệ sinh thái công nghệ cốt lõi TC MART Data Lakehouse*

---

## TÓM TẮT CHƯƠNG 1
Chương 1 đã hệ thống hóa toàn diện cơ sở lý luận và nền tảng công nghệ của đề tài: từ việc làm rõ quy trình vận hành và 5 bài toán số liệu nghiệp vụ nhạy cảm trong ngành bán lẻ; phân tích sự phát triển từ kho dữ liệu truyền thống, hồ dữ liệu đến mô hình Data Lakehouse và kiến trúc phân tầng Medallion; trình bày phương pháp luận mô hình hóa dữ liệu chiều Star Schema cùng kỹ thuật quản trị biến động SCD Type 2; đến việc khảo sát chi tiết kiến trúc nội tại của hệ sinh thái công nghệ mã nguồn mở (MinIO, Parquet, Spark Catalyst, ClickHouse MergeTree, Airflow, Superset, Spring Boot). Các nội dung này đóng vai trò nền tảng lý thuyết xuyên suốt để triển khai chi tiết các khâu thiết kế nghiệp vụ và hiện thực hóa hệ thống trong các chương tiếp theo.
