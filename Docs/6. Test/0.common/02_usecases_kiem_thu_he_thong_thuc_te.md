# 1. Đặc Tả Các Usecase Kiểm Thử Hệ Thống Thực Tế (Production Bug-Hunting & Edge-Case Test Suite)

> **Mục tiêu**: Thiết lập tài liệu kiểm thử toàn diện, tập trung vào các **góc khuất (Edge Cases), tình huống dị biệt (Anomalies) và bẫy dữ liệu thực tế (Production Traps)** của ngành bán lẻ. Bộ kịch bản này không chỉ dừng lại ở các kiểm thử thông thường mà nhắm thẳng vào các lỗi tiềm ẩn để giúp hệ thống Data Lakehouse đạt độ hoàn thiện cao nhất.

---

## 1.1. Triết Lý Kiểm Thử Thực Chiến (Testing Philosophy)

Trong môi trường vận hành bán lẻ chuỗi quy mô lớn, dữ liệu không bao giờ hoàn hảo:
- Khách hàng gõ sai số điện thoại, mạng di động chập chờn gửi lặp sự kiện (Double Submit).
- Thu ngân thao tác nhầm tỷ giá, chia lẻ chiết khấu dẫn đến lệch 0.01 đồng.
- Giao dịch thanh toán vắt qua nửa đêm (23:59:58 $\rightarrow$ 00:00:02) gây lệch phân vùng ngày.
- File Excel của nhà cung cấp có ô bị gộp (Merged Cells), header nằm ở dòng 3.
- Máy chủ giới hạn 16GB RAM dễ bị tràn bộ nhớ nếu dính Cartesian Product khi join bảng lịch sử SCD Type 2.

**Mục tiêu của bộ Usecase này là đóng vai trò "Kẻ tấn công dữ liệu" (Data Chaos Testing)** nhằm bảo đảm hệ thống Data Lakehouse có cơ chế tự phục hồi, bẫy lỗi và cách ly vào Quarantine mà không làm sập pipeline.

---

## 1.2. Danh Mục Các Usecase Kiểm Thử Chuyên Sâu

```
                                  KIỂM THỬ THỰC CHIẾN TC MART
                                                │
         ┌──────────────────┬───────────────────┼───────────────────┬──────────────────┐
         │                  │                   │                   │                  │
   ┌─────▼──────┐    ┌──────▼─────┐      ┌──────▼─────┐      ┌──────▼─────┐     ┌──────▼─────┐
   │ Nhóm 1:    │    │ Nhóm 2:    │      │ Nhóm 3:    │      │ Nhóm 4:    │     │ Nhóm 5:    │
   │ Sai Số     │    │ Đối Soát   │      │ Định Danh  │      │ Bán Cấu    │     │ Chuỗi Cung │
   │ Tài Chính  │    │ Chéo POS & │      │ Khách Hàng │      │ Trúc JSON  │     │ Ứng & RAM  │
   │ & Làm Tròn │    │ Fintech    │      │ Customer   │      │ Nested     │     │ Máy Chủ    │
   │ (Float/Dec)│    │ (Boundary) │      │ 360 (E164) │      │ Flattening │     │ (16GB OOM) │
   └────────────┘    └────────────┘      └────────────┘      └────────────┘     └────────────┘
```

---

### 1.2.1. NHÓM 1: SAI SỐ TÀI CHÍNH, TIỀN TỆ & LÀM TRÒN (FINANCIAL PRECISION & ROUNDING)

#### 1.2.1.1. Usecase UC-FIN-01: Sai số dấu phẩy động (Floating-Point Precision Trap)
- **Bối cảnh thực tế**: Khi tính toán tổng tiền bằng kiểu `Float` / `Double` trong ngôn ngữ lập trình, phép toán $0.1 + 0.2$ có thể cho ra kết quả $0.30000000000000004$. Khi cộng dồn hàng nghìn dòng chi tiết `OrderDetail`, tổng tiền tính toán bị lệch $0.0001$ VND so với `total_amount` trên hóa đơn.
- **Dữ liệu kiểm thử**: Đơn hàng có 3 món hàng giá lần lượt: $33,333.33$ VND, $33,333.33$ VND, $33,333.34$ VND. Tổng hóa đơn là $100,000.00$ VND.
- **Nguy cơ lỗi**: Thuật toán so khớp bằng toán tử `==` báo lỗi sai lệch tiền và đẩy nhầm đơn hàng chuẩn vào Quarantine.
- **Kỳ vọng hoàn thiện**: Sử dụng kiểu dữ liệu `Decimal(15,2)` hoặc đặt ngưỡng dung sai số thực $\epsilon \le 0.001$ VND.

#### 1.2.1.2. Usecase UC-FIN-02: Phân bổ chiết khấu không chia hết (Indivisible Discount Remainder)
- **Bối cảnh thực tế**: Đơn hàng áp dụng Voucher giảm giá toàn đơn $10,000$ VND cho 3 sản phẩm có giá trị bằng nhau. Khi phân bổ chiết khấu xuống từng dòng (Line Allocation):
  $10,000 / 3 = 3,333.3333...$ VND $\rightarrow$ Mỗi dòng nhận $3,333.33$ VND.
  Tổng chiết khấu phân bổ: $3,333.33 \times 3 = 9,999.99$ VND (Hụt mất $0.01$ VND).
- **Nguy cơ lỗi**: Quy tắc đối soát nội bộ $(\sum \text{line\_total} - \text{discount} = \text{total\_amount})$ bị lệch đúng $0.01$ đồng, dẫn đến gạch bỏ đơn hàng.
- **Kỳ vọng hoàn thiện**: Thuật toán phân bổ tự động cộng dồn phần dư $0.01$ đồng vào dòng sản phẩm có giá trị lớn nhất (Largest Remainder Method).

#### 1.2.1.3. Usecase UC-FIN-03: Thanh toán phân bổ đa phương thức (Split-Tender Payment Confusion)
- **Bối cảnh thực tế**: Khách hàng mua đơn $500,000$ VND nhưng thanh toán kết hợp: $200,000$ VND tiền mặt (`CASH`) và $300,000$ VND qua ví MoMo (`E_WALLET_MOMO`).
- **Nguy cơ lỗi**: Khi đối soát với file sao kê MoMo, nếu câu lệnh JOIN lấy trường `Orders.total_amount` ($500,000$) để so với số tiền trên sao kê MoMo ($300,000$) $\rightarrow$ Hệ thống báo sai `AMOUNT_MISMATCH` (Lệch 200k).
- **Kỳ vọng hoàn thiện**: Khóa đối soát bắt buộc phải kết nối xuống dòng `OrderPayment` tương ứng với phương thức `E_WALLET_MOMO`, chỉ so khớp đúng $300,000$ VND.

#### 1.2.1.4. Usecase UC-FIN-04: Đơn giá âm hoặc Số lượng bằng 0 (Zero/Negative Values)
- **Bối cảnh thực tế**: Nhân viên thu ngân nhập trả hàng (Return/Refund) ghi nhận số lượng âm, hoặc quét mã vạch quà tặng khuyến mại với giá 0 VND.
- **Nguy cơ lỗi**: Gây lỗi chia cho 0 (`ZeroDivisionError`) khi tính đơn giá trung bình hoặc tỷ lệ chiết khấu.
- **Kỳ vọng hoàn thiện**: Tách riêng luồng hàng trả lại (Returns) và hàng khuyến mại 0 đồng có cờ định danh `is_promotional_item = 1`.

---

### 1.2.2. NHÓM 2: ĐỐI SOÁT CHÉO CỔNG THANH TOÁN & GIỜ NỬA ĐÊM (CROSS-SOURCE RECONCILIATION)

#### 1.2.2.1. Usecase UC-REC-01: Giao dịch vắt qua nửa đêm (Midnight Boundary Crossing)
- **Bối cảnh thực tế**: Khách thanh toán tại siêu thị lúc 23:59:58 ngày 18/10. Máy POS chốt hóa đơn ngày 18/10. Tuy nhiên, hệ thống máy chủ VNPay xử lý giao dịch qua cổng ngân hàng và ghi nhận thời gian thành công là 00:00:03 ngày 19/10.
- **Nguy cơ lỗi**: Nếu pipeline đối soát chạy theo phân vùng cứng từng ngày (`WHERE date = '2026-10-18'`):
  - Ngày 18: POS có đơn nhưng sao kê thiếu $\rightarrow$ Báo sai `MISSING_IN_GATEWAY` (Nghi gian lận).
  - Ngày 19: Sao kê có tiền nhưng POS không có $\rightarrow$ Báo sai `MISSING_IN_POS` (Nghi rớt mạng).
- **Kỳ vọng hoàn thiện**: Pipeline đối soát phải áp dụng **Cửa sổ trượt (Sliding Reconciliation Window)** mở rộng $\pm 2$ giờ qua ranh giới nửa đêm.

#### 1.2.2.2. Usecase UC-REC-02: Hoàn tiền một phần & Giao dịch đảo ngược (Reversed / Chargeback)
- **Bối cảnh thực tế**: Khách thanh toán MoMo thành công lúc 10:00. Đến 14:00 khách đổi trả 1 món hàng. Cổng MoMo ghi nhận giao dịch bổ sung `REVERSED` hoặc `PARTIAL_REFUND`.
- **Nguy cơ lỗi**: Phép Full Outer Join mặc định bị nhân đôi bản ghi hoặc không liên kết được dòng hoàn tiền với mã giao dịch gốc.
- **Kỳ vọng hoàn thiện**: Nhận diện trường trạng thái `status = 'REVERSED'` để ghi nhận đúng dòng tiền thực thu (Net Settlement).

#### 1.2.2.3. Usecase UC-REC-03: Kiểm toán gian lận tỷ giá thu ngân (FX Currency Manipulation)
- **Bối cảnh thực tế**: Khách nước ngoài thanh toán 100 USD. Tỷ giá Ngân hàng Nhà nước ngày hôm đó là 25,450 VND/USD (Tổng giá trị 2,545,000 VND). Thu ngân nhập tay trên POS là 23,000 VND/USD (Tổng giá trị 2,300,000 VND). Thu ngân hưởng chênh lệch ngoại tệ.
- **Kỳ vọng hoàn thiện**: Pipeline tính toán $\text{Variance} = |23,000 - 25,450| / 25,450 = 9.63\% > 3.0\% \rightarrow$ Tự động gán cờ `SUSPICIOUS_FX` và gửi cảnh báo ngay về bộ phận Thanh tra.

---

### 1.2.3. NHÓM 3: ĐỊNH DANH KHÁCH HÀNG & CUSTOMER 360 (IDENTITY RESOLUTION BUGS)

#### 1.2.3.1. Usecase UC-MDM-01: Đầu số viễn thông Việt Nam chuyển đổi từ 11 số sang 10 số
- **Bối cảnh thực tế**: Khách hàng đăng ký thẻ thành viên từ năm 2017 với số điện thoại Viettel 11 số `0168.123.4567`. Khi cài App Mobile vào năm 2026, khách đăng ký bằng số 10 số đã chuyển đổi `038.123.4567`.
- **Nguy cơ lỗi**: Phép so sánh số điện thoại trực tiếp sẽ coi đây là 2 khách hàng hoàn toàn khác nhau, làm gãy mục tiêu hợp nhất Customer 360.
- **Kỳ vọng hoàn thiện**: Bổ sung bảng tra cứu quy chuẩn đầu số viễn thông Việt Nam (016x $\rightarrow$ 03x, 012x $\rightarrow$ 07x/08x) trước khi chuyển sang chuẩn quốc tế E.164.

#### 1.2.3.2. Usecase UC-MDM-02: Số điện thoại "rác" hoặc số mặc định tại quầy
- **Bối cảnh thực tế**: Khách vãng lai không muốn đăng ký thành viên, thu ngân lười hỏi nên tự ý gõ số điện thoại `0999999999`, `0000000000` hoặc `0900000000` để hoàn tất bill.
- **Nguy cơ lỗi**: Hàng chục nghìn đơn hàng của nhiều người khác nhau bị gom chung vào 1 khách hàng ảo, khiến khách hàng này đột nhiên biến thành khách VIP Platinum với doanh số hàng tỷ đồng!
- **Kỳ vọng hoàn thiện**: Thiết lập danh sách đen (Blacklist Phone Numbers). Các số điện thoại rác/mặc định bị gán cờ `is_guest_checkout = 1` và không được tham gia tính điểm Customer 360.

#### 1.2.3.3. Usecase UC-MDM-03: Xung đột mã hóa ký tự tiếng Việt (Unicode NFC vs NFD)
- **Bối cảnh thực tế**: CSDL POS trên Windows lưu chuỗi tiếng Việt theo chuẩn Unicode tổ hợp (NFD), trong khi Web/Mobile App gửi lên theo chuẩn Unicode dựng sẵn (NFC).
  Ví dụ: Chữ `ệ` trong `Nguyễn` ở NFC là 1 ký tự (`\u1EC7`), còn ở NFD là 2 ký tự (`e` + dấu nặng + dấu ngã `\u0065\u0323\u0303`).
- **Nguy cơ lỗi**: Phép so khớp chuỗi `name_pos == name_app` trả về `FALSE` dù mắt thường nhìn giống hệt nhau 100%.
- **Kỳ vọng hoàn thiện**: Chuẩn hóa Unicode bằng hàm `unicodedata.normalize('NFC', text)` trước khi thực hiện so khớp.

---

### 1.2.4. NHÓM 4: BÓC TÁCH BÁN CẤU TRÚC JSON LINES (NESTED FLATTENING BUGS)

#### 1.2.4.1. Usecase UC-JSON-01: Mảng lồng nhau rỗng hoặc Null (`explode` vs `explode_outer`)
- **Bối cảnh thực tế**: Sự kiện khách mở giỏ hàng nhưng chưa kịp chọn mặt hàng nào (`"items": []` hoặc `"items": null`).
- **Nguy cơ lỗi kinh điển trong PySpark**: Nếu lập trình viên sử dụng hàm `explode("items")` thông thường, **toàn bộ dòng cha (đơn hàng/phiên làm việc) sẽ bị xóa sổ hoàn toàn khỏi DataFrame**! Hậu quả: Thống kê số lượng đơn hàng bị sụt giảm mà không có bất kỳ thông báo lỗi nào.
- **Kỳ vọng hoàn thiện**: Bắt buộc sử dụng `explode_outer("items")` để bảo toàn dòng cha kể cả khi mảng lồng nhau rỗng.

#### 1.2.4.2. Usecase UC-JSON-02: Biến động kiểu dữ liệu trong cùng 1 trường (Schema Drifting)
- **Bối cảnh thực tế**: Phiên bản App cũ gửi trường `"product_id": 105` (kiểu số nguyên), nhưng phiên bản App mới trên iOS lại gửi `"product_id": "PROD_105"` (kiểu chuỗi).
- **Nguy cơ lỗi**: Job PySpark bị gãy ngang với lỗi `AnalysisException: Cannot merge incompatible data types`.
- **Kỳ vọng hoàn thiện**: Định nghĩa Schema cố định (Explicit StructType) và ép kiểu an toàn với `try_cast`.

#### 1.2.4.3. Usecase UC-JSON-03: Sự kiện gửi lặp do mạng di động chập chờn (Network Retries / Double Tap)
- **Bối cảnh thực tế**: Người dùng bấm nút "Đặt Hàng" 2 lần liên tiếp do mạng 4G lag. Điện thoại gửi 2 JSON events giống hệt nhau lên server chỉ cách nhau vài mili-giây.
- **Nguy cơ lỗi**: Doanh số bán hàng bị nhân đôi.
- **Kỳ vọng hoàn thiện**: Thuật toán khử trùng lặp (Deduplication) dựa trên cặp khóa `(session_id, user_id, order_payload.online_order_code)` trong cửa sổ thời gian 5 phút.

---

### 1.2.5. NHÓM 5: CHỨNG TỪ KHO VẬN & TỐI ƯU TÀI NGUYÊN (SPREADSHEET & MEMORY CONSTRAINTS)

#### 1.2.5.1. Usecase UC-SUP-01: Ký tự dấu phẩy nằm trong nội dung trường CSV (Comma Inside Quotes)
- **Bối cảnh thực tế**: Tên mặt hàng thực tế có chứa dấu phẩy: `"Thịt bò Úc, cắt lát mỏng 500g"`.
- **Nguy cơ lỗi**: Nếu bộ parser CSV không hỗ trợ dấu ngoặc kép bọc chuỗi (Quoting), chuỗi sẽ bị tách thành 2 cột riêng biệt $\rightarrow$ Làm lệch toàn bộ các cột phía sau, giá tiền nhảy sang cột số lượng!
- **Kỳ vọng hoàn thiện**: Bộ Ingestion phải thiết lập parser có `quoteChar = '"'` và `escapeChar = '\\'`.

#### 1.2.5.2. Usecase UC-SUP-02: Bùng nổ tích Descartes khi Join SCD Type 2 (Cartesian Explosion Trap)
- **Bối cảnh thực tế**: Bảng `DIM_PRODUCT` hoặc `DIM_STORE` có theo dõi lịch sử giá/địa chỉ (SCD Type 2). Mỗi sản phẩm có 5-10 phiên bản dòng theo thời gian.
- **Nguy cơ sập máy 16GB RAM**: Khi join bảng Fact Sales với Dim Product, nếu Data Engineer **quên điều kiện lọc `is_current = 1`**, mỗi giao dịch bán hàng sẽ bị nhân bản lên 5-10 lần $\rightarrow$ Spark DataFrame từ 100,000 dòng bùng nổ lên 1,000,000 dòng, gây tràn RAM JVM và Crash container ClickHouse.
- **Kỳ vọng hoàn thiện**: Tất cả các hàm tra cứu `_lookup_dim_key()` đều bắt buộc phải có câu lệnh kiểm tra và lọc cứng `dim_df = dim_df.filter(col("is_current") == 1)`.

#### 1.2.5.3. Usecase UC-SUP-03: Kiểm tra tính lũy đẳng tuyệt đối (Idempotency Re-run Test)
- **Bối cảnh thực tế**: Job Airflow bị mất điện hoặc crash giữa chừng, hệ thống tự động retry hoặc kỹ sư Data Engineer bấm nút "Clear Task" để chạy lại ngày hôm qua.
- **Nguy cơ lỗi**: Dữ liệu ngày hôm đó bị nạp trùng (Append 2 lần), doanh thu ngày bị nhân đôi.
- **Kỳ vọng hoàn thiện**: Luôn xóa sạch phân vùng partition của ngày chạy trên ClickHouse trước khi nạp (`ALTER TABLE gold.FACT_xxx DELETE WHERE date_key = ...`).

---

## 1.3. Ma Trận Đánh Giá Nghiệm Thu Kiểm Thử (Verification Matrix)

| Nhóm Usecase | Kịch Bản Kiểm Thử | Mức Độ Rủi Ro | Giải Pháp Xử Lý Trong Pipeline | Tệp Unit Test Tương Ứng |
|---|---|:---:|---|---|
| **Tài Chính** | UC-FIN-01: Sai số dấu phẩy động | CAO | Dùng `round(..., 2)` và dung sai $\epsilon = 0.01$ | `tests/unit/test_reconciliation_logic.py` |
| **Tài Chính** | UC-FIN-02: Phân bổ chiết khấu lẻ xu | TRUNG BÌNH | Largest Remainder Method | `tests/unit/test_reconciliation_logic.py` |
| **Tài Chính** | UC-FIN-03: Thanh toán Split-Tender | RẤT CAO | Đối soát theo dòng phương thức thanh toán | `tests/unit/test_reconciliation_logic.py` |
| **Đối Soát** | UC-REC-01: Lệch mốc nửa đêm | CAO | Cửa sổ trượt trôi dạt $\pm 2$ giờ | `tests/unit/test_reconciliation_logic.py` |
| **Đối Soát** | UC-REC-03: Gian lận tỷ giá thu ngân | CAO | Tính Variance % và bẫy $> 3\%$ vào Quarantine | `tests/unit/test_fx_variance_calculation.py` |
| **Định Danh** | UC-MDM-01: SĐT Việt Nam 11 số $\rightarrow$ 10 số | TRUNG BÌNH | Regex chuẩn hóa E.164 đầu số viễn thông | `tests/unit/test_phone_normalization.py` |
| **Định Danh** | UC-MDM-02: SĐT rác / khách vãng lai | CAO | Lọc Blacklist Phone và gắn cờ `is_guest` | `tests/unit/test_phone_normalization.py` |
| **Bán Cấu Trúc** | UC-JSON-01: Mảng items rỗng / null | RẤT CAO | Bắt buộc dùng `explode_outer` thay vì `explode` | `tests/unit/test_json_flattening_safety.py` |
| **Bán Cấu Trúc** | UC-JSON-03: Gửi lặp sự kiện App | CAO | Khử trùng lặp `dropDuplicates(session, code)` | `tests/unit/test_json_flattening_safety.py` |
| **Kho Vận** | UC-SUP-03: Lệch cân bằng giao nhận | CAO | Bắt buộc `delivered == accepted + rejected` | `tests/unit/test_receipt_balance_validation.py` |
| **Hạ Tầng** | UC-SUP-02: Bùng nổ dòng SCD Type 2 | RẤT CAO | Cưỡng chế lọc `is_current = 1` trong hàm lookup | `tests/unit/test_reconciliation_logic.py` |
