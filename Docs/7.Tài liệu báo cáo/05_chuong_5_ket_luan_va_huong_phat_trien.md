# CHƯƠNG 5: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

Chương cuối cùng tổng kết toàn bộ các kết quả nghiên cứu lý thuyết, thiết kế kiến trúc, hiện thực hóa mã nguồn và kiểm chứng thực nghiệm của đề tài **“Nghiên cứu, xây dựng hệ thống Data Lakehouse cho hệ thống cửa hàng TC MART bán lẻ đa kênh”**. Trên tinh thần trung thực khoa học và tư duy kỹ thuật hệ thống, chương này đối chiếu định lượng mức độ hoàn thành so với các mục tiêu ban đầu, phân tích thẳng thắn các giới hạn hiện hữu của mô hình thực nghiệm, từ đó đề xuất lộ trình nâng cấp có căn cứ hướng tới môi trường vận hành quy mô doanh nghiệp.

---

## 5.1. Kết quả đạt được

### 5.1.1. Đối chiếu mức độ hoàn thành với các mục tiêu nghiên cứu ban đầu

Xuyên suốt quá trình thực hiện, đề tài đã giải quyết trọn vẹn bài toán tích hợp, làm sạch, đối soát và phục vụ phân tích dữ liệu bán lẻ trên nền tảng mã nguồn mở với ràng buộc phần cứng máy trạm 16 GB RAM. Mức độ đáp ứng đối với từng mục tiêu cụ thể đề ra tại Phần Mở đầu được tổng hợp tại Bảng 5.1.

*Bảng 5.1: Đối chiếu định lượng kết quả đạt được với 6 mục tiêu nghiên cứu của đề tài*

| Mục tiêu nghiên cứu đề ra | Kết quả hiện thực hóa trong đề tài | Minh chứng thực nghiệm xác thực | Mức độ đạt |
| :--- | :--- | :--- | :---: |
| **1. Nghiên cứu lý thuyết & kiến trúc Lakehouse, Medallion, Kimball** | Hệ thống hóa nền tảng tiến hóa từ DWH, Data Lake đến Data Lakehouse [5]; áp dụng chuẩn phân tầng Medallion [9] và phương pháp mô hình hóa đa chiều Galaxy Schema, SCD Type 2 [1]. | Toàn văn Chương 1 và bản thiết kế kiến trúc tổng thể, ma trận chiều – sự kiện tại Chương 2. | **Hoàn thành 100%** |
| **2. Thu thập và tích hợp dữ liệu bán lẻ đa nguồn** | Xây dựng hoàn chỉnh luồng trích xuất tự động 16 bảng POS SQL Server có dấu chốt lô `_BATCH_COMMITTED` và luồng sao kê Fintech CSV có xác thực MD5; triển khai mô-đun độc lập cho Excel GRN, CSV kiểm kê, JSONL TMĐT và JSON tỷ giá/thời tiết. | Khoang `tcmart-bronze` lưu sạch 16 thư mục `CamelCase` + `_commits/`; bộ kiểm thử xác nhận cấu trúc 5 nguồn đạt 100%. | **Hoàn thành cốt lõi & mô-đun mở rộng** |
| **3. Xây dựng cổng kiểm soát chất lượng (DQ Gate) & ứng dụng Data Steward** | Thiết lập động cơ DQ hướng cấu hình YAML trên PySpark và sổ cái cách ly Apache Iceberg [11]; nối tự động vòng đời `EXPIRED` (30 ngày) / `OUTDATED`; xây dựng cổng Java 17 Spring Boot phân trang máy chủ, cưỡng chế `reason` và lưu vết bất biến. | Quản lý mượt `17.988` bản ghi cách ly thực chất (`0,63s` không cache / `0,10s` có cache) kèm luồng tái kiểm định khép kín `FastRevalidateSteward`; 23/23 ca kiểm thử Java đạt. | **Hoàn thành 100%** |
| **4. Mô hình hóa và xây dựng kho phân tích tầng Gold trên ClickHouse** | Triển khai đầy đủ **12 bảng Galaxy Schema** trên ClickHouse 24.3 [7], [10] (7 bảng chiều có `Unknown Member = 0`, `DIM_DATE` tích hợp 60 ngày lễ VN; 5 bảng sự kiện) kèm cơ chế hoán đổi bảng nguyên tử `EXCHANGE TABLES`. | Hai phiên chạy liên tiếp `Run A` và `Run B v2` cho kết quả khớp tuyệt đối trên cả 12/12 bảng (`sai lệch = 0`). | **Hoàn thành 100%** |
| **5. Điều phối tự động hóa và trực quan hóa báo cáo BI** | Xây dựng 2 DAG trên Apache Airflow 2.9.3 [12] có khóa tệp độc quyền `RunLock` và 6 gói JAR ngoại tuyến; đóng gói tự động **4 bảng điều khiển với 21 biểu đồ** trên Apache Superset 3.1.0. | Cả Full Load và 2 phiên Incremental đạt 4/4 tác vụ `success`; 10/10 chỉ số KPI trên Superset khớp ClickHouse lệch `0`. | **Hoàn thành 100%** |
| **6. Kiểm thử tự động hóa và đánh giá tối ưu tài nguyên** | Xây dựng bộ kiểm thử tự động 3 tầng gọi trực tiếp mã nguồn `src/` và dịch vụ sống; quy hoạch ngân sách 7 container theo 3 pha trong hạn mức `7,50 GB` cấu hình. | **185 / 185 ca kiểm thử hiện hành PASS (100%)** *(154 Python + 8 Live + 23 Java)*; vận hành toàn trình trên máy ảo Linux 8 GB RAM (`7,7 GiB`) – 16 GB RAM ghi nhận `0` sự kiện tràn bộ nhớ (`OOM`). | **Hoàn thành 100%** |

### 5.1.2. Đóng góp kỹ thuật và giá trị thực tiễn của giải pháp

Về mặt kỹ thuật hệ thống dữ liệu, đề tài đóng góp một mẫu hình tham chiếu hoàn chỉnh (Reference Implementation) cho các doanh nghiệp bán lẻ vừa và nhỏ muốn chuyển dịch lên kiến trúc Data Lakehouse mã nguồn mở với chi phí hạ tầng tối ưu:
1. **Thiết lập chuỗi 5 chốt chặn bảo vệ tính toàn vẹn số liệu tài chính**: Từ giao thức đóng dấu lô nguyên tử `_BATCH_COMMITTED` ở tầng Bronze, cổng kiểm định chất lượng không sửa đổi ngầm dữ liệu kèm vòng lặp tái kiểm định khép kín ở tầng Silver, kỹ thuật ánh xạ có kiểm soát *Kimball Quarantined Dimension Member* bảo toàn doanh thu khi hồ sơ khách hàng bị cách ly, thiết kế tách hạt dữ liệu `FACT_SALES` – `FACT_PAYMENT` chống bẫy nhân bản *Fan-Trap*, đến giao thức công bố không gián đoạn bằng `EXCHANGE TABLES` ở tầng Gold.
2. **Chứng minh khả năng vận hành thực chất bằng kiểm toán chéo**: Không dừng lại ở việc viết mã nguồn chạy thử đơn lẻ, toàn bộ hệ thống đã trải qua quy trình kiểm toán đối chiếu độc lập từ cơ sở dữ liệu nguồn đến giao diện người dùng cuối, loại bỏ hoàn toàn các nhánh sinh dữ liệu giả dự phòng, xử lý triệt để các lỗi nuốt ngoại lệ và xác lập tính lũy đẳng toán học qua các phiên chạy lặp thực tế.

---

## 5.2. Hạn chế của đề tài

Bên cạnh các kết quả đã đạt được và kiểm chứng, việc đánh giá khách quan hệ thống hiện tại cho thấy ba nhóm hạn chế kỹ thuật và dữ liệu cần được nhìn nhận thẳng thắn:

### 5.2.1. Hạn chế về chế độ xử lý theo lô định kỳ và phạm vi nguyên tử trên máy đơn thể

1. **Độ trễ cập nhật dữ liệu và thời gian chạy phiên tăng trưởng**: Hệ thống hiện vận hành theo mô hình xử lý theo lô định kỳ hàng ngày (*Scheduled Batch Processing*), chưa hỗ trợ thu thập biến động theo luồng sự kiện thời gian thực. Trên cấu hình giới hạn hai luồng xử lý cục bộ (`local[2]`, `512m` bộ nhớ JVM), một phiên chạy tăng trưởng toàn trình trên Airflow vẫn tiêu tốn khoảng **36 đến 38 phút** do phải quét ảnh chụp đầy đủ đối với các bảng chi tiết không có cột dấu thời gian sửa đổi riêng (`OrderDetail`, `OrderPayment`, `CashierShift`).
2. **Phạm vi nguyên tử ở mức từng bảng đơn lẻ**: Cơ chế tạo bảng tạm `gold.<bảng>__stage_<uuid>` và thực thi `EXCHANGE TABLES` trên ClickHouse bảo đảm tính nguyên tử và không gián đoạn cho **từng bảng độc lập**, nhưng chưa tạo thành một giao dịch nguyên tử toàn cục bao trùm đồng thời cả 12 bảng tầng Gold. Nếu sự cố hạ tầng xảy ra sau khi đã hoán đổi xong `FACT_SALES` nhưng trước khi hoán đổi `FACT_PAYMENT`, hai bảng có thể tạm thời chênh nhau một phiên cập nhật cho đến khi lượt chạy lại hoàn tất.
3. **Phân quyền dữ liệu trên tầng ứng dụng và chi phí nạp lạnh bộ đệm Steward**: Nhằm ưu tiên trải nghiệm thao tác trực tiếp trong mạng nội bộ, cổng Data Steward hiện định danh qua tiêu đề `X-Steward-User` và nhật ký bất biến thay vì xác thực tập trung một lần (Single Sign-On) hay phân quyền theo chi nhánh (Row-Level Security); đồng thời ở lần nạp lạnh đầu tiên khi bộ đệm 30 giây hết hạn trên tập hơn 50.000 dòng JSONL, việc phân tích chuỗi `raw_value` bằng Jackson trên container giới hạn 0,5 vCPU vẫn mất khoảng 30 giây trước khi đạt tốc độ phản hồi dưới 0,9 giây từ bộ đệm.
4. **Khai thác số đo tồn kho bán cộng qua nhiều ngày snapshot**: Biểu đồ tổng hợp tồn kho hiện hành trên Superset cho kết quả khớp tuyệt đối khi bảng `FACT_INVENTORY` lưu một ngày ảnh chụp; khi vận hành tích lũy qua nhiều ngày liên tiếp, tập dữ liệu ảo trên tầng BI cần bổ sung điều kiện lọc cứng theo ngày ảnh chụp mới nhất (`MAX(date_key)`) để ngăn cộng dồn sai lệch theo chiều thời gian.

### 5.2.2. Hạn chế về đặc trưng phân phối thống kê của bộ dữ liệu mô phỏng (Synthetic Data Gaps)

Do mục tiêu ưu tiên của bộ sinh dữ liệu hiện tại là kiểm thử sức chịu đựng (*Stress Testing*) của cổng kiểm định chất lượng và giao diện phân trang Data Steward với hàng chục nghìn bản ghi lỗi, phân phối thống kê của một số tập dữ liệu mẫu chưa sát với tỷ lệ vận hành tự nhiên tại các chuỗi siêu thị thực tế:
- **Liên kết phiên ca thu ngân và phân bố độ lệch két**: Trong tập dữ liệu mẫu nguồn POS, khóa ngoại `Orders.shift_id` được sinh ngẫu nhiên chưa ràng buộc chặt theo cùng mã cửa hàng và khung giờ mở – đóng ca, dẫn đến tổng chênh lệch két lũy kế trên `FACT_CASHIER_SHIFT` có biên độ âm lớn (`-9,99 tỷ ₫`, với `1.550` ca thiếu hụt trọng yếu và chỉ `10` ca cân bằng), trong khi thực tế vận hành siêu thị đa số ca trực dao động gần mốc cân bằng và chỉ khoảng `2% – 5%` số ca phát sinh sai lệch cần điều tra.
- **Tỷ lệ khớp tự động và lọc theo ngày trong đối soát Fintech**: Bộ sinh tệp sao kê đối tác `GenFintechSettlement.py` hiện sinh ngẫu nhiên mã tham chiếu và số tiền độc lập với bảng `OrderPayment`, đồng thời bước nạp giao dịch điện tử POS khi chạy đối soát đơn ngày chưa đóng hẹp cửa sổ lọc `target_date`, khiến hơn ba vạn giao dịch điện tử của các ngày khác cùng bị đẩy vào luồng cách ly ngoại lệ thay vì phản ánh tỷ lệ khớp tự động (*Straight-Through Processing — STP*) từ `95% – 99%` của ngành thanh toán số.
- **Phân bổ giao dịch hội viên, tách thuộc tính SCD2, đổi điểm thưởng và hóa đơn chia tách tại nguồn**: Các đơn hàng mẫu đang tập trung cao vào một nhóm hẹp khách hàng khiến 73 khách hàng vượt trần `100.000` điểm bị cách ly bởi quy tắc `DQ_CUST_02`, còn 750 bản ghi khách hàng mẫu chứa chuỗi số điện thoại lặp `0999999999` và trường số dư điểm đang nằm chung trong danh sách băm SCD Type 2 của `DIM_CUSTOMER`; lịch sử điểm thưởng mới sinh giao dịch tích điểm (`EARN`) mà chưa có giao dịch tiêu điểm (`REDEEM`); tồn kho mẫu còn chứa các giá trị biên lớn (`999.999` đơn vị); và bộ dữ liệu hạt giống SQL Server hiện mới phát sinh một phương thức thanh toán cho mỗi đơn hàng dù giải thuật `BuildFactPayment.py` và `allocate_order_discount` đã hỗ trợ đầy đủ thanh toán chia tách (*Split-Tender*) và phân bổ phần dư lớn nhất.

### 5.2.3. Hạn chế về mức độ tích hợp tự động hóa của các phân hệ vệ tinh mở rộng

Nhằm giữ sự ổn định tuyệt đối cho ngân sách bộ nhớ của đồ thị điều phối hàng ngày trên máy trạm 16 GB RAM, đồ thị `tcmart_daily_incremental` hiện mới tự động hóa trọn gói luồng cốt lõi gồm 16 bảng POS, 12 bảng Gold, đối soát thanh toán Fintech và bảo trì vòng đời Quarantine. Các mô-đun xử lý chứng từ nhập kho Excel GRN (`ProcessProcurementReceipts.py`), làm phẳng sự kiện thương mại điện tử và hợp nhất khách hàng đa kênh (`FlattenAndCleanseEcommerce.py`, `BuildCustomer360.py`) cùng mô-đun kiểm toán tỷ giá ngoại tệ (`AuditFxAndWeather.py`) mới được triển khai ở mức mã nguồn xử lý và kiểm thử đơn vị độc lập, chưa được nối thành các nhánh tác vụ chạy tự động hàng ngày trên Airflow và chưa mở rộng thêm bảng `FACT_GOODS_RECEIPT` hay `FACT_SALES_ONLINE` trên tầng phục vụ BI.

---

## 5.3. Hướng phát triển tiếp theo

Từ các kết quả nền tảng đã xác lập và những hạn chế được nhận diện rõ ở trên, đề tài đề xuất lộ trình phát triển hệ thống theo ba giai đoạn có tính khả thi cao:

### 5.3.1. Giai đoạn ngắn hạn: Chuẩn hóa dữ liệu mô phỏng sát chuẩn ngành, tối ưu tốc độ Incremental và bổ sung Data Observability

1. **Tinh chỉnh bộ sinh dữ liệu nguồn sát thực tiễn siêu thị Việt Nam**: Ràng buộc chặt `Orders.shift_id` khớp chi nhánh và khung giờ ca trực; đồng bộ `GenFintechSettlement.py` bám theo `OrderPayment` thực tế với tỷ lệ khớp sạch `95%` và `5%` lỗi cấy có chủ đích; bổ sung quy tắc chặn trần tồn kho bất thường (`DQ_INV_03: quantity_on_hand <= 50.000`); phân phối đơn hàng khách hàng theo quy luật Pareto tự nhiên kèm giao dịch đổi điểm `REDEEM` theo chuẩn hạch toán nghĩa vụ điểm thưởng (ASC 606 / IFRS 15); và sinh 5% – 10% hóa đơn thanh toán chia tách đa phương thức trực tiếp trên SQL Server POS.
2. **Rút ngắn thời gian chạy đường ống tăng trưởng xuống dưới 8 phút**: Bổ sung cột dấu thời gian cập nhật (`updated_at`) kèm chỉ mục cho các bảng giao dịch chi tiết tại nguồn để chuyển hoàn toàn sang trích xuất gia tăng theo cửa sổ ngày, tránh quét lại toàn bộ lịch sử không thay đổi và cho phép xuất bản tầng Gold theo từng phân vùng ngày (`REPLACE PARTITION`) thay vì nạp lại toàn bảng.
3. **Hợp nhất DAG đa nguồn và xây dựng Data Observability Mart**: Đưa luồng `Customer 360` và chứng từ kho vận GRN lên đồ thị Airflow định kỳ, đồng thời xây dựng bảng giám sát sức khỏe dữ liệu theo 5 trụ cột (*Freshness, Volume, Schema, Distribution, Lineage*) để theo dõi tỷ lệ đạt chuẩn DQ (mục tiêu `> 98%`) và mức độ tuân thủ SLA đường ống ngay trên Apache Superset.

### 5.3.2. Giai đoạn trung hạn: Thu thập biến động thời gian thực (CDC) và đối soát tài chính nâng cao

1. **Chuyển dịch sang kiến trúc thu thập biến động cận thời gian thực (Change Data Capture)**: Tích hợp **Debezium Server** đọc trực tiếp nhật ký giao dịch (Transaction Log) của SQL Server kết hợp hàng đợi thông điệp **Apache Kafka** và **Spark Structured Streaming** ghi liên tục vào các bảng Apache Iceberg tầng Silver, rút ngắn độ trễ phản ánh doanh thu và cảnh báo lệch két từ chu kỳ hàng ngày xuống mức vài chục giây.
2. **Mở rộng chiều sâu đối soát tài chính và chống gian lận nội bộ**: Bổ sung kiểm soát độ lệch biểu phí chiết khấu thương nhân (*Merchant Discount Rate — MDR* từ `0,5%` đến `3,9%` theo từng kênh VietQR, ví điện tử, thẻ ngân hàng) và cửa sổ treo quyết toán qua ngày cắt sổ (`TIMING_CUTOFF_LAG` theo chu kỳ `T+1..T+3`); đồng thời xây dựng bảng `FACT_RETURNS` độc lập để phát hiện hành vi gian lận két cân bằng (*Balanced-Drawer Fraud* — thu ngân hủy hóa đơn sau khi thu tiền mặt).
3. **Định danh khách hàng đa kênh lai (Hybrid Identity Resolution)**: Kết hợp khớp nối xác định qua số điện thoại với các thuật toán khớp nối xác suất và quy tắc chọn lọc thuộc tính tin cậy nhất (*Survivorship Rules*) khi khách hàng sử dụng nhiều thông tin liên hệ khác nhau giữa kênh tại quầy và ứng dụng di động.

### 5.3.3. Giai đoạn dài hạn: Dự báo nhu cầu tiêu dùng bằng Học máy và triển khai Đám mây phân tán

1. **Ứng dụng Học máy dự báo nhu cầu hàng hóa theo chu kỳ Lịch Âm Việt Nam**: Khai thác chuỗi thời gian lịch sử sạch trên `gold.FACT_SALES` kết hợp với hệ thống 60 mốc ngày lễ dương lịch, âm lịch (Rằm, Mùng Một, Tết Nguyên Đán) đã tích hợp sẵn trong `DIM_DATE` cùng dữ liệu khí tượng để huấn luyện các mô hình dự báo chuỗi thời gian (như Prophet hoặc LightGBM), tự động đề xuất lượng đặt hàng tối ưu cho từng chi nhánh nhằm giảm tỷ lệ đứt hàng (*Stock-Out Rate*) và hao hụt thực phẩm tươi sống.
2. **Triển khai hạ tầng phân tán trên nền tảng Kubernetes Cloud**: Chuyển đổi cấu trúc Docker Compose máy đơn sang các biểu đồ Helm trên cụm Kubernetes (EKS / GKE), tách độc lập cụm tính toán Spark Executor tự động co giãn (*Auto-scaling*), tích hợp danh mục quản trị trung tâm (Project Nessie / Lakekeeper), xác thực tập trung OAuth2/OIDC và phân quyền dữ liệu chi tiết đến từng cửa hàng trên Apache Superset.

---

## KẾT LUẬN CHUNG

Đồ án tốt nghiệp **“Nghiên cứu, xây dựng hệ thống Data Lakehouse cho hệ thống cửa hàng TC MART bán lẻ đa kênh”** đã hoàn thành toàn diện các mục tiêu đề ra từ nghiên cứu cơ sở lý luận, phân tích thiết kế đến hiện thực hóa và nghiệm thu định lượng. Bằng việc kết hợp hài hòa các công nghệ mã nguồn mở hiện đại gồm MinIO, Apache Spark, Apache Iceberg, ClickHouse, Apache Airflow, Java Spring Boot và Apache Superset dưới một kỷ luật kỹ thuật chặt chẽ, hệ thống đã chứng minh tính khả thi, độ tin cậy số học tuyệt đối và khả năng vận hành ổn định ngay trên phần cứng giới hạn, tạo nền tảng vững chắc để mở rộng thành nền tảng dữ liệu doanh nghiệp trong thực tiễn.
