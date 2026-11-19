# CHƯƠNG 2: PHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ HỆ THỐNG

## 2.1. Khảo sát các nguồn dữ liệu đầu vào

Mô hình vận hành của chuỗi bán lẻ đa kênh TC MART đặt ra yêu cầu thu thập và tích hợp dữ liệu từ nhiều nguồn không đồng nhất cả về cấu trúc, giao thức truyền nhận và chu kỳ phát sinh. Cần nhấn mạnh rằng toàn bộ dữ liệu khảo sát và xử lý trong nghiên cứu này là dữ liệu giả lập được sinh có chủ đích dựa trên các quy chuẩn nghiệp vụ thực tế của ngành bán lẻ, phục vụ mục đích học thuật và thử nghiệm hệ thống. Hệ thống tiếp nhận năm luồng dữ liệu chính bao gồm cơ sở dữ liệu bán lẻ tại điểm bán, tệp chứng từ kho vận, luồng sự kiện thương mại điện tử, tệp đối soát cổng thanh toán số và giao diện lập trình ứng dụng tỷ giá ngoại tệ thị trường.

### 2.1.1. Nguồn cơ sở dữ liệu bán lẻ tại điểm bán (Microsoft SQL Server)

Cơ sở dữ liệu bán lẻ tại điểm bán được vận hành trên hệ quản trị cơ sở dữ liệu quan hệ Microsoft SQL Server, đảm nhiệm việc ghi nhận toàn bộ các giao dịch phát sinh trực tiếp tại các cửa hàng vật lý thuộc chuỗi siêu thị. Lược đồ cơ sở dữ liệu nguồn được chuẩn hóa ở mức dạng chuẩn 3 (3NF) với quy mô gồm 16 bảng dữ liệu, được phân chia thành 4 phân hệ chức năng nghiệp vụ cốt lõi:

Phân hệ Quản trị Cửa hàng và Nhân sự: Bao gồm 3 bảng dữ liệu quản lý thực thể địa điểm kinh doanh, đội ngũ nhân sự và hoạt động phân ca làm việc. Bảng Cửa hàng lưu trữ mã định danh, tên cửa hàng, địa chỉ và khu vực địa lý. Bảng Nhân viên quản lý hồ sơ nhân sự, chức danh công việc và cửa hàng trực thuộc. Bảng Ca thu ngân ghi nhận thời điểm mở ca, đóng ca, số tiền mặt đầu ca và số tiền mặt kết ca phục vụ công tác bàn giao.

Phân hệ Quản trị Sản phẩm và Tồn kho: Bao gồm 6 bảng dữ liệu phục vụ quản lý danh mục hàng hóa và định giá bán lẻ. Bảng Ngành hàng và Bảng Nhà cung cấp quản lý việc phân loại và nguồn gốc sản phẩm. Bảng Sản phẩm lưu trữ thông tin thuộc tính cốt lõi của mặt hàng như mã định danh lưu kho SKU, quy cách đóng gói và đơn vị tính. Bảng Mã vạch quản lý các mã vạch quốc tế gắn với từng sản phẩm. Bảng Bảng giá bán lẻ quy định chính sách giá niêm yết theo từng chi nhánh và từng khoảng thời gian. Bảng Tồn kho quầy phản ánh số lượng hàng hóa thực tế đang được lưu giữ tại từng cửa hàng.

Phân hệ Quản trị Khách hàng và Ưu đãi: Bao gồm 3 bảng dữ liệu quản lý chính sách khách hàng thân thiết. Bảng Khách hàng lưu trữ thông tin định danh, số điện thoại, ngày đăng ký và hạng thẻ tích lũy. Bảng Lịch sử điểm thưởng ghi nhận chi tiết các giao dịch tích lũy điểm khi mua hàng hoặc trừ điểm khi đổi quà. Bảng Phiếu giảm giá lưu trữ danh mục mã khuyến mại, mức giảm giá, điều kiện áp dụng giá trị đơn hàng tối thiểu và thời hạn hiệu lực.

Phân hệ Quản trị Bán lẻ và Thanh toán: Bao gồm 4 bảng dữ liệu ghi nhận dòng giao dịch thanh toán tại quầy thu ngân. Bảng Hóa đơn bán lẻ đóng vai trò chứng từ gốc, lưu trữ mã đơn hàng, ngày giờ giao dịch, định danh cửa hàng, nhân viên bán hàng, khách hàng và tổng giá trị thanh toán. Bảng Chi tiết hóa đơn lưu vết từng dòng mặt hàng được mua cùng số lượng, đơn giá và chiết khấu. Bảng Phương thức thanh toán định nghĩa các kênh thanh toán được chấp nhận như tiền mặt, chuyển khoản, ví điện tử hoặc thẻ quốc tế. Bảng Thanh toán hóa đơn ghi nhận chi tiết số tiền và hình thức thanh toán cho từng giao dịch, hỗ trợ cơ chế thanh toán đa phương thức trên một đơn hàng.

#### Bảng 2.1: Danh mục và chức năng 16 bảng nguồn trong cơ sở dữ liệu bán lẻ POS

| Nhóm phân hệ | Tên bảng nguồn | Vai trò nghiệp vụ và chức năng chính | Mức độ phát sinh dữ liệu |
| :--- | :--- | :--- | :--- |
| Cửa hàng & Nhân sự | Store | Quản lý thông tin chi nhánh cửa hàng và khu vực kinh doanh | Dữ liệu cấu hình ít biến động |
| Cửa hàng & Nhân sự | Employees | Quản lý hồ sơ nhân viên thu ngân và quản lý chi nhánh | Cập nhật định kỳ nhân sự |
| Cửa hàng & Nhân sự | CashierShift | Quản lý phiên giao dịch ca làm việc và bàn giao tiền mặt | Phát sinh theo từng ca thu ngân |
| Sản phẩm & Tồn kho | Category | Quản lý cấu trúc phân loại ngành hàng bán lẻ | Dữ liệu danh mục tham chiếu |
| Sản phẩm & Tồn kho | Supplier | Quản lý thông tin đối tác cung ứng hàng hóa | Dữ liệu danh mục tham chiếu |
| Sản phẩm & Tồn kho | Product | Quản lý danh mục sản phẩm, mã lưu kho và quy cách hàng | Biến động chậm theo danh mục |
| Sản phẩm & Tồn kho | ProductBarcode | Quản lý danh mục mã vạch quét quang học tại quầy thu ngân | Cập nhật theo sản phẩm mới |
| Sản phẩm & Tồn kho | Inventory | Theo dõi số lượng tồn kho vật lý tại từng chi nhánh quầy hàng | Cập nhật liên tục sau giao dịch |
| Sản phẩm & Tồn kho | PriceBook | Quản lý bảng giá bán lẻ và chính sách giá theo chi nhánh | Cập nhật theo quyết định giá |
| Khách hàng & Ưu đãi | Customers | Quản lý hồ sơ khách hàng thành viên và cấp độ tích lũy | Tăng trưởng theo khách hàng mới |
| Khách hàng & Ưu đãi | LoyaltyPointHistory | Ghi nhận nhật ký cộng điểm và trừ điểm thưởng của khách | Phát sinh đồng thời với đơn hàng |
| Khách hàng & Ưu đãi | Voucher | Quản lý danh mục phiếu giảm giá và điều kiện khuyến mại | Cập nhật theo chiến dịch tiếp thị |
| Bán lẻ & Thanh toán | Orders | Lưu trữ thông tin tổng quát hóa đơn giao dịch bán lẻ | Phát sinh liên tục với tần suất cao |
| Bán lẻ & Thanh toán | OrderDetail | Lưu trữ chi tiết từng mặt hàng và dòng sản phẩm trong hóa đơn | Bảng có quy mô dữ liệu lớn nhất |
| Bán lẻ & Thanh toán | PaymentMethod | Quản lý danh mục phương thức thanh toán được hỗ trợ | Dữ liệu danh mục tham chiếu |
| Bán lẻ & Thanh toán | OrderPayment | Lưu vết chi tiết từng lượt thanh toán trên một đơn hàng | Hỗ trợ thanh toán đa phương thức |

![Sơ đồ quan hệ thực thể (ERD) 16 bảng nguồn cơ sở dữ liệu bán lẻ POS](Hình%20ảnh/Hình%202.1%20-%20Sơ%20Đồ%20Quan%20Hệ%20Thực%20Thể%20ERD%2016%20Bảng%20Nguồn%20POS.png)

#### Hình 2.1: Sơ đồ quan hệ thực thể (ERD) 16 bảng nguồn cơ sở dữ liệu bán lẻ POS

### 2.1.2. Nguồn chứng từ kho vận và quản trị mua hàng (Excel và CSV)

Hoạt động tiếp nhận hàng hóa từ các nhà cung cấp tại kho tổng và các chi nhánh siêu thị được vận hành thông qua các chứng từ giao nhận dạng bảng tính. Dữ liệu này được cung cấp định kỳ dưới hai định dạng chính là Microsoft Excel và CSV:

Chứng từ Phiếu nhập kho mua hàng (Good Receipt Note - GRN): Được lưu trữ dưới dạng sổ bảng tính Excel gồm hai trang tính liên kết logic với nhau. Trang tính thứ nhất là Tiêu đề phiếu nhập kho, chứa thông tin về mã chứng từ nhập kho, ngày lập phiếu, mã đối tác nhà cung cấp, mã kho tiếp nhận và mã nhân viên thủ kho chịu trách nhiệm ký nhận. Trang tính thứ hai là Dòng chi tiết phiếu nhập kho, chứa thông tin về mã sản phẩm, số lượng đặt hàng ban đầu theo đơn mua hàng, số lượng nhà cung cấp thực giao tại cửa kho, số lượng thực tế được kiểm đếm nghiệm thu đạt chuẩn chất lượng, số lượng từ chối trả lại do hỏng vỡ hoặc cận hạn sử dụng, và đơn giá nhập hàng thỏa thuận. Quy tắc nghiệp vụ bắt buộc tại kho là số lượng giao thực tế phải bằng tổng của số lượng nghiệm thu cộng với số lượng từ chối.

Tệp bảng tính kiểm kê kho định kỳ (Physical Inventory Audit): Được xuất dưới dạng định dạng tệp phẳng CSV vào cuối mỗi tuần hoặc cuối mỗi tháng. Bảng tính ghi nhận kết quả kiểm đếm thực tế của tổ kiểm toán độc lập tại các quầy kệ của từng chi nhánh siêu thị. Các thuộc tính bao gồm ngày kiểm kê, mã cửa hàng, mã sản phẩm, số lượng tồn ghi nhận trên phần mềm quản lý kho, số lượng tồn thực tế qua kiểm đếm vật lý, số lượng chênh lệch hao hụt và ghi chú giải trình lý do mất mát hoặc hư hỏng.

### 2.1.3. Nguồn sự kiện thương mại điện tử bán cấu trúc (JSON Lines)

Kênh bán hàng trực tuyến thông qua ứng dụng di động và website thương mại điện tử phát sinh dòng dữ liệu sự kiện người dùng có tính chất bán cấu trúc, được thu thập định kỳ dưới dạng các tệp văn bản JSON Lines (.jsonl). Mỗi dòng trong tệp đại diện cho một đối tượng đơn hàng trực tuyến hoàn chỉnh với cấu trúc lồng nhau (Nested JSON):

Cấu trúc đối tượng cấp cao: Lưu trữ các trường định danh giao dịch bao gồm mã sự kiện đơn hàng, thời điểm phát sinh sự kiện, định danh phiên duyệt web của người dùng, mã định danh khách hàng, thông tin địa chỉ giao hàng và thông tin phương thức thanh toán trực tuyến được lựa chọn.

Cấu trúc danh sách lồng chi tiết mặt hàng: Được tổ chức dưới dạng một mảng các đối tượng con. Mỗi phần tử đại diện cho một sản phẩm trong giỏ hàng, bao gồm mã sản phẩm, tên mặt hàng tại thời điểm đặt, số lượng đặt mua, đơn giá niêm yết, số tiền giảm giá áp dụng riêng cho dòng sản phẩm và số tiền thành tiền của từng dòng hàng.

Cấu trúc trạng thái vận hành và giao vận: Lưu trữ thông tin đơn vị đối tác vận chuyển giao hàng chặng cuối, mã vận đơn theo dõi hành trình đơn hàng, phí giao hàng, trạng thái thanh toán trực tuyến và trạng thái bàn giao kiện hàng cho người nhận.

### 2.1.4. Nguồn tệp đối soát cổng thanh toán số Fintech (MoMo, VNPay)

Nhằm phục vụ nhu cầu thanh toán không dùng tiền mặt, chuỗi siêu thị hợp tác với các tổ chức trung gian thanh toán tài chính (Fintech) hàng đầu như MoMo và VNPay. Vào đầu ngày làm việc kế tiếp, các đối tác cổng thanh toán gửi các tệp bảng kê giao dịch đối soát định kỳ dưới dạng tệp CSV hoặc Parquet thông qua giao thức truyền tệp an toàn SFTP:

Các thuộc tính đối soát cốt lõi: Tệp sao kê bao gồm mã giao dịch duy nhất do cổng thanh toán phát hành, mã tham chiếu đơn hàng nội bộ do hệ thống bán lẻ truyền sang khi tạo yêu cầu thanh toán, số tiền thanh toán thực tế mà khách hàng đã trả, tỷ lệ và số tiền phí dịch vụ xử lý giao dịch mà cổng thanh toán khấu trừ, thời điểm giao dịch được xử lý thành công trên hạ tầng đối tác và mã trạng thái giao dịch.

Ý nghĩa nghiệp vụ: Dữ liệu sao kê độc lập từ đối tác Fintech là căn cứ duy nhất để doanh nghiệp kiểm tra xem tiền của khách hàng thanh toán quét mã QR tại quầy thu ngân đã thực sự được ghi nhận và chuyển về tài khoản thanh toán của doanh nghiệp hay chưa, đồng thời phát hiện sớm các giao dịch gian lận hoặc lỗi kết nối mạng.

![Cấu trúc dữ liệu các nguồn phi quan hệ và tệp đối soát Fintech](Hình%20ảnh/Hình%202.2%20-%20Cấu%20Trúc%20Dữ%20Liệu%20Nguồn%20Kho%20Vận%20TMĐT%20Và%20Fintech.png)

#### Hình 2.2: Cấu trúc dữ liệu các nguồn phi quan hệ và tệp đối soát Fintech

### 2.1.5. Nguồn tỷ giá ngoại tệ thị trường (Giao diện lập trình ứng dụng REST API)

Đối với các chi nhánh siêu thị đặt tại các khu vực trung tâm du lịch hoặc khu đô thị quốc tế, hệ thống cho phép khách hàng nước ngoài thanh toán bằng tiền mặt ngoại tệ (phổ biến nhất là Đô la Mỹ USD, Đồng Euro EUR và Yên Nhật JPY) hoặc thanh toán qua thẻ quốc tế được quy đổi tại quầy. Hệ thống định kỳ gọi đến giao diện lập trình ứng dụng REST API của các ngân hàng thương mại uy tín (như Ngân hàng Ngoại thương Việt Nam Vietcombank hoặc dữ liệu công bố từ Ngân hàng Nhà nước Việt Nam) để thu thập bảng tỷ giá niêm yết chính thức trong ngày. Dữ liệu tỷ giá bao gồm mã ngoại tệ, tỷ giá mua vào bằng tiền mặt, tỷ giá mua vào bằng chuyển khoản và tỷ giá bán ra bằng tiền mặt. Dữ liệu này được lưu trữ để phục vụ kiểm toán độc lập về tính trung thực của tỷ giá quy đổi mà thu ngân đã áp dụng cho khách hàng tại thời điểm thanh toán.

---

## 2.2. Đặc tả các bài toán nghiệp vụ trọng tâm

Để xây dựng một kho dữ liệu phân tích mang lại giá trị thiết thực cho doanh nghiệp bán lẻ, hệ thống TC MART Data Lakehouse tập trung giải quyết triệt để bốn bài toán nghiệp vụ trọng tâm mang tính sống còn đối với hiệu quả vận hành và kiểm soát thất thoát tài chính.

### 2.2.1. Quản lý doanh thu và hạch toán thanh toán đa phương thức (Split-tender)

Thách thức nghiệp vụ: Trong hoạt động bán lẻ siêu thị, hành vi thanh toán của khách hàng rất đa dạng. Một khách hàng có thể áp dụng đồng thời nhiều phương thức thanh toán trên cùng một đơn hàng, chẳng hạn như trả một phần bằng tiền mặt, một phần quét mã ví MoMo và phần còn lại được trừ thông qua phiếu giảm giá hoặc điểm thưởng thành viên. Hiện tượng này trong thuật ngữ chuyên ngành được gọi là thanh toán đa phương thức chia tách (Split-tender Payment).

Yêu cầu phân tích: Hệ thống phân tích truyền thống chỉ ghi nhận một phương thức thanh toán duy nhất trên bảng hóa đơn, dẫn đến sai lệch nghiêm trọng khi phân tích doanh thu theo kênh tiền tệ. Mô hình dữ liệu mới đòi hỏi phải phân rã hoàn toàn một giao dịch thành hai cấp độ phân tích độc lập nhưng liên kết chặt chẽ:

Cấp độ Dòng mặt hàng bán lẻ: Đo lường doanh thu gộp bằng tích của số lượng bán và đơn giá niêm yết, trừ đi giá trị chiết khấu riêng trên từng dòng mặt hàng để xác định doanh thu thuần của từng sản phẩm.

Cấp độ Dòng thanh toán tài chính: Phân bổ chính xác tổng số tiền phải trả của đơn hàng theo từng kênh thanh toán thực tế (tiền mặt, thẻ tín dụng, ví điện tử, điểm thưởng), đồng thời phân bổ tỷ lệ chiết khấu chung của toàn đơn hàng vào từng phương thức thanh toán tương ứng.

### 2.2.2. Kiểm toán chênh lệch tiền mặt ca thu ngân và gian lận tỷ giá

Thách thức kiểm soát nội bộ: Tiền mặt luôn là mắt xích tiềm ẩn rủi ro thất thoát cao nhất tại các điểm bán lẻ do sai sót chủ quan trong quá trình thối tiền của nhân viên thu ngân hoặc các hành vi gian lận cố ý.

Kiểm toán lệch két tiền mặt: Vào cuối mỗi ca làm việc, nhân viên thu ngân bắt buộc phải thực hiện thủ tục kiểm đếm thực tế toàn bộ tiền mặt có trong ngăn kéo két tiền và nhập số tiền này vào hệ thống để bàn giao cho quản lý cửa hàng. Hệ thống phân tích phải thực hiện tính toán số tiền mặt lý thuyết mà hệ thống ghi nhận, bằng số tiền mặt đầu ca cộng với tổng các khoản thu bằng tiền mặt trong ca, trừ đi các khoản hoàn tiền bằng tiền mặt. Số tiền chênh lệch kiểm toán là hiệu số giữa số tiền mặt thực tế kiểm đếm và số tiền mặt ghi nhận hệ thống. Nếu chênh lệch mang giá trị âm, quầy thu ngân bị thiếu tiền; nếu chênh lệch mang giá trị dương, quầy thu ngân bị thừa tiền do thối thiếu cho khách.

Kiểm toán gian lận tỷ giá ngoại tệ: Đối với các giao dịch tiếp nhận tiền mặt ngoại tệ từ khách du lịch, nhân viên thu ngân có thể lợi dụng sự thiếu hiểu biết của khách hàng hoặc việc quản lý lỏng lẻo để áp dụng tỷ giá thấp hơn tỷ giá quy định, sau đó bỏ túi phần chênh lệch khi quy đổi sang tiền đồng Việt Nam. Hệ thống phân tích phải tự động đối chiếu tỷ giá mà thu ngân đã áp dụng trên hóa đơn với tỷ giá mua vào chính thức của ngân hàng được trích xuất qua REST API tại đúng ngày giao dịch phát sinh. Nếu tỷ giá thu ngân áp dụng có mức sai lệch vượt quá ngưỡng dung sai cho phép (ví dụ chênh lệch quá 2%), hệ thống lập tức gắn cờ cảnh báo gian lận để phòng kiểm toán nội bộ xác minh.

### 2.2.3. Quản trị tồn kho, hao hụt và đánh giá năng lực nhà cung cấp

Thách thức chuỗi cung ứng: Quản trị hàng tồn kho trong ngành bán lẻ siêu thị là bài toán cân bằng giữa việc đảm bảo luôn có đủ hàng trên quầy kệ để bán và việc hạn chế tối đa chi phí tồn kho cùng rủi ro hao hụt hàng hóa cận hạn sử dụng.

Đánh giá năng lực nhà cung cấp theo chỉ số thỏa thuận mức độ dịch vụ (SLA): Khi nhà cung cấp giao hàng đến kho tiếp nhận, thủ kho thực hiện nghiệm thu chất lượng và số lượng. Dữ liệu từ chứng từ nhập kho GRN cho phép đo lường chính xác ba chỉ số then chốt: Tỷ lệ thực hiện đơn hàng (tỷ lệ phần trăm giữa số lượng giao thực tế so với số lượng đặt ban đầu), Tỷ lệ nghiệm thu đạt chuẩn (tỷ lệ phần trăm giữa số lượng đạt chuẩn so với số lượng thực giao) và Tỷ lệ từ chối trả lại (tỷ lệ phần trăm giữa số lượng hàng hỏng vỡ, cận hạn sử dụng bị trả lại so với số lượng giao). Dựa trên các chỉ số này, ban mua hàng có thể xếp hạng năng lực nhà cung cấp và đưa ra quyết định đàm phán hợp đồng.

Theo dõi hao hụt và mất mát hàng hóa: Thông qua các đợt kiểm kê kho định kỳ, hệ thống đo lường số lượng và giá trị hao hụt giữa tồn kho thực tế và tồn kho sổ sách theo từng cửa hàng và từng ngành hàng. Điều này giúp phát hiện kịp thời các hiện tượng trộm cắp nội bộ, gian lận quầy thu ngân hoặc bảo quản thực phẩm không đúng quy trình kỹ thuật.

### 2.2.4. Đối soát chênh lệch dòng tiền giữa hệ thống POS và cổng thanh toán

Thách thức đối soát liên nguồn: Trong thanh toán số quét mã QR hoặc chạm thẻ, sự cố gián đoạn kết nối mạng viễn thông giữa máy bán hàng POS của siêu thị và máy chủ xử lý của đối tác Fintech thường xuyên xảy ra. Điều này dẫn đến các tình huống bất đồng bộ dữ liệu:

Giao dịch đơn hàng treo: Khách hàng đã bị trừ tiền trên ứng dụng ví MoMo hoặc VNPay thành công, giao dịch đối tác ghi nhận thành công, nhưng đường truyền phản hồi về máy POS bị mất gói tin khiến máy POS ghi nhận đơn hàng thất bại và không in hóa đơn cho khách.

Giao dịch ghi nhận khống tại điểm bán: Thu ngân thao tác chọn phương thức thanh toán ví điện tử trên POS và hoàn tất in hóa đơn, nhưng giao dịch thực tế trên cổng thanh toán chưa được xác nhận hoặc bị lỗi mạng, dẫn đến việc siêu thị đã xuất hàng nhưng không thu được tiền từ đối tác tài chính.

Sai lệch giá trị giao dịch: Số tiền ghi nhận trên hóa đơn POS và số tiền giao dịch thành công trên bảng sao kê Fintech có sự chênh lệch do lỗi tính toán hoặc trục trặc phần mềm.

Hệ thống Data Lakehouse chịu trách nhiệm thực thi thuật toán đối soát chéo tự động liên nguồn giữa bảng thanh toán hóa đơn của POS và tệp sao kê của các đối tác Fintech, tự động phân loại trạng thái khớp lệnh, gắn cờ các giao dịch lệch tiền hoặc thiếu chứng từ để đội ngũ kế toán tiến hành xử lý hoàn tiền hoặc khiếu nại tài chính.

![Sơ đồ tuần tự quy trình đối soát chéo liên nguồn và kiểm toán tài chính](Hình%20ảnh/Hình%202.3%20-%20Sơ%20Đồ%20Tuần%20Tự%20Đối%20Soát%20Chéo%20Liên%20Nguồn%20Và%20Kiểm%20Toán%20Tài%20Chính.png)

#### Hình 2.3: Sơ đồ tuần tự quy trình đối soát chéo liên nguồn và kiểm toán tài chính

---

## 2.3. Thiết kế kiến trúc tổng thể và ngân sách tài nguyên

Nhằm xử lý hiệu quả khối lượng dữ liệu đa dạng và phục vụ các bài toán nghiệp vụ phức tạp kể trên, hệ thống được thiết kế theo kiến trúc hiện đại Data Lakehouse dựa trên mô hình phân tầng Medallion Architecture, kết hợp cơ chế kiểm soát chất lượng dữ liệu nghiêm ngặt và quản trị tài nguyên tối ưu cho môi trường phần cứng giới hạn.

### 2.3.1. Sơ đồ kiến trúc tổng thể hệ thống (Architecture Blueprint)

Kiến trúc tổng thể của hệ thống TC MART Data Lakehouse được tổ chức thành năm phân tầng chức năng liên kết chặt chẽ theo luồng dữ liệu một chiều:

Tầng Nguồn Dữ Liệu (Sourcing Layer): Đóng vai trò tiếp nhận dữ liệu từ các hệ thống tác nghiệp bên ngoài, bao gồm cơ sở dữ liệu quan hệ Microsoft SQL Server tại điểm bán, chứng từ kho Excel và CSV từ các kho tiếp nhận, tệp sự kiện thương mại điện tử JSON Lines từ ứng dụng bán hàng trực tuyến, tệp sao kê thanh toán CSV từ các đối tác ví điện tử MoMo/VNPay và giao diện lập trình ứng dụng REST API tỷ giá ngoại tệ từ hệ thống ngân hàng.

Tầng Dữ Liệu Thô (Bronze Zone - Raw Storage): Đóng vai trò vùng đệm lưu trữ dữ liệu nguyên trạng (Immutable Raw Store) được triển khai trên nền tảng MinIO S3 Object Storage tương thích giao thức lưu trữ đám mây. Dữ liệu trích xuất từ cơ sở dữ liệu nguồn được chuyển đổi và nén dưới định dạng tệp cột mở Apache Parquet, phân vùng lưu trữ theo cấu trúc thư mục ngày giao dịch. Các tệp chứng từ gốc như Excel, CSV và JSON Lines được lưu trữ nguyên bản kèm siêu dữ liệu ghi nhận nguồn gốc và thời điểm trích xuất, đảm bảo khả năng tái tạo toàn bộ dữ liệu khi cần thiết.

Tầng Dữ Liệu Sạch (Silver Zone - Conformed & Cleaned): Là trái tim xử lý dữ liệu của hệ thống, được vận hành bởi động cơ điện toán phân tán Apache Spark (PySpark). Tại tầng này, dữ liệu thô từ Bronze được đọc ra, kiểm tra nghiêm ngặt về tính hợp lệ của lược đồ cấu trúc, làm sạch các giá trị rác, chuẩn hóa định dạng thời gian và tiền tệ, xử lý biến động dữ liệu chậm SCD Type 2 bằng kỹ thuật tạo mã băm dòng, và lọc tách các bản ghi vi phạm quy tắc chất lượng dữ liệu để đẩy sang vùng cách ly lỗi. Dữ liệu sạch đạt chuẩn được lưu trữ lại trên MinIO dưới định dạng bảng chuẩn Parquet.

Tầng Dữ Liệu Phân Tích (Gold Zone - Presentation Lakehouse): Được triển khai trên nền tảng cơ sở dữ liệu định hướng cột hiệu năng cao ClickHouse. Dữ liệu từ Silver được nạp vào ClickHouse dưới dạng mô hình dữ liệu đa chiều Galaxy Schema, tối ưu hóa triệt để cho các truy vấn phân tích tổng hợp (OLAP) với tốc độ phản hồi tính bằng mili-giây thông qua cấu trúc chỉ mục thưa Sparse Index và dòng động cơ chuyên dụng ReplacingMergeTree.

Tầng Trực Quan Hóa và Ứng Dụng Nghiệp Vụ (Serving & BI Layer): Cung cấp giao diện trực quan cho người dùng doanh nghiệp. Apache Superset kết nối trực tiếp vào ClickHouse để hiển thị các bảng thông tin phân tích đa chiều (BI Dashboards) phục vụ ban lãnh đạo và các trưởng bộ phận. Đồng thời, ứng dụng nghiệp vụ Java Spring Boot cung cấp cổng giao diện web cho đội ngũ chuyên viên quản trị dữ liệu (Data Steward) trực tiếp tra cứu, kiểm tra và phê duyệt các bản ghi lỗi được cách ly.

Hệ thống được điều phối tự động hóa thông qua nền tảng Apache Airflow, chịu trách nhiệm kích hoạt tuần tự các tiến trình trích xuất, chuyển đổi và nạp dữ liệu theo lịch trình định kỳ, đảm bảo tính phụ thuộc và tính toàn vẹn của chuỗi đường ống xử lý dữ liệu.

![Sơ đồ kiến trúc tổng thể hệ sinh thái đa nguồn TC MART Data Lakehouse](Hình%20ảnh/Hình%202.4%20-%20Sơ%20Đồ%20Kiến%20Trúc%20Tổng%20Thể%20Hệ%20Sinh%20Thái%20Đa%20Nguồn%20TC%20MART%20Data%20Lakehouse.png)

#### Hình 2.4: Sơ đồ kiến trúc tổng thể hệ sinh thái đa nguồn TC MART Data Lakehouse

### 2.3.2. Thiết kế vùng cách ly dữ liệu lỗi (Quarantine Zone) và cơ chế xử lý của Data Steward

Nguyên lý thiết kế: Trong các hệ thống kho dữ liệu truyền thống, khi gặp một bản ghi bị lỗi dữ liệu (như sai định dạng ngày, thiếu khóa ngoại hoặc giá trị số âm phi lý), toàn bộ tiến trình xử lý (ETL Job) thường bị dừng đột ngột (Job Fail). Cách tiếp cận này làm tê liệt hệ thống phân tích và chậm trễ báo cáo của doanh nghiệp. Ngược lại, nếu bỏ qua bản ghi lỗi một cách âm thầm, dữ liệu sạch sẽ bị sai lệch nghiêm trọng. Để giải quyết triệt để vấn đề này, đề tài thiết kế Vùng cách ly dữ liệu lỗi (Quarantine Zone) vận hành song song với luồng xử lý chính.

Cơ chế phân luồng bản ghi lỗi: Trong quá trình xử lý tại tầng Silver, bộ lọc chất lượng dữ liệu của Apache Spark kiểm tra từng bản ghi dựa trên bộ quy tắc định sẵn. Nếu bản ghi thỏa mãn 100% các điều kiện kiểm tra, bản ghi được ghi nhận là dữ liệu sạch và nạp vào Silver Zone. Nếu bản ghi vi phạm bất kỳ điều kiện nào, tiến trình không bị dừng lại mà tự động trích xuất bản ghi đó, đóng gói kèm theo các thuộc tính siêu dữ liệu bổ sung gồm: tên tệp nguồn gốc, thời điểm phát hiện lỗi, mã quy tắc vi phạm, thông điệp mô tả lỗi chi tiết và trạng thái xử lý ban đầu (Mới phát hiện). Bản ghi lỗi được lưu trữ an toàn vào vùng Quarantine Zone trên MinIO dưới định dạng JSON Lines.

#### Bảng 2.2: Danh mục mã lỗi và chính sách phân luồng dữ liệu tại vùng cách ly Quarantine Zone

| Mã lỗi chuẩn | Tên lỗi nghiệp vụ | Mô tả nguyên nhân vi phạm | Chính sách phân luồng và xử lý |
| :--- | :--- | :--- | :--- |
| ERR_SCHEMA_INVALID | Lỗi vi phạm lược đồ | Bản ghi thiếu các cột bắt buộc hoặc sai kiểu dữ liệu quy định | Đẩy vào vùng cách ly, yêu cầu kiểm tra định dạng tệp nguồn |
| ERR_NULL_KEY | Lỗi thiếu khóa chính | Khóa nghiệp vụ hoặc khóa định danh thực thể mang giá trị rỗng | Đẩy vào vùng cách ly, chờ bổ sung định danh từ hệ thống nguồn |
| ERR_INVALID_RANGE | Lỗi giá trị ngoài khoảng | Số lượng bán, đơn giá hoặc giá trị thanh toán mang giá trị âm phi lý | Đẩy vào vùng cách ly, yêu cầu chuyên viên kiểm toán xác minh |
| ERR_FK_ORPHAN | Lỗi khóa ngoại mồ côi | Khóa tham chiếu không tồn tại trong bảng danh mục thực thể cha | Đẩy vào vùng cách ly, chờ nạp bổ sung bản ghi danh mục |
| ERR_DATE_FORMAT | Lỗi sai định dạng ngày | Chuỗi thời gian không thể bóc tách theo định dạng ISO chuẩn | Đẩy vào vùng cách ly, chờ chuẩn hóa chuỗi thời gian |
| ERR_DISCOUNT_EXCEED | Lỗi chiết khấu vượt trần | Giá trị giảm giá vượt quá tổng giá trị tiền hàng của hóa đơn | Đẩy vào vùng cách ly, kiểm tra gian lận chính sách khuyến mại |
| ERR_RECON_MISMATCH | Lỗi đối soát lệch tiền | Số tiền trên hóa đơn POS lệch so với sao kê đối tác cổng thanh toán | Đẩy vào vùng cách ly đối soát, chờ biên bản xác nhận tài chính |
| ERR_FX_ANOMALY | Lỗi tỷ giá ngoại tệ bất thường | Tỷ giá thu ngân áp dụng lệch quá ngưỡng dung sai so với ngân hàng | Đẩy vào vùng cảnh báo gian lận, gửi thông báo kiểm toán nội bộ |

![Sơ đồ kiểm soát chất lượng dữ liệu, cách ly lỗi và khắc phục dữ liệu](Hình%20ảnh/Hình%202.5%20-%20Sơ%20Đồ%20Kiểm%20Soát%20Chất%20Lượng%20Cách%20Ly%20Lỗi%20Và%20Khắc%20Phục%20Dữ%20Liệu.png)

#### Hình 2.5: Sơ đồ kiểm soát chất lượng dữ liệu, cách ly lỗi và khắc phục dữ liệu

Cổng quản trị dữ liệu lỗi (Data Steward Web Application): Đóng vai trò giao diện tương tác giữa con người và hệ thống dữ liệu. Ứng dụng được xây dựng trên nền tảng Java Spring Boot, cho phép các chuyên viên quản trị dữ liệu đăng nhập, tìm kiếm và phân loại các bản ghi lỗi theo mã lỗi hoặc theo ngày phát sinh. Chuyên viên có thể thực hiện ba hành động chính: (1) Sửa chữa dữ liệu trực tiếp trên giao diện và đánh dấu trạng thái Phê duyệt tái xử lý để tiến trình ETL tiếp theo tự động đọc lại bản ghi đã sửa vào Silver Zone; (2) Đánh dấu Hủy bỏ vĩnh viễn đối với các bản ghi rác không thể khôi phục kèm theo lý do giải trình; hoặc (3) Xuất báo cáo thống kê lỗi định kỳ gửi cho bộ phận vận hành nguồn để cải tiến chất lượng dữ liệu đầu vào.

### 2.3.3. Bảng phân bổ hạn mức tài nguyên bộ nhớ cho máy trạm 16GB RAM

Ràng buộc thực nghiệm: Đề tài được triển khai và thử nghiệm thực tế trên môi trường máy trạm cá nhân chạy hệ điều hành macOS kiến trúc x86_64 với dung lượng bộ nhớ truy xuất ngẫu nhiên (RAM) vật lý là 16 Gigabytes (GB). Trong môi trường vận hành thực tế này, hệ điều hành máy trạm cùng các ứng dụng nền tiêu thụ khoảng 4 GB RAM. Do đó, tổng hạn mức bộ nhớ khả dụng tối đa cấp phát cho toàn bộ các dịch vụ container hóa trong Docker không được vượt quá 12 GB RAM để tránh nguy cơ tràn bộ nhớ và treo toàn bộ hệ thống.

Chính sách giới hạn tài nguyên: Mỗi dịch vụ trong tệp cấu hình Docker Compose đều bắt buộc phải được khai báo tường minh hai thông số tài nguyên bộ nhớ gồm: Hạn mức bộ nhớ tối đa cho phép sử dụng và Mức bộ nhớ cam kết dự trữ tối thiểu.

#### Bảng 2.3: Bảng phân bổ hạn mức tài nguyên bộ nhớ cho các dịch vụ trong môi trường Docker

| Tên dịch vụ Docker | Vai trò chức năng trong kiến trúc | Hạn mức RAM tối đa | Mức RAM cam kết dự trữ | Ghi chú vận hành và tối ưu hóa |
| :--- | :--- | :--- | :--- | :--- |
| mssql-source | Cơ sở dữ liệu nguồn bán lẻ POS | 1.5 GB | 1.0 GB | Cấu hình giới hạn bộ nhớ đệm SQL Server |
| minio | Kho lưu trữ thô và sạch đối tượng S3 | 512 MB | 256 MB | Lưu trữ dữ liệu trên ổ cứng gắn ngoài |
| spark-master | Nút điều phối tính toán phân tán Spark | 1.0 GB | 512 MB | Quản lý tài nguyên cụm xử lý |
| spark-worker | Nút thực thi tính toán Spark (1 worker) | 1.5 GB | 1.0 GB | Cấu hình 1 nhân thực thi, bộ nhớ phân vùng tối ưu |
| clickhouse | Cơ sở dữ liệu phân tích cột Gold Zone | 1.5 GB | 1.0 GB | Giới hạn bộ nhớ truy vấn và luồng xử lý nền |
| airflow-webserver | Giao diện điều phối luồng dữ liệu | 768 MB | 384 MB | Điều phối luồng tuần tự |
| airflow-scheduler | Trình lập lịch và kích hoạt tác vụ DAGs | 768 MB | 384 MB | Giới hạn tối đa 2 tác vụ chạy đồng thời |
| data-steward | Ứng dụng web quản trị dữ liệu lỗi Java | 512 MB | 256 MB | Tối ưu hóa bộ nhớ máy ảo Java Virtual Machine |
| superset | Nền tảng trực quan hóa báo cáo BI | 768 MB | 512 MB | Kết nối trực tiếp ClickHouse, tắt bộ đệm nặng |
| Tổng cộng các dịch vụ | Môi trường hệ thống hoàn chỉnh | 8.35 GB | 5.25 GB | Nằm an toàn trong ngưỡng trần 12.0 GB RAM |

Chiến lược khởi động theo pha (Phased Startup Strategy): Nhằm đảm bảo an toàn tuyệt đối cho hệ thống, các dịch vụ không bao giờ được khởi động đồng loạt mà được chia thành các nhóm cấu hình (Docker Compose Profiles) kích hoạt theo từng giai đoạn làm việc:

Pha 1 (Nhóm nguồn): Chỉ khởi động dịch vụ cơ sở dữ liệu nguồn Microsoft SQL Server phục vụ việc tạo lập lược đồ và chạy tiến trình sinh dữ liệu mẫu giả lập.

Pha 2 (Nhóm hồ dữ liệu): Kích hoạt bổ sung dịch vụ kho lưu trữ MinIO và cụm tính toán Apache Spark khi thực hiện các bài kiểm thử quy trình trích xuất và làm sạch dữ liệu từ Bronze lên Silver.

Pha 3 (Nhóm kho dữ liệu phân tích và điều phối): Kích hoạt dịch vụ ClickHouse và Apache Airflow để vận hành toàn bộ luồng chuyển đổi tự động hóa từ Silver lên Gold.

Pha 4 (Nhóm trực quan hóa và quản trị): Kích hoạt dịch vụ Apache Superset và cổng ứng dụng Java Data Steward phục vụ demo trực quan hóa và duyệt bản ghi lỗi, đồng thời có thể tạm dừng các tiến trình tính toán nặng của Spark để giải phóng tài nguyên.

---

## 2.4. Thiết kế mô hình dữ liệu đa chiều tầng Gold (Galaxy Schema)

Tầng Gold Zone được tổ chức theo phương pháp luận thiết kế mô hình đa chiều Kimball với kiến trúc Chòm sao dữ liệu (Galaxy Schema / Fact Constellation). Kiến trúc này bao gồm một tập hợp các bảng chiều dùng chung (Conformed Dimensions) liên kết chặt chẽ với nhiều bảng sự kiện (Fact Tables) tương ứng với các quy trình nghiệp vụ kinh doanh khác nhau của chuỗi bán lẻ.

### 2.4.1. Đặc tả 7 bảng chiều (Dimensions) hỗ trợ quản trị lịch sử SCD Type 2

Các bảng chiều đóng vai trò cung cấp ngữ cảnh phân tích (ai, ở đâu, khi nào, cái gì) cho các chỉ số đo lường trong các bảng sự kiện. Để phản ánh chính xác lịch sử biến động thông tin theo thời gian của các thực thể bán lẻ (như nhân viên chuyển cửa hàng, khách hàng nâng hạng thẻ, hoặc sản phẩm thay đổi quy cách), hệ thống áp dụng kỹ thuật quản trị biến động dữ liệu chậm loại 2 (Slowly Changing Dimension Type 2 - SCD Type 2) trên các bảng chiều cốt lõi:

Cấu trúc chuẩn của bảng chiều hỗ trợ SCD Type 2: Mỗi bảng chiều bao gồm một khóa thay thế duy nhất kiểu số nguyên tự tăng đóng vai trò khóa chính nhân tạo của bảng phân tích; một khóa nghiệp vụ đại diện cho mã định danh tự nhiên từ hệ thống nguồn; các cột thuộc tính mô tả nghiệp vụ; cột ngày bắt đầu hiệu lực; cột ngày kết thúc hiệu lực; cờ đánh dấu bản ghi hiện hành (mang giá trị 1 nếu là phiên bản mới nhất, mang giá trị 0 nếu là bản ghi lịch sử trong quá khứ); và cột mã băm dòng phục vụ so sánh phát hiện biến động dữ liệu tự động.

#### Bảng 2.4: Đặc tả chi tiết 7 bảng chiều (Dimensions) trong mô hình dữ liệu đa chiều

| Tên bảng chiều | Khóa thay thế | Khóa nghiệp vụ | Các thuộc tính mô tả chính | Cơ chế quản trị lịch sử |
| :--- | :--- | :--- | :--- | :--- |
| DIM_DATE | date_key | date_actual | Ngày, tháng, năm, quý, thứ trong tuần, cờ ngày cuối tuần, cờ ngày lễ tết, tuần trong năm | Chiều tĩnh (Static Dim), tạo lập sẵn dữ liệu lịch |
| DIM_STORE | store_sk | store_code | Tên cửa hàng, địa chỉ, quận huyện, tỉnh thành phố, vùng miền kinh doanh, diện tích mặt bằng quầy | SCD Type 2 (Lưu vết lịch sử thay đổi diện tích, quản lý) |
| DIM_PRODUCT | product_sk | product_code | Tên thương mại, mã vạch, tên ngành hàng, mã phân loại, tên nhà cung cấp, quy cách bao bì, đơn vị tính | SCD Type 2 (Lưu vết thay đổi ngành hàng, nhà cung cấp) |
| DIM_CUSTOMER | customer_sk | customer_code | Họ và tên, số điện thoại, ngày đăng ký thành viên, hạng thẻ thành viên, giới tính, nhóm độ tuổi | SCD Type 2 (Lưu vết lịch sử thăng hạng thẻ thành viên) |
| DIM_EMPLOYEE | employee_sk | employee_code | Họ và tên nhân viên, chức danh công việc, cửa hàng trực thuộc, ngày vào làm việc, trạng thái hoạt động | SCD Type 2 (Lưu vết lịch sử luân chuyển chi nhánh làm việc) |
| DIM_PAYMENT_METHOD | payment_method_sk | payment_method_code | Tên hình thức thanh toán, nhóm phân loại phương thức (tiền mặt, thẻ ngân hàng, ví điện tử, điểm thưởng) | SCD Type 1 (Cập nhật trực tiếp tên mô tả phương thức) |
| DIM_VOUCHER | voucher_sk | voucher_code | Tên chương trình ưu đãi, hình thức giảm giá, giá trị giảm giá, giá trị đơn tối thiểu, ngày bắt đầu, ngày hết hạn | SCD Type 1 (Cập nhật thông tin chiến dịch khuyến mại) |

### 2.4.2. Đặc tả 5 bảng sự kiện (Facts) chỉ rõ mức độ hạt, khóa ngoại và các chỉ số đo lường

Năm bảng sự kiện đại diện cho năm quy trình kinh doanh và kiểm toán trọng tâm của chuỗi siêu thị. Mỗi bảng sự kiện được xác định rõ ràng về mức độ hạt nhỏ nhất của bản ghi (Grain), danh sách các khóa ngoại liên kết tới các bảng chiều tương ứng và tập hợp các chỉ số đo lường số lượng:

Bảng sự kiện bán lẻ (FACT_SALES): Mức độ hạt là từng dòng mặt hàng xuất hiện trên từng hóa đơn bán lẻ hoặc đơn hàng trực tuyến. Bảng liên kết với các bảng chiều Thời gian, Cửa hàng, Sản phẩm, Khách hàng, Nhân viên và Phiếu giảm giá. Các chỉ số đo lường bao gồm: số lượng bán, đơn giá niêm yết, doanh thu gộp, số tiền giảm giá trên dòng sản phẩm, số tiền phân bổ giảm giá của toàn đơn hàng và doanh thu thuần. Toàn bộ các chỉ số này đều thuộc loại chỉ số có tính cộng dồn hoàn toàn (Fully Additive Measures).

Bảng sự kiện thanh toán hóa đơn (FACT_PAYMENT): Mức độ hạt là từng giao dịch thanh toán chi tiết trên một hóa đơn. Bảng giải quyết triệt để bài toán thanh toán đa phương thức chia tách (Split-tender). Bảng liên kết với các bảng chiều Thời gian, Cửa hàng, Khách hàng và Phương thức thanh toán. Chỉ số đo lường cốt lõi là số tiền thanh toán thực tế theo từng hình thức, số tiền quy đổi theo tiền đồng Việt Nam và tỷ giá áp dụng tại thời điểm giao dịch.

Bảng sự kiện ảnh chụp tồn kho định kỳ (FACT_INVENTORY): Mức độ hạt là ảnh chụp trạng thái tồn kho vào cuối ngày của một sản phẩm cụ thể tại một cửa hàng cụ thể (Periodic Snapshot Fact). Bảng liên kết với các bảng chiều Thời gian, Cửa hàng và Sản phẩm. Các chỉ số đo lường bao gồm: số lượng tồn đầu kỳ, số lượng nhập kho trong ngày, số lượng bán ra trong ngày, số lượng hao hụt kiểm kê và số lượng tồn cuối ngày. Số lượng tồn kho là chỉ số bán cộng dồn (Semi-Additive Measure), có thể cộng dồn theo chiều sản phẩm hoặc cửa hàng nhưng không thể cộng dồn theo chiều thời gian.

Bảng sự kiện điểm thưởng thành viên (FACT_LOYALTY): Mức độ hạt là từng sự kiện tích lũy hoặc trừ điểm thưởng phát sinh từ đơn hàng hoặc đổi quà tặng của một khách hàng. Bảng liên kết với các bảng chiều Thời gian, Khách hàng và Cửa hàng. Các chỉ số đo lường bao gồm: số điểm tích lũy mới, số điểm tiêu dùng, số điểm thưởng hết hạn và số dư điểm sau giao dịch.

Bảng sự kiện kiểm toán ca thu ngân (FACT_CASHIER_SHIFT): Mức độ hạt là một phiên ca làm việc hoàn chỉnh của một nhân viên thu ngân tại một quầy thu ngân. Bảng liên kết với các bảng chiều Thời gian, Cửa hàng và Nhân viên thu ngân. Các chỉ số đo lường bao gồm: số tiền mặt bàn giao đầu ca, tổng số tiền bán hàng thu bằng tiền mặt trong ca, tổng số tiền hoàn trả khách bằng tiền mặt, số tiền mặt lý thuyết ghi nhận trên hệ thống, số tiền mặt thực tế kiểm đếm khi đóng ca và số tiền chênh lệch kiểm toán giữa thực tế và sổ sách.

#### Bảng 2.5: Đặc tả chi tiết 5 bảng sự kiện (Facts) trong mô hình dữ liệu đa chiều

| Tên bảng sự kiện | Mức độ hạt (Grain) | Danh sách các khóa ngoại (Foreign Keys) | Các chỉ số đo lường số lượng (Measures) | Loại chỉ số đo lường |
| :--- | :--- | :--- | :--- | :--- |
| FACT_SALES | Từng dòng sản phẩm trên hóa đơn bán lẻ | date_key, store_sk, product_sk, customer_sk, employee_sk, voucher_sk | Số lượng bán, đơn giá, doanh thu gộp, tiền giảm giá dòng, tiền giảm giá đơn, doanh thu thuần | Cộng dồn hoàn toàn (Fully Additive) |
| FACT_PAYMENT | Từng lượt thanh toán chi tiết trên hóa đơn | date_key, store_sk, customer_sk, payment_method_sk | Số tiền thanh toán thực tế, tỷ giá giao dịch, số tiền quy đổi tiền đồng | Cộng dồn hoàn toàn (Fully Additive) |
| FACT_INVENTORY | Ảnh chụp một sản phẩm tại một cửa hàng theo ngày | date_key, store_sk, product_sk | Số lượng tồn đầu kỳ, số lượng nhập, số lượng xuất bán, số lượng hao hụt, tồn cuối kỳ | Bán cộng dồn (Semi-Additive) |
| FACT_LOYALTY | Từng giao dịch biến động điểm của một khách hàng | date_key, customer_sk, store_sk | Điểm tích lũy phát sinh, điểm sử dụng đổi quà, số dư điểm thưởng sau giao dịch | Cộng dồn và Bán cộng dồn |
| FACT_CASHIER_SHIFT | Một phiên ca làm việc của nhân viên thu ngân | date_key, store_sk, employee_sk | Tiền mặt đầu ca, doanh thu tiền mặt, hoàn tiền mặt, tiền mặt hệ thống, tiền mặt thực tế, tiền lệch | Cộng dồn hoàn toàn (Fully Additive) |

![Sơ đồ quan hệ thực thể mô hình dữ liệu đa chiều Galaxy Schema tầng Gold](Hình%20ảnh/Hình%202.6%20-%20Sơ%20Đồ%20Kiến%20Trúc%20Mô%20Hình%20Dữ%20Liệu%20Đa%20Chiều%20Galaxy%20Schema%20Tầng%20Gold.png)

#### Hình 2.6: Sơ đồ quan hệ thực thể mô hình dữ liệu đa chiều Galaxy Schema tầng Gold

### 2.4.3. Bảng phân tích hợp nhất chân dung khách hàng đa kênh (Customer 360)

Ý nghĩa phân tích: Nhằm xóa bỏ hoàn toàn ranh giới phân mảnh dữ liệu giữa các kênh bán hàng truyền thống tại điểm bán và kênh thương mại điện tử trực tuyến, mô hình dữ liệu tầng Gold xây dựng một bảng tổng hợp phân tích chuyên biệt mang tên Bảng Chân dung khách hàng đa kênh (Customer 360).

Cấu trúc và chỉ số tổng hợp: Bảng Chân dung khách hàng sử dụng khóa thay thế khách hàng làm khóa chính và được cập nhật định kỳ mỗi ngày từ dữ liệu lịch sử bán hàng. Bảng cung cấp một bức tranh toàn diện về hành vi tiêu dùng của từng khách hàng thông qua các chỉ số định lượng:

Nhóm chỉ số giá trị vòng đời: Tổng giá trị chi tiêu tích lũy trọn đời của khách hàng, tổng số lượng đơn hàng đã giao dịch thành công trên tất cả các kênh, giá trị đơn hàng trung bình và tỷ lệ hủy đơn hàng trực tuyến.

Nhóm chỉ số tần suất và độ mới: Ngày phát sinh đơn hàng đầu tiên, ngày phát sinh đơn hàng gần đây nhất, số ngày trôi qua kể từ lần mua sắm cuối cùng và tần suất mua sắm trung bình giữa các đơn hàng.

Nhóm chỉ số hành vi và sở thích: Ngành hàng được khách hàng mua nhiều nhất về mặt doanh số, chi nhánh siêu thị mua sắm quen thuộc nhất, tỷ lệ mua hàng trực tiếp tại quầy so với mua hàng trực tuyến qua ứng dụng, và phương thức thanh toán ưa thích nhất của khách hàng.

Nhóm phân loại xếp hạng thành viên: Hạng thẻ khách hàng hiện tại, trạng thái khách hàng còn hoạt động hay có nguy cơ rời bỏ dịch vụ dựa trên ngưỡng thời gian không phát sinh đơn hàng mới. Bảng Chân dung khách hàng đóng vai trò nguồn cấp dữ liệu trực tiếp cho các chiến dịch tiếp thị cá nhân hóa và các phân tích chuyên sâu của ban quản lý chuỗi siêu thị.

![Sơ đồ kiến trúc hợp nhất chân dung khách hàng đa kênh Customer 360](Hình%20ảnh/Hình%202.7%20-%20Sơ%20Đồ%20Kiến%20Trúc%20Hợp%20Nhất%20Chân%20Dung%20Khách%20Hàng%20Đa%20Kênh%20Customer%20360.png)

#### Hình 2.7: Sơ đồ kiến trúc hợp nhất chân dung khách hàng đa kênh Customer 360

---

## Tóm tắt chương 2

Chương 2 đã hoàn thành toàn bộ công tác phân tích nghiệp vụ và thiết kế kiến trúc hệ thống dữ liệu cho chuỗi bán lẻ TC MART dựa trên nguồn dữ liệu giả lập có độ phức tạp thực tế. Chương đã khảo sát chi tiết năm nguồn dữ liệu đầu vào gồm cơ sở dữ liệu bán lẻ POS 16 bảng, chứng từ kho vận Excel và CSV, luồng sự kiện thương mại điện tử JSON Lines, tệp sao kê đối tác cổng thanh toán Fintech và giao diện lập trình ứng dụng tỷ giá ngoại tệ.

Chương đã đặc tả rõ ràng bốn bài toán nghiệp vụ trọng tâm mang tính sống còn đối với doanh nghiệp, bao gồm quản lý doanh thu thanh toán đa phương thức chia tách, kiểm toán chênh lệch tiền mặt ca thu ngân và gian lận tỷ giá, quản trị tồn kho và đánh giá năng lực nhà cung cấp theo chỉ số thỏa thuận mức độ dịch vụ, cùng bài toán đối soát chênh lệch dòng tiền liên nguồn giữa điểm bán và cổng thanh toán.

Về mặt kiến trúc kỹ thuật, chương đã xây dựng sơ đồ kiến trúc tổng thể Data Lakehouse theo mô hình phân tầng Medallion kết hợp Vùng cách ly dữ liệu lỗi Quarantine Zone có sự tham gia xử lý của ứng dụng quản trị dữ liệu Data Steward; đồng thời thiết lập ngân sách tài nguyên bộ nhớ tối ưu hóa cho máy trạm 16GB RAM với chiến lược khởi động theo pha. Cuối cùng, mô hình dữ liệu đa chiều Galaxy Schema tầng Gold được thiết kế hoàn chỉnh với 7 bảng chiều hỗ trợ quản trị lịch sử biến động SCD Type 2, 5 bảng sự kiện bao phủ toàn diện các quy trình kinh doanh và bảng tổng hợp phân tích chân dung khách hàng đa kênh Customer 360. Toàn bộ các thiết kế kiến trúc và mô hình dữ liệu này tạo tiền đề vững chắc cho việc hiện thực hóa các đường ống dữ liệu tại Chương 3.
