# PHẦN MỞ ĐẦU

## 1. Tính cấp thiết của đề tài

Trong bối cảnh chuyển đổi số và sự bùng nổ của thương mại điện tử, ngành bán lẻ hiện đại đang chứng kiến sự dịch chuyển mạnh mẽ từ mô hình bán hàng truyền thống sang mô hình bán lẻ đa kênh (Omni-channel Retail). Đối với các hệ thống chuỗi siêu thị và cửa hàng tiện lợi như TC MART, việc vận hành đồng thời các điểm bán hàng trực tiếp (Point of Sale - POS), nền tảng thương mại điện tử, ứng dụng di động, kết hợp cùng các phương thức thanh toán không tiền mặt (ví điện tử, cổng thanh toán số) đã tạo ra một khối lượng dữ liệu khổng lồ với tốc độ tăng trưởng nhanh và định dạng đa dạng.

Tuy nhiên, sự mở rộng nhanh chóng này cũng đặt ra nhiều thách thức nghiêm trọng trong công tác quản trị và khai thác dữ liệu:

**1. Sự phân mảnh dữ liệu (Data Silos):** Dữ liệu của doanh nghiệp bị phân tán trên nhiều hệ thống độc lập với các công nghệ và cấu trúc dữ liệu hoàn toàn khác biệt. Dữ liệu giao dịch tại quầy được lưu trong cơ sở dữ liệu quan hệ (RDBMS); dữ liệu hành vi khách hàng trực tuyến và đơn hàng TMĐT tồn tại dưới dạng bán cấu trúc (JSON); dữ liệu kho vận và nhập hàng từ nhà cung cấp phân bổ trong các bảng tính (Excel/CSV); trong khi dữ liệu đối soát tài chính lại nằm ở các tệp sao kê định kỳ từ đối tác Fintech (MoMo, VNPay) hoặc dịch vụ cung cấp tỷ giá (REST API). Tình trạng này khiến doanh nghiệp thiếu một cái nhìn toàn diện và thống nhất (Single Source of Truth).

**2. Rủi ro sai lệch tài chính và thất thoát hàng hóa:** Do thiếu cơ chế kiểm toán và đối soát tự động giữa các nguồn, doanh nghiệp thường xuyên đối mặt với các nguy cơ thất thoát: chênh lệch giữa tiền mặt thực thu và hệ thống ghi nhận trong ca thu ngân, sai lệch trạng thái giao dịch giữa hệ thống bán lẻ và cổng thanh toán đối tác dẫn đến tranh chấp hoàn tiền, sai lệch số lượng hàng hóa thực tế khi nhập kho so với chứng từ giao nhận, và gian lận trong việc áp dụng tỷ giá quy đổi ngoại tệ tại quầy POS.

**3. Chất lượng dữ liệu không đồng nhất:** Dữ liệu thu thập từ nhiều nguồn biên thường xuyên chứa các khiếm khuyết nghiệp vụ như trùng lặp định danh khách hàng, sai định dạng số điện thoại liên lạc, bản ghi mang giá trị số lượng âm hoặc vi phạm ràng buộc toàn vẹn khóa ngoại. Việc thiếu một cổng kiểm soát chất lượng dữ liệu (Data Quality Gate) và cơ chế xử lý ngoại lệ (Quarantine Mechanism) dẫn đến nguy cơ đưa dữ liệu không đạt chuẩn vào kho phân tích, làm sai lệch các báo cáo quản trị.

**4. Hạn chế của kiến trúc dữ liệu truyền thống:** Kiến trúc Kho dữ liệu truyền thống (Data Warehouse) tuy hỗ trợ tốt giao dịch ACID và truy vấn phân tích SQL nhưng chi phí lưu trữ bản quyền đắt đỏ, kém linh hoạt khi xử lý dữ liệu bán cấu trúc và gặp điểm nghẽn hiệu năng khi khối lượng dữ liệu tăng đột biến. Ngược lại, Hồ dữ liệu (Data Lake) giải quyết được chi phí lưu trữ rẻ nhưng lại thiếu các ràng buộc toàn vẹn dữ liệu, thiếu cơ chế quản trị lược đồ và hiệu năng truy vấn phân tích (OLAP) rất chậm.

Kiến trúc **Data Lakehouse** kết hợp cùng mô hình phân tầng **Medallion (Bronze - Silver - Gold)** ra đời như một giải pháp dung hòa vượt trội: vừa cung cấp khả năng lưu trữ đối tượng giá rẻ, linh hoạt của Data Lake, vừa đảm bảo tính toàn vẹn giao dịch ACID, chất lượng dữ liệu nghiêm ngặt và năng lực phân tích đa chiều tốc độ cao của Data Warehouse.

Xuất phát từ những đòi hỏi thực tiễn của doanh nghiệp bán lẻ và xu hướng phát triển công nghệ dữ liệu, đề tài **“Nghiên cứu, xây dựng hệ thống Data Lakehouse cho hệ thống cửa hàng TC MART bán lẻ đa kênh”** được lựa chọn thực hiện nhằm giải quyết trọn vẹn bài toán tích hợp đa nguồn, kiểm soát chất lượng dữ liệu và phục vụ phân tích nghiệp vụ chuyên sâu.

---

## 2. Mục tiêu nghiên cứu

### 2.1. Mục tiêu tổng quát
Nghiên cứu kiến trúc Data Lakehouse và xây dựng một hệ thống xử lý, lưu trữ dữ liệu tập trung, đa tầng phục vụ công tác đối soát, kiểm soát chất lượng dữ liệu và phân tích báo cáo nghiệp vụ cho chuỗi bán lẻ đa kênh TC MART.

### 2.2. Mục tiêu cụ thể
**1. Nghiên cứu lý thuyết và kiến trúc:** Phân tích sâu kiến trúc Data Lakehouse, mô hình phân tầng Medallion và phương pháp mô hình hóa dữ liệu đa chiều (Dimensional Modeling) theo phương pháp luận Kimball.

**2. Thu thập và tích hợp dữ liệu đa nguồn:** Thiết kế và xây dựng các đường ống thu thập có khả năng tiếp nhận 5 nguồn dữ liệu với các định dạng khác nhau: CSDL quan hệ bán lẻ POS (Microsoft SQL Server — 16 bảng chuẩn), chứng từ nhập kho và kiểm kê định kỳ (Excel đa sheets và CSV), sự kiện thương mại điện tử bán cấu trúc (JSON Lines), đối soát tài chính từ các ví điện tử (CSV/Parquet từ MoMo, VNPay), và tỷ giá ngoại tệ phục vụ kiểm toán thanh toán quốc tế (REST API).

**3. Xây dựng động cơ kiểm soát chất lượng và cách ly dữ liệu lỗi:** Thiết lập hệ thống luật kiểm định chất lượng để lọc các vi phạm về cấu trúc, kiểu dữ liệu, miền giá trị và ràng buộc tham chiếu; hiện thực hóa vùng cách ly dữ liệu lỗi (Quarantine Zone) cùng ứng dụng quản trị (Data Steward) cho phép theo dõi, duyệt và tái xử lý các bản ghi ngoại lệ mà không làm gián đoạn luồng xử lý chính.

**4. Mô hình hóa và xây dựng Kho dữ liệu phân tích (Gold Layer):** Thiết kế và triển khai mô hình Star Schema trên cơ sở dữ liệu phân tích cột ClickHouse gồm 7 bảng Chiều hỗ trợ quản lý thay đổi lịch sử SCD Type 2 và 5 bảng Sự kiện phục vụ phân tích doanh thu, ca thu ngân, tồn kho, đối soát thanh toán và kiểm toán tỷ giá.

**5. Điều phối tự động và trực quan hóa:** Tự động hóa toàn bộ quy trình ETL thông qua Apache Airflow; xây dựng hệ thống báo cáo phân tích trực quan trên Apache Superset.

**6. Kiểm thử và đánh giá:** Thiết lập bộ kiểm thử tự động hóa toàn diện nhằm chứng minh tính đúng đắn của logic nghiệp vụ, tính toàn vẹn của dữ liệu và khả năng tối ưu hóa tài nguyên phần cứng.

---

## 3. Đối tượng và phạm vi nghiên cứu

### 3.1. Đối tượng nghiên cứu
**Kiến trúc lưu trữ và xử lý:** Kiến trúc Data Lakehouse và mô hình lưu trữ phân tầng Medallion (Bronze, Silver, Gold).

**Công nghệ tính toán và phục vụ:** Các giải thuật xử lý dữ liệu lớn trên Apache Spark (PySpark) và cơ sở dữ liệu hướng cột hiệu năng cao ClickHouse.

**Quy trình nghiệp vụ bán lẻ đa kênh:** Bán hàng tại điểm bán (POS), Quản lý kho vận và nhập hàng, Thương mại điện tử, Thanh toán và Đối soát Fintech.

**Phương pháp quản trị chất lượng:** Vòng đời xử lý bản ghi cách ly (Quarantine Lifecycle) và quy trình kiểm duyệt của Người giám hộ dữ liệu (Data Steward).

### 3.2. Phạm vi nghiên cứu
**Về mặt nghiệp vụ:** Tập trung vào 4 phân hệ cốt lõi của chuỗi siêu thị bán lẻ: (1) Nghiệp vụ bán hàng và doanh thu tại quầy; (2) Nghiệp vụ nhập kho và kiểm kê tồn kho; (3) Nghiệp vụ thanh toán số và đối soát giao dịch Fintech; (4) Nghiệp vụ kiểm toán chênh lệch tỷ giá quy đổi ngoại tệ.

**Lưu ý về mô hình doanh nghiệp và dữ liệu nghiên cứu:** Chuỗi siêu thị TC MART được xây dựng như một mô hình doanh nghiệp giả định (giả tưởng) do tác giả tự thiết kế dựa trên sự tổng hợp các quy chuẩn vận hành của ngành bán lẻ hiện đại. Toàn bộ thông tin định danh khách hàng, nhân sự, danh mục hàng hóa, số liệu giao dịch bán lẻ, chứng từ kho vận và tệp sao kê tài chính trong đề tài hoàn toàn là dữ liệu mô phỏng (synthetic data) được sinh tự động bằng giải thuật, phục vụ riêng cho mục đích nghiên cứu học thuật, chứng minh giải pháp kiến trúc Data Lakehouse và kiểm thử hiệu năng hệ thống; không phản ánh số liệu hay bí mật kinh doanh của bất kỳ tổ chức, doanh nghiệp thương mại nào.

**Về mặt công nghệ và dữ liệu:** Dữ liệu nguồn được giả lập dựa trên cấu trúc nghiệp vụ bán lẻ của hệ thống TC MART, phản ánh đầy đủ các trường hợp dữ liệu hợp lệ và các trường hợp lỗi biên (edge cases). Công nghệ cốt lõi bao gồm: Microsoft SQL Server (Source DB), MinIO (Object Storage giả lập S3 cho tầng Bronze/Silver/Quarantine), Apache Spark / PySpark (Engine xử lý và làm sạch dữ liệu), ClickHouse (Engine lưu trữ và phục vụ phân tích tầng Gold), Apache Airflow (Bộ điều phối lịch trình), Java Spring Boot (Ứng dụng giao diện Data Steward), Apache Superset (Trực quan hóa dữ liệu).

**Về mặt môi trường triển khai:** Hệ thống được đóng gói và kiểm thử thực nghiệm trên môi trường máy trạm cá nhân thông qua Docker và Docker Compose với các ràng buộc nghiêm ngặt về giới hạn tài nguyên bộ nhớ (16GB RAM). Hệ thống vận hành theo cơ chế Xử lý theo lô định kỳ (Scheduled Batch Processing); phạm vi đề tài không bao gồm việc xây dựng hạ tầng phân tán đa cụm thời gian thực (Real-time Stream Processing Cluster) trên quy mô Production của doanh nghiệp.

---

## 4. Phương pháp nghiên cứu

**1. Phương pháp nghiên cứu lý thuyết:** Nghiên cứu các tài liệu khoa học, sách chuyên khảo và chuẩn công nghiệp về Kiến trúc Data Lakehouse, phương pháp luận Kimball trong thiết kế kho dữ liệu (Star Schema, Galaxy Schema, SCD Type 1, 2, 3); phân tích các tài liệu kỹ thuật chính thống của Apache Spark, ClickHouse, Apache Iceberg và Apache Airflow để lựa chọn các giải pháp công nghệ phù hợp với ràng buộc bài toán.

**2. Phương pháp phân tích và thiết kế hệ thống:** Khảo sát các quy trình nghiệp vụ bán lẻ đa kênh để trích xuất các yêu cầu chức năng và phi chức năng; thiết kế luồng dữ liệu từ nguồn đầu vào đến tầng phân tích theo chuẩn Medallion; thiết kế lược đồ quan hệ thực thể (ERD) cho nguồn OLTP và mô hình hình sao (Star Schema) cho kho dữ liệu Gold.

**3. Phương pháp thực nghiệm và đóng gói kỹ thuật:** Triển khai mã nguồn xử lý dữ liệu bằng ngôn ngữ Python (PySpark, Pandas) và SQL (T-SQL, ClickHouse SQL); xây dựng bộ sinh dữ liệu giả lập (Data Generator) bám sát các phân phối ngẫu nhiên thực tế kết hợp chủ động cài cắm các mẫu dữ liệu lỗi để thử nghiệm sức chịu lỗi của hệ thống; đóng gói toàn bộ hạ tầng bằng Docker Compose với cơ chế phân chia profile khởi động nhằm tối ưu hóa tài nguyên phần cứng.

**4. Phương pháp kiểm thử và đánh giá:** Sử dụng framework kiểm thử tự động pytest để xây dựng bộ kiểm thử đơn vị và kiểm thử tích hợp bao phủ toàn bộ các hàm làm sạch, logic đối soát và quy tắc nghiệp vụ; thu thập số liệu thực nghiệm về thời gian xử lý của pipeline, số lượng bản ghi được chuẩn hóa, số lượng bản ghi bị cách ly và thời gian phản hồi truy vấn phân tích trên ClickHouse.

---

## 5. Bố cục báo cáo

Ngoài Phần Mở đầu, Kết luận, Tài liệu tham khảo và Phụ lục, nội dung chính của báo cáo đồ án được cấu trúc thành 5 chương như sau:

**CHƯƠNG 1: TỔNG QUAN VÀ CƠ SỞ LÝ THUYẾT:** Trình bày tổng quan về nhu cầu phân tích dữ liệu trong ngành bán lẻ; nghiên cứu cơ sở lý luận về kiến trúc Data Lakehouse và mô hình phân tầng Medallion; phân tích phương pháp mô hình hóa dữ liệu đa chiều Kimball; đồng thời giới thiệu các công nghệ cốt lõi được ứng dụng trong đề tài (MinIO, PySpark, ClickHouse, Airflow).

**CHƯƠNG 2: PHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ HỆ THỐNG:** Khảo sát và đặc tả chi tiết 5 nguồn dữ liệu của chuỗi cửa hàng TC MART; phân tích các bài toán nghiệp vụ trọng tâm (quản lý doanh thu, hao hụt kho, đối soát thanh toán điện tử, kiểm toán tỷ giá); thiết kế kiến trúc tổng thể của hệ thống, cơ chế phân bổ tài nguyên Docker và mô hình dữ liệu Star Schema tầng Gold.

**CHƯƠNG 3: HIỆN THỰC HÓA HỆ THỐNG VÀ CÁC LUỒNG XỬ LÝ DỮ LIỆU:** Mô tả chi tiết quá trình hiện thực hóa các đường ống trích xuất dữ liệu đa nguồn lên Bronze Lake; thiết kế động cơ kiểm soát chất lượng dữ liệu và chuẩn hóa sang tầng Silver; hiện thực hóa các giải thuật đối soát liên nguồn; xây dựng kho dữ liệu Gold trên ClickHouse; và triển khai ứng dụng quản trị dữ liệu cách ly (Data Steward).

**CHƯƠNG 4: KIỂM THỬ, ĐÁNH GIÁ HIỆU NĂNG VÀ TRỰC QUAN HÓA:** Trình bày kết quả kiểm thử tự động hóa 93 ca kiểm thử logic nghiệp vụ; đánh giá hiệu năng nén dữ liệu và tốc độ truy vấn của ClickHouse; giới thiệu hệ thống các Dashboard báo cáo phân tích trực quan được xây dựng trên Apache Superset.

**CHƯƠNG 5: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN:** Tổng kết các kết quả đạt được đối chiếu với mục tiêu nghiên cứu ban đầu; thẳng thắn chỉ ra các hạn chế kỹ thuật của hệ thống; từ đó đề xuất các hướng nghiên cứu và mở rộng trong tương lai.
