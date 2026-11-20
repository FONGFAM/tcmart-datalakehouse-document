# Đề xuất chỉnh sửa phần diễn giải Chương 2

**Ngày lập:** 20/11/2026.

**Tài liệu áp dụng:** [Chương 2 đã chỉnh sửa](02_Chuong_2_Nghiep_Vu_Va_Thiet_Ke_He_Thong_Da_Chinh_Sua.docx).

**Tài liệu tham chiếu:** [Đánh giá nghiệp vụ và thiết kế Chương 2](Danh_gia_Chuong_2_Nghiep_vu_va_Thiet_ke_he_thong.md).

## 1. Mục tiêu chỉnh sửa

Chỉnh sửa Chương 2 để người đọc chưa biết mã nguồn vẫn hiểu được bối cảnh nghiệp vụ, nhu cầu của người sử dụng, cách hệ thống xử lý dữ liệu và lý do lựa chọn thiết kế. Giữ những thông tin kỹ thuật đã đối chiếu; cải thiện cách tổ chức và giải thích thay vì chỉ tăng số lượng hình hoặc bảng.

Đây là bản đề xuất biên tập, chưa phải nội dung thay thế đã được đưa vào Word. Ví dụ mới khi viết cần được ghi rõ là ví dụ minh họa; không trình bày như kết quả vận hành thực tế.

## 2. Nhận định về bản hiện tại

Chương đã có các nhóm nội dung cần thiết: bối cảnh nghiệp vụ, tác nhân, chức năng, Use Case, dữ liệu nguồn, kiến trúc, kiểm soát dữ liệu lỗi, mô hình Gold và luồng xử lý. Tuy nhiên, chưa đủ để coi là bản phân tích và thiết kế hoàn chỉnh vì các phần giải thích còn ngắn và phụ thuộc nhiều vào hiểu biết kỹ thuật có sẵn của người đọc.

Các vấn đề cần xử lý:

- Đưa tên bảng, tên trường và công nghệ vào trước khi giải thích ý nghĩa nghiệp vụ.
- Có sơ đồ nhưng chưa phân tích đầy đủ quan hệ giữa các thành phần và kết quả mà người dùng nhận được.
- Có công thức nhưng chưa giải thích đủ biến, điều kiện áp dụng và ví dụ tính toán.
- Chưa theo dõi một tình huống xuyên suốt từ dữ liệu nguồn đến kết quả phân tích.
- Chưa nối rõ yêu cầu nghiệp vụ với chức năng, dữ liệu, bảng đích và tiêu chí nghiệm thu.
- Các giới hạn triển khai xuất hiện lặp lại, làm đứt mạch giải thích.
- Một số hình là bản tóm lược, chưa thay thế được mô hình thiết kế chi tiết.

## 3. Nguyên tắc biên tập

### 3.1. Giải thích nghiệp vụ trước kỹ thuật

Mỗi mục nên trả lời lần lượt:

1. Trong hoạt động bán lẻ, tình huống nào phát sinh?
2. Người nào cần thông tin và cần để làm gì?
3. Dữ liệu nào phản ánh tình huống đó?
4. Hệ thống xử lý dữ liệu như thế nào?
5. Kết quả được lưu hoặc hiển thị ở đâu?
6. Trường hợp nào cần kiểm soát thêm?

Không bắt buộc viết sáu đoạn cho mọi mục. Tùy độ phức tạp, có thể kết hợp các ý thành những đoạn văn liên tục.

### 3.2. Mỗi hình phải được giải thích theo đúng loại

| Loại hình | Phần giải thích cần có |
|---|---|
| Use Case | Tác nhân, mục tiêu sử dụng, phạm vi, ý nghĩa quan hệ và liên kết tới đặc tả chi tiết. |
| BFD | Trách nhiệm từng nhóm chức năng, ranh giới và đầu ra. |
| Kiến trúc | Vai trò thành phần, chiều luồng dữ liệu, cơ chế tương tác và lý do tách thành phần. |
| ERD | Thực thể, khóa, bội số quan hệ, tính bắt buộc/tùy chọn và ràng buộc nghiệp vụ quan trọng. |
| Star/Galaxy Schema | Grain của Fact, chiều dùng chung, phép tổng hợp và câu hỏi phân tích được đáp ứng. |
| Sequence Diagram | Tình huống bắt đầu, thứ tự tương tác, nhánh thành công/thất bại và trạng thái kết thúc. |
| Sơ đồ trạng thái hoặc luồng xử lý lỗi | Ý nghĩa trạng thái, hành động, điều kiện chuyển và thao tác được phép. |

Trước hình cần giới thiệu mục đích; sau hình cần phân tích điểm quan trọng. Không chỉ nhắc lại nội dung các ô hoặc tên mũi tên.

### 3.3. Giải thích thuật ngữ tại nơi sử dụng

Ưu tiên diễn đạt bằng tiếng Việt, sau đó giới thiệu thuật ngữ kỹ thuật và dùng nhất quán. Ví dụ:

- Grain: một dòng dữ liệu đại diện cho sự kiện hoặc trạng thái nào.
- Snapshot: bản ghi trạng thái tại một thời điểm xác định.
- Staging: bảng tạm để chuẩn bị và kiểm tra dữ liệu trước khi công bố.
- Idempotency: chạy lại cùng dữ liệu không làm nhân đôi hoặc thay đổi sai số liệu nghiệp vụ.
- Quarantine: vùng lưu các vi phạm để theo dõi và xử lý.
- Surrogate key: khóa thay thế dùng để định danh một phiên bản của đối tượng trong kho dữ liệu.

Chỉ giải thích lại khi ngữ cảnh cần thiết; tránh biến từng mục thành bảng thuật ngữ lặp lại.

### 3.4. Tập hợp giới hạn vào nơi dễ tra cứu

Giữ phần phạm vi ở đầu chương và bảng trạng thái chức năng ở cuối chương. Trong từng mục chỉ nhắc giới hạn khi giới hạn đó làm thay đổi cách hiểu quy trình hoặc kết quả.

Phân biệt rõ: đề xuất, đã thiết kế, đã có mã triển khai và đã được kiểm thử. Không chuyển một chức năng chưa có thành chức năng hiện có để làm câu văn thuận hơn.

## 4. Đề xuất chỉnh sửa theo từng mục

### 4.1. Mục 2.1.1 về bối cảnh và định hướng giải pháp

**Vấn đề:** hiện liệt kê vấn đề và giải pháp khá nhanh; người đọc chưa hình dung được một ngày hoạt động của chuỗi bán lẻ.

**Nội dung cần bổ sung:**

- Quy trình tổng quát từ nhập hàng, bán hàng, thanh toán đến chốt ca và đối soát.
- Người hoặc bộ phận tạo ra dữ liệu: nhân viên kho, thu ngân, hệ thống online và đối tác thanh toán.
- Chứng từ tương ứng: phiếu nhập, kiểm kê, hóa đơn, khoản thanh toán, sao kê.
- Khó khăn khi phải ghép và kiểm tra các dữ liệu này thủ công.
- Kết quả mong muốn: số liệu nào được hợp nhất, sai lệch nào được phát hiện và ai sử dụng kết quả.

**Cách trình bày:** một tình huống bán lẻ mô phỏng ngắn, tiếp theo là phân tích nhu cầu và bảng liên hệ vấn đề–giải pháp. Giữ thông tin TC MART là bối cảnh giả định.

**Tiêu chí đạt:** người đọc giải thích được vì sao cần hệ thống mà chưa cần biết MinIO, Spark hoặc ClickHouse.

### 4.2. Mục 2.1.2 về tác nhân và quyền thao tác

**Vấn đề:** mới nêu trách nhiệm và chính sách; chưa giải thích rõ mục tiêu sử dụng và ranh giới giữa các vai trò.

**Nội dung cần bổ sung:**

- Data Engineer cần theo dõi tác vụ nào, phát hiện lỗi ở đâu và khi nào chạy lại.
- Data Steward xem thông tin gì trước khi sửa hoặc ghi nhận quyết định.
- Quản lý/Auditor sử dụng báo cáo sai lệch để xác minh chứng từ như thế nào.
- Business Analyst đặt câu hỏi kinh doanh nào và nhận đầu ra gì.

**Cách trình bày:** đoạn mô tả từng vai trò kết hợp ma trận quyền. Giải thích quyền thao tác khác với điều kiện dữ liệu cho phép thao tác. Giữ JWT tập trung và giới hạn chi nhánh trong phạm vi đề xuất nếu chưa triển khai.

**Tiêu chí đạt:** phân biệt được người được phép sửa dữ liệu lỗi với người chỉ khai thác báo cáo.

### 4.3. Mục 2.1.3 về phân cấp chức năng

**Vấn đề:** còn thiên về liệt kê các khối.

**Nội dung cần bổ sung:** với mỗi nhóm chức năng, mô tả đầu vào, trách nhiệm, đầu ra và nơi chuyển kết quả tiếp theo. Ví dụ, thu thập tạo dữ liệu thô; kiểm tra chất lượng tách dữ liệu hợp lệ và vi phạm; quản trị ngoại lệ ghi quyết định; công bố Gold phục vụ phân tích.

**Cách trình bày:** sau BFD, dùng các đoạn ngắn giải thích từng nhóm. Phân biệt phân cấp chức năng với thứ tự xử lý: BFD không thay cho sơ đồ luồng dữ liệu.

**Tiêu chí đạt:** người đọc biết chức năng nào chịu trách nhiệm khi phát sinh một vấn đề cụ thể.

### 4.4. Mục 2.1.4 về sơ đồ Use Case

**Vấn đề:** phần giải thích chưa bao quát đầy đủ mục tiêu và ranh giới của các tương tác.

**Nội dung cần bổ sung:**

- Phạm vi hệ thống đang xét và lý do đặt mỗi tác nhân bên ngoài phạm vi đó.
- Mục tiêu của các Use Case chính trong hình.
- Điểm bắt đầu và kết quả người dùng nhận được.
- Liên hệ từ Use Case trong hình tới mã đặc tả.

**Đề xuất phạm vi đặc tả:**

| Nhóm | Use Case hoặc tình huống cần làm rõ | Vị trí phù hợp |
|---|---|---|
| Vận hành | Theo dõi lượt chạy, chạy lại theo ngày và xử lý tác vụ thất bại. | Phân hệ vận hành; có thể là luồng thay thế của UC01. |
| Steward | Tra cứu vi phạm, lưu bản sửa, ghi quyết định ignore/reject. | Phân hệ ngoại lệ; các thao tác cần luồng và hậu điều kiện riêng trong UC03. |
| Quản lý | Tra cứu chênh lệch ca và xem giao dịch tạo nên chênh lệch. | Use Case người dùng nghiệp vụ. |
| Fintech | Xem hoặc tạo kết quả đối soát và phân loại sai lệch. | Use Case nghiệp vụ kết hợp đặc tả xử lý nền. |
| BI | Xem báo cáo theo thời gian, cửa hàng hoặc sản phẩm. | Use Case khai thác báo cáo, theo chức năng thực tế có trong phạm vi. |

Không cần tạo một Use Case độc lập cho mọi phép lọc hoặc thao tác nhỏ. Có thể mô tả chúng như bước trong một mục tiêu lớn hơn.

**Tiêu chí đạt:** người đọc hiểu sơ đồ mà không phải tự đoán ý nghĩa từng hình elip.

### 4.5. Mục 2.1.5 về đặc tả Use Case

**Vấn đề:** UC01 và UC04 thiên về kỹ thuật; UC02 mô tả tính toán nền nhiều hơn tương tác của người xem báo cáo.

**Hướng chỉnh sửa:**

- Phân biệt Use Case tương tác của người dùng và đặc tả tiến trình xử lý nền.
- Giữ cơ chế staging tại phần thiết kế kỹ thuật; nếu vẫn đặt UC04 trong nhóm đặc tả, giải thích rõ đây là tiến trình nội bộ phục vụ yêu cầu công bố dữ liệu an toàn.
- Bổ sung bước người dùng yêu cầu xem dữ liệu, hệ thống trả kết quả và cách xử lý khi chưa có dữ liệu.
- Mỗi bước chỉ mô tả một hành động chính; tránh ghép nhiều thành phần xử lý vào một bước dài.
- Mỗi luồng ngoại lệ phải nêu điều kiện, phản hồi và trạng thái dữ liệu sau lỗi.

**Khung đặc tả đề xuất:** mã, tên, mục tiêu, tác nhân, kích hoạt, tiền điều kiện, đầu vào, luồng chính, luồng thay thế/ngoại lệ, đầu ra và hậu điều kiện.

**Tiêu chí đạt:** có thể dùng đặc tả để xây dựng kịch bản kiểm thử mà không phải bổ sung các bước bị bỏ ngỏ.

### 4.6. Mục 2.1.6 về yêu cầu phi chức năng

**Vấn đề:** có tiêu chí kiểm chứng nhưng một số khái niệm chưa được giải thích bằng tình huống.

**Nội dung cần bổ sung:** ví dụ chạy lại dữ liệu không nhân đôi doanh thu; ví dụ lỗi nạp bảng tạm nhưng dữ liệu phục vụ vẫn giữ nguyên. Với hiệu năng và tài nguyên, nêu chỉ tiêu cần đo và phạm vi đánh giá; chưa có số đo thì không khẳng định đã đạt.

**Tiêu chí đạt:** mỗi yêu cầu có cách kiểm tra rõ và không bị nhầm với kết quả kiểm thử.

### 4.7. Mục 2.2.1 về nguồn POS

**Vấn đề:** danh sách khóa rút gọn hữu ích để tra cứu nhưng chưa phải ERD đầy đủ; quan hệ nghiệp vụ giữa các bảng chưa được giải thích đủ.

**Nội dung cần bổ sung:**

- Một đơn có nhiều dòng hàng và có thể có nhiều khoản thanh toán.
- Đơn thuộc một ca, cửa hàng và nhân viên; khách hàng hoặc voucher có thể thiếu theo ràng buộc nguồn.
- Sản phẩm liên hệ danh mục, nhà cung cấp và mã vạch.
- Tồn kho được quản lý theo cửa hàng và sản phẩm.
- Lịch sử điểm phản ánh biến động của khách hàng và có thể tham chiếu đơn.

**Hình cần điều chỉnh:** bổ sung ERD có đường liên kết, bội số và khóa. Có thể chia thành các phân hệ để chữ đủ lớn; hình danh sách khóa hiện tại giữ làm bản tóm lược hoặc phụ lục.

**Tiêu chí đạt:** người đọc hiểu tại sao không thể nối trực tiếp mọi dòng hàng với mọi khoản thanh toán rồi cộng doanh thu.

### 4.8. Mục 2.2.2 về các nguồn ngoài POS

**Vấn đề:** nhiều trường dữ liệu nhưng ít giải thích trường đó phục vụ bước nghiệp vụ nào.

**Nội dung cần bổ sung:** với từng nguồn, mô tả chủ thể tạo dữ liệu, thời điểm phát sinh, một bản ghi đại diện cho điều gì, khóa, trường quan trọng và mục đích sử dụng.

Ví dụ, với sao kê, giải thích gross_amount là số tiền giao dịch trước phí, fee_amount là phí và net_amount là số tiền sau phí. Nêu lý do so với tiền POS bằng gross_amount trong phạm vi quy tắc đang xét.

Với GRN, giải thích quan hệ phiếu–dòng hàng bằng một phiếu có nhiều sản phẩm. Với dữ liệu tỷ giá/thời tiết, giữ rõ tính mô phỏng của bộ sinh hiện tại.

**Tiêu chí đạt:** người đọc biết mỗi nguồn giúp giải quyết bài toán gì và không nhầm định dạng file với loại hệ quản trị dữ liệu.

### 4.9. Mục 2.2.3 về các bài toán trọng tâm

**Vấn đề:** công thức và quy tắc hiện có còn thiếu ví dụ tính toán, ngoại lệ và diễn giải kết quả.

**Cấu trúc đề xuất cho mỗi bài toán:**

1. Tình huống phát sinh và người cần kết quả.
2. Dữ liệu cần sử dụng.
3. Quy tắc, công thức và ý nghĩa biến.
4. Ví dụ số học hợp lệ.
5. Ví dụ sai lệch và cách phân loại.
6. Đầu ra và giới hạn kết luận.

**Lưu ý theo bài toán:**

- Split-tender: phân biệt giảm giá và tiền thanh toán; tránh đếm trùng số tiền voucher.
- Ca thu ngân: phân biệt tiền mặt với tổng doanh thu; giữ rõ phạm vi hoàn tiền chưa được xử lý đầy đủ.
- Kho vận: phân biệt đáp ứng số lượng, chất lượng nhận hàng và giao đúng hạn.
- Fintech: giải thích các trạng thái bằng tình huống; thiếu giao dịch chưa đủ để kết luận gian lận.

**Tiêu chí đạt:** người đọc có thể tự tính và giải thích một ví dụ đơn giản cho mỗi bài toán.

### 4.10. Mục 2.3.1 về kiến trúc tổng thể

**Vấn đề:** tên công nghệ đã rõ nhưng hành trình dữ liệu và lý do phân tầng chưa được giải thích đủ.

**Nội dung cần bổ sung:**

- Vì sao giữ bản dữ liệu thô trước khi làm sạch.
- Silver khác Bronze ở chất lượng và cấu trúc dữ liệu như thế nào.
- Vì sao cần Gold thay vì đưa mọi bảng nguồn lên dashboard.
- Vì sao Airflow điều phối còn Spark xử lý dữ liệu.
- Data Steward can thiệp ở đâu và vì sao không sửa trực tiếp báo cáo Gold.

**Cách trình bày:** giải thích luồng dữ liệu chính trước, sau đó luồng ngoại lệ và luồng điều phối. Liên hệ từng lựa chọn kỹ thuật với nhu cầu nghiệp vụ và đánh đổi.

**Tiêu chí đạt:** người đọc kể lại được một hóa đơn đi qua các tầng nào và ở mỗi tầng có thay đổi gì.

### 4.11. Mục 2.3.2 về Quarantine

**Vấn đề:** tên trạng thái, hành động và thành phần lưu trữ xuất hiện liên tiếp; thiếu tình huống nối chúng lại.

**Nội dung cần bổ sung:**

- Ví dụ một dòng hàng có số lượng âm bị phát hiện và ghi nhận vi phạm.
- Thông tin Data Steward nhìn thấy: dữ liệu gốc, mã quy tắc và thông điệp.
- Sau khi lưu bản sửa, dữ liệu được kiểm tra lại ở bước nào.
- Nếu bản sửa vẫn sai thì điều gì xảy ra.
- Nếu nguồn đã thay đổi thì quyết định cũ được xử lý theo điều kiện nào.
- Phân biệt hành động edit/ignore/reject và trạng thái của vi phạm.

**Hình cần điều chỉnh:** nếu biểu diễn trạng thái, dùng tên trạng thái và điều kiện chuyển nhất quán; nếu biểu diễn thao tác xử lý, đặt tên là sơ đồ luồng xử lý. Không gọi một lưu đồ hành động là máy trạng thái đầy đủ.

**Tiêu chí đạt:** người đọc hiểu lưu bản sửa không đồng nghĩa dữ liệu đã được chấp nhận vào Silver; ignore cũng không tự miễn trừ DQ.

### 4.12. Mục 2.3.3 về tài nguyên

**Vấn đề:** nhiều tham số kỹ thuật làm loãng mạch phân tích chính.

**Hướng chỉnh sửa:** giữ bảng ngân sách và giải thích ngắn lý do giới hạn tài nguyên. Các chi tiết cấu hình Spark, đo RSS và kịch bản vận hành có thể chuyển sang Chương 3 hoặc phụ lục nếu đề cương cho phép. Phân biệt ngân sách cấu hình với tiêu thụ RAM thực tế.

**Tiêu chí đạt:** người đọc hiểu thiết kế phù hợp môi trường thử nghiệm nào mà không cần đọc toàn bộ hướng dẫn vận hành.

### 4.13. Mục 2.4 về mô hình dữ liệu Gold

**Vấn đề:** có đủ tên bảng nhưng thiếu lập luận lựa chọn và cách khai thác. Ma trận liên kết chưa thay thế được sơ đồ quan hệ thiết kế.

**Nội dung cần bổ sung:**

- Xác định quy trình nghiệp vụ trước khi chọn Fact và Dimension.
- Với mỗi Fact, giải thích một dòng dữ liệu đại diện cho gì bằng ví dụ.
- Với mỗi Dimension, giải thích ngữ cảnh mà nó bổ sung cho số liệu.
- Nêu câu hỏi kinh doanh mà mô hình trả lời được.
- Phân biệt số đo cộng được, số dư và tỷ lệ.
- Giải thích cách tra phiên bản chiều theo thời điểm sự kiện bằng ví dụ SCD Type 2.
- Trình bày ánh xạ nguồn–đích tiêu biểu tới cấp trường, không chỉ cấp bảng.

**Hình cần bổ sung:** sơ đồ Star/Galaxy theo DDL, thể hiện khóa và liên kết; ma trận hiện tại dùng để tóm tắt chiều dùng chung. Có thể chia sơ đồ theo quy trình và giải thích cách các quy trình dùng chung Dimension.

**Tiêu chí đạt:** người đọc hiểu vì sao cần hai Fact riêng cho dòng hàng và thanh toán, đồng thời biết nên lấy doanh thu và tồn kho từ đâu.

### 4.14. Mục 2.4.3 về Customer 360

**Vấn đề:** tên trường đầu ra nhiều hơn phần giải thích ý nghĩa và điều kiện hợp nhất.

**Nội dung cần bổ sung:** ví dụ một khách hàng xuất hiện ở POS và online; cách chuẩn hóa số điện thoại; điều kiện ghép; trường hợp không ghép được hoặc ghép có nguy cơ nhầm. Giải thích tổng chi tiêu quan sát khác với giá trị vòng đời dự báo.

**Tiêu chí đạt:** biết kết quả hợp nhất dùng để làm gì và giới hạn của việc dùng số điện thoại làm khóa ghép ứng viên.

### 4.15. Mục 2.5 về sơ đồ tuần tự

**Vấn đề:** mới giải thích thứ tự chính và một số giới hạn, chưa làm rõ trạng thái sau từng tình huống lỗi.

**Nội dung cần bổ sung:**

- Mỗi sơ đồ bắt đầu từ tình huống và đầu vào xác định.
- Giải thích các bước quan trọng theo nhóm, không chỉ đọc lại từng mũi tên.
- Có nhánh khóa bận, dữ liệu vi phạm, staging kiểm tra không đạt và mất kết nối nếu thuộc phạm vi thiết kế.
- Nêu dữ liệu nào được giữ lại và dữ liệu nào đã được công bố khi tiến trình lỗi.
- Với đối soát Fintech, giải thích khóa tham chiếu và kỳ đối soát trước phép join.

**Tiêu chí đạt:** người đọc biết hệ thống kết thúc ở trạng thái nào khi thành công và khi thất bại, không suy ra có rollback toàn bộ Gold.

## 5. Ví dụ cách viết dễ hiểu hơn

Các đoạn dưới đây minh họa cách diễn giải, chưa phải nội dung đã chèn vào Word.

### 5.1. Giải thích snapshot tồn kho

**Cách viết hiện tại:**

> Snapshot tồn kho giữ các ngày trước và thay thế snapshot cùng ngày theo khóa nghiệp vụ cửa hàng–sản phẩm.

**Cách viết đề xuất:**

> Mỗi ngày, hệ thống lưu số lượng tồn của từng sản phẩm tại từng cửa hàng. Ví dụ, cửa hàng A có 100 hộp sữa vào ngày 19/11 và 90 hộp vào ngày 20/11. Hai số liệu được lưu riêng để theo dõi trạng thái tồn theo ngày. Nếu chạy lại dữ liệu ngày 20/11, hệ thống cập nhật kết quả của ngày đó thay vì thêm một dòng trùng. Khi báo cáo tồn cuối ngày, không cộng 100 và 90 để kết luận cửa hàng còn 190 hộp sữa.

### 5.2. Giải thích grain của FACT_SALES

> Một hóa đơn có ba dòng sản phẩm sẽ tạo ba dòng tương ứng trong FACT_SALES. Mỗi dòng lưu số lượng và số tiền của một dòng hàng trên hóa đơn. Nhờ liên kết với các bảng chiều, người dùng có thể tổng hợp doanh thu theo ngày, sản phẩm, cửa hàng hoặc khách hàng. Khi đếm số hóa đơn, cần đếm mã hóa đơn riêng biệt thay vì đếm số dòng của Fact.

### 5.3. Giải thích staging và công bố dữ liệu

> Dữ liệu Gold đang được dashboard sử dụng nên cần được bảo vệ trong lúc chuẩn bị kết quả mới. Hệ thống nạp kết quả vào một bảng tạm và kiểm tra số dòng cùng tính hợp lệ của khóa. Nếu kiểm tra không đạt, bảng phục vụ hiện tại vẫn được giữ lại. Nếu đạt, hệ thống hoán đổi bảng tạm với bảng phục vụ. Cơ chế này áp dụng cho từng bảng; không có nghĩa tất cả các bảng trong kho được thay đổi cùng lúc.

### 5.4. Giải thích xử lý dữ liệu cách ly

> Khi một dòng hàng có số lượng âm, hệ thống ghi nhận dữ liệu và nguyên nhân vi phạm để Data Steward xem xét. Người xử lý có thể lưu bản sửa, nhưng thao tác lưu chưa làm dữ liệu trở thành hợp lệ. Trong lần chạy tiếp theo, pipeline áp dụng bản sửa khi phù hợp và kiểm tra lại. Chỉ bản ghi vượt qua các quy tắc mới được đưa vào tập dữ liệu hợp lệ; bản ghi vẫn sai tiếp tục được theo dõi tại vùng cách ly.

## 6. Tình huống minh họa xuyên suốt

Nên dùng một nhóm ví dụ nhất quán, tránh mỗi mục dùng một bộ mã và số liệu không liên hệ.

| Tình huống | Nội dung | Các mục sử dụng |
|---|---|---|
| Hóa đơn hợp lệ | Hai dòng hàng, có giảm giá và hai khoản thanh toán thành công khớp tổng tiền. | Nghiệp vụ, nguồn POS, DQ, FACT_SALES và FACT_PAYMENT. |
| Hóa đơn vi phạm | Số lượng hoặc tiền dòng sai; Steward lưu bản sửa và pipeline kiểm tra lại. | Use Case Steward, Quarantine và luồng tuần tự. |
| Ca thiếu tiền | Tiền đầu ca cộng thu tiền mặt khác tiền kiểm đếm cuối ca. | Công thức, UC tra cứu chênh lệch, FACT_CASHIER_SHIFT. |
| Sao kê thiếu hoặc đến muộn | Một phía có giao dịch còn phía kia chưa có tại kỳ đối soát. | Nguồn Fintech, quy tắc phân loại và giới hạn kết luận. |
| Tồn kho hai ngày | Cùng cửa hàng–sản phẩm có số tồn khác nhau theo ngày. | Grain snapshot, chạy lại và quy tắc tổng hợp. |

Mã định danh và số liệu cụ thể cần được lập thành bộ ví dụ trước khi viết để bảo đảm công thức và kết quả nhất quán. Đây là dữ liệu minh họa, không thay cho kết quả kiểm thử.

## 7. Sắp xếp lại nội dung để giảm lặp

Giữ các mục chính 2.1–2.5 nếu chưa có yêu cầu thay đổi đề cương, nhưng điều chỉnh vai trò của chúng:

- **2.1:** người sử dụng cần gì, chức năng nào đáp ứng và điều kiện nghiệm thu.
- **2.2:** dữ liệu biểu diễn hoạt động bán lẻ như thế nào và những quy tắc nghiệp vụ nào cần tuân thủ.
- **2.3:** các thành phần phối hợp để thu thập, kiểm tra, lưu trữ và quản trị dữ liệu.
- **2.4:** tổ chức dữ liệu phân tích để trả lời câu hỏi kinh doanh.
- **2.5:** thứ tự tương tác, nhánh lỗi và kết quả của các quy trình tiêu biểu.

Đưa lệnh chạy, đường dẫn khóa cụ thể, thông số kết nối và hướng dẫn thao tác triển khai sang Chương 3 hoặc phụ lục khi phù hợp. Giữ trong Chương 2 các chi tiết có tác dụng giải thích một quyết định thiết kế.

## 8. Thứ tự thực hiện

| Bước | Công việc | Kết quả cần có |
|---|---|---|
| 1 | Chốt phạm vi và bảng trạng thái chức năng. | Mô tả hiện tại và đề xuất không bị trộn. |
| 2 | Lập bộ tình huống và số liệu minh họa. | Ví dụ nhất quán xuyên các mục. |
| 3 | Viết lại diễn giải nghiệp vụ và Use Case. | Người đọc hiểu ai làm gì và nhận kết quả nào. |
| 4 | Hoàn thiện mô hình dữ liệu và ánh xạ. | Grain, khóa, quan hệ và quy tắc tổng hợp rõ ràng. |
| 5 | Viết lại phần giải thích kiến trúc, Quarantine và tuần tự. | Đầu vào, đầu ra và nhánh lỗi có ý nghĩa cụ thể. |
| 6 | Điều chỉnh hình theo nội dung đã chốt. | Hình và văn bản cùng mô tả một thiết kế. |
| 7 | Đối chiếu code và kiểm tra Word. | Không bổ sung chức năng không có căn cứ; hình, bảng và công thức đọc được. |

## 9. Tiêu chí nghiệm thu bản biên tập

- Người đọc chưa xem code có thể kể lại luồng xử lý của một hóa đơn.
- Mỗi hình có giới thiệu và phân tích; không chỉ có hình và caption.
- Mỗi Use Case trọng tâm có mục tiêu, tác nhân, đầu vào, đầu ra và ngoại lệ rõ.
- Các quy tắc số học có ý nghĩa biến, điều kiện áp dụng và ví dụ tính đúng.
- Mỗi Fact có grain, khóa, ví dụ một dòng và câu hỏi phân tích tương ứng.
- Có mô hình quan hệ nguồn và mô hình Gold đủ rõ; các ma trận chỉ đóng vai trò bổ trợ.
- Có liên hệ từ yêu cầu đến chức năng, dữ liệu, đầu ra và cách nghiệm thu.
- Thuật ngữ được giải thích trước khi sử dụng dày đặc.
- Giới hạn triển khai được trình bày có hệ thống, không lặp lại ở mọi đoạn.
- Không khẳng định số liệu hiệu năng, chức năng hoặc kết quả kiểm thử khi chưa có bằng chứng.
- Nội dung, hình và bảng không mâu thuẫn với phạm vi code đã đối chiếu.
- Bản Word sau chỉnh sửa được render và kiểm tra từng trang.

## 10. Thông tin cần bổ sung

- Đề cương hoặc mẫu trường nếu cần quyết định nội dung nào đặt ở Chương 2, Chương 3 hay phụ lục.
- Phạm vi báo cáo và dashboard thực tế để đặc tả Use Case khai thác đúng chức năng.
- Bộ dữ liệu minh họa nhất quán cho hóa đơn, thanh toán, ca thu ngân và sao kê.
- Quyết định nghiệp vụ về hoàn tiền, kỳ đối soát và cách xử lý dữ liệu đến muộn.
- Bằng chứng chạy và kết quả kiểm thử để phân biệt thiết kế với phần đã nghiệm thu.

Những thông tin chưa có không ngăn việc cải thiện phần diễn giải. Khi viết, cần giữ chúng thành giả định hoặc yêu cầu cần hoàn thiện, không tự điền thành chức năng đã triển khai.

## 11. Phản biện học thuật

Các câu hỏi cần tự kiểm tra khi hoàn thành:

1. Người đọc hiểu bài toán trước khi gặp tên công nghệ chưa?
2. Mỗi thiết kế có giải thích lý do lựa chọn và đánh đổi hay chỉ mô tả code hiện tại?
3. Ví dụ đang minh họa đúng grain và đúng quy tắc tiền tệ không?
4. Use Case có phản ánh mục tiêu người dùng hay chỉ đổi tên một hàm xử lý thành chức năng?
5. Phần đề xuất có được phân biệt với chức năng đã hiện thực không?
6. Hình vẽ có chứa quan hệ và nhánh xử lý mà văn bản chưa giải thích không?
7. Có đoạn nào người đọc phải biết mã nguồn mới hiểu được không?

Mục tiêu của lượt chỉnh sửa là làm cho Chương 2 trở thành một bản phân tích và thiết kế có thể đọc độc lập, đồng thời giữ được tính chính xác kỹ thuật đã đạt được ở lượt đối chiếu trước.
