# 1. Quy Tắc Nghiệp Vụ: Đối Soát Sao Kê Cổng Thanh Toán & Ví Điện Tử (Fintech Settlement Reconciliation)

Tài liệu này quy định chi tiết nghiệp vụ, cấu trúc dữ liệu, tiêu chuẩn kiểm tra toàn vẹn và các quy tắc đối soát chéo (Cross-Source Reconciliation) giữa hệ thống bán lẻ tại quầy (In-Store POS) và Báo cáo sao kê từ các đối tác cổng thanh toán (VNPay, MoMo, VietQR) của chuỗi siêu thị TC MART.

---

## 1.1. Bối Cảnh Nghiệp Vụ & Động Lực

Tại chuỗi siêu thị bán lẻ hiện đại TC MART, tỷ trọng thanh toán không dùng tiền mặt (Cashless Payment) qua ví điện tử, quét mã QR và chuyển khoản ngân hàng chiếm trên 40% tổng doanh số. 

Quy trình giao dịch bao gồm hai luồng dữ liệu độc lập:
1. **Luồng In-Store POS (Hệ thống nội bộ)**: Thu ngân tạo đơn hàng trên máy POS, chọn phương thức thanh toán điện tử (MoMo / VNPay), khách hàng quét mã QR. Khi màn hình POS nhận tín hiệu phản hồi từ ứng dụng thu ngân, hệ thống ghi nhận một bản ghi vào bảng `OrderPayment` (trạng thái `SUCCESS`).
2. **Luồng Fintech Settlement (Đối tác bên ngoài)**: Các cổng thanh toán (VNPay, MoMo, Napas VietQR) định kỳ kết ca vào 23:59:59 hàng ngày và trích xuất file sao kê giao dịch tài chính (`.csv`). File này được chuyển tự động vào hệ thống Data Lakehouse của siêu thị qua kênh SFTP / Object Storage vào rạng sáng hôm sau (04:00 AM).

### 1.1.1. Vấn đề thực tế cần giải quyết:
- **Lệch tiền (Amount Mismatch)**: Có trường hợp POS ghi nhận 500,000 VND nhưng cổng thanh toán chỉ ghi nhận 450,000 VND (do voucher giảm giá phía ví không được đồng bộ về POS, hoặc lỗi làm tròn).
- **Giao dịch rớt mạng (Dropped Transactions - Missing in POS)**: Khách hàng đã bị trừ tiền trên App ví thành công, nhưng máy POS bị mất kết nối mạng (Network Timeout), thu ngân tưởng giao dịch thất bại và yêu cầu khách trả tiền mặt. Hậu quả: Tiền vẫn về tài khoản công ty nhưng không có hóa đơn trên POS.
- **Gian lận quầy thu ngân (Missing in Gateway)**: Thu ngân thao tác ghi nhận thanh toán chuyển khoản giả mạo trên POS mà không cho khách quét mã thật. Hệ thống POS có bill nhưng sao kê ngân hàng không có tiền.

Do đó, **Data Lakehouse phải đóng vai trò là Trọng tài Tài chính độc lập**, thực hiện tự động hóa việc đối soát chéo từng dòng giao dịch (Line-by-line Reconciliation) giữa hai nguồn dữ liệu.

---

## 1.2. Đặc Tả Định Dạng File Sao Kê Đối Tác (Fintech Settlement Drop Specification)

Các đối tác thanh toán gửi file sao kê giao dịch hàng ngày vào thư mục tiếp nhận dữ liệu:
- **Quy tắc đặt tên file**: `settlement_YYYYMMDD_<partner_code>.csv`
  - Ví dụ: `settlement_20261018_vnpay.csv`, `settlement_20261018_momo.csv`.
- **Định dạng kỹ thuật**: File phẳng CSV, mã hóa UTF-8, dấu phân cách phẩy (`,`), có dòng tiêu đề (Header).

### 1.2.1. Cấu trúc trường thông tin (Schema Definition):

| STT | Tên Cột | Kiểu Dữ Liệu | Ràng Buộc | Ý Nghĩa Nghiệp Vụ |
|:---:|---|---|---|---|
| 1 | `partner_transaction_id` | `VARCHAR(64)` | NOT NULL, UNIQUE | Mã giao dịch duy nhất do đối tác cổng cấp (VD: `VNP20261018009812`) |
| 2 | `partner_code` | `VARCHAR(20)` | NOT NULL | Mã đối tác: `VNPAY`, `MOMO`, `VIETQR_NAPAS` |
| 3 | `pos_reference_id` | `VARCHAR(64)` | NOT NULL | Mã tham chiếu đơn hàng POS (`TXN-<order_id>` hoặc `<order_id>`) |
| 4 | `terminal_id` | `VARCHAR(32)` | NOT NULL | Mã định danh thiết bị POS tại quầy siêu thị |
| 5 | `transaction_time` | `TIMESTAMP` | NOT NULL | Thời gian giao dịch thành công tại cổng (`YYYY-MM-DD HH:mm:ss`) |
| 6 | `gross_amount` | `DECIMAL(15,2)` | NOT NULL, > 0 | Tổng số tiền khách hàng đã thanh toán qua cổng (VND) |
| 7 | `fee_rate` | `DECIMAL(5,4)` | NOT NULL, >= 0 | Tỷ lệ phí dịch vụ đối tác thu (Ví dụ: `0.0110` = 1.1%) |
| 8 | `fee_amount` | `DECIMAL(15,2)` | NOT NULL, >= 0 | Số tiền phí cổng thanh toán khấu trừ |
| 9 | `net_amount` | `DECIMAL(15,2)` | NOT NULL, > 0 | Số tiền thực nhận đối tác giải ngân cho siêu thị (`gross_amount - fee_amount`) |
| 10 | `status` | `VARCHAR(20)` | NOT NULL | Trạng thái giao dịch cổng: `SUCCESS`, `REVERSED`, `FAILED` |
| 11 | `checksum` | `VARCHAR(32)` | NOT NULL | Mã MD5 hash bảo đảm tính toàn vẹn của bản ghi |

---

## 1.3. Quy Tắc Đối Soát Chéo (Cross-Source Reconciliation Rules)

Quy trình đối soát chéo được thực hiện tại tầng **Silver Zone** của Data Lakehouse thông qua phép kết nối toàn phần (**Full Outer Join**) giữa dữ liệu bán lẻ POS và dữ liệu sao kê cổng thanh toán.

### 1.3.1. Khóa Liên Kết Đối Soát (Reconciliation Keys)
- Nguồn POS: `OrderPayment.transaction_code` (chuẩn hóa dạng `TXN-<order_id>`) và `OrderPayment.order_id`.
- Nguồn Fintech Settlement: `pos_reference_id` (chuẩn hóa loại bỏ khoảng trắng, tiền tố thừa).
- Điều kiện kết nối:
  $$\text{Trim}(\text{pos\_reference\_id}) = \text{Trim}(\text{OrderPayment.transaction\_code}) \quad \text{HOẶC} \quad \text{pos\_reference\_id} = \text{'TXN-'} + \text{CAST}(\text{order\_id AS VARCHAR})$$

### 1.3.2. Tiêu Chuẩn So Khớp Số Tiền (Amount Balance Equation)
Chênh lệch số tiền giao dịch giữa hai hệ thống được tính theo công thức:
$$\Delta_{\text{Amount}} = \left| \text{OrderPayment.tender\_amount\_vnd} - \text{FintechSettlement.gross\_amount} \right|$$

Toán học cân bằng phí dịch vụ phía đối tác:
$$\text{FintechSettlement.net\_amount} = \text{FintechSettlement.gross\_amount} - \text{FintechSettlement.fee\_amount}$$

### 1.3.3. Phân Loại Trạng Thái Đối Soát (Reconciliation Categories)

Mỗi bản ghi sau khi đối soát sẽ được gán một trong 5 nhãn nghiệp vụ rõ ràng:

```
                                    ┌────────────────────────┐
                                    │  Full Outer Join POS   │
                                    │    vs Settlement CSV   │
                                    └───────────┬────────────┘
                                                │
                 ┌──────────────────────────────┼──────────────────────────────┐
                 │                              │                              │
        ┌────────▼────────┐            ┌────────▼────────┐            ┌────────▼────────┐
        │  Cả 2 bên đều   │            │ Chỉ có trên POS │            │   Chỉ có trên   │
        │   có giao dịch  │            │   (Khuyết Cổng) │            │  Sao Kê Đối Tác │
        └────────┬────────┘            └────────┬────────┘            └────────┬────────┘
                 │                              │                              │
        ┌────────┴────────┐                     ▼                              ▼
        │                 │            MISSING_IN_GATEWAY                MISSING_IN_POS
        ▼                 ▼            (Nghi vấn gian lận)            (Lỗi mạng POS rớt)
    Δ_Amount = 0     Δ_Amount ≠ 0
        │                 │
        ▼                 ▼
  MATCHED_CLEAN     AMOUNT_MISMATCH
 (Hợp lệ 100%)    (Sai lệch số tiền)
```

1. **`MATCHED_CLEAN` (Khớp hoàn toàn)**:
   - Điều kiện: Giao dịch tồn tại ở cả 2 bên; Trạng thái cả 2 là `SUCCESS`; $\Delta_{\text{Amount}} = 0$.
   - Hành động: Ghi nhận hợp lệ vào tầng Silver & Gold, sẵn sàng ghi nhận doanh thu kế toán.
2. **`AMOUNT_MISMATCH` (Lệch số tiền thanh toán)**:
   - Điều kiện: Khớp mã tham chiếu, nhưng $\Delta_{\text{Amount}} > 0$.
   - Hành động: Tách riêng bản ghi vào vùng kiểm toán `Quarantine`, gắn cờ cảnh báo chênh lệch để Data Steward và bộ phận Kế toán tài chính rà soát.
3. **`MISSING_IN_POS` (Có tiền về ngân hàng nhưng không có hóa đơn POS)**:
   - Điều kiện: Giao dịch có trong file sao kê cổng nhưng không tìm thấy `order_id` / `transaction_code` tương ứng trong bảng `OrderPayment`.
   - Hành động: Ghi nhận vào danh sách công nợ treo, gửi thông báo cho Cửa hàng trưởng kiểm tra lại camera quầy thu ngân lúc xảy ra giao dịch.
4. **`MISSING_IN_GATEWAY` (POS ghi nhận thành công nhưng ngân hàng không có tiền)**:
   - Điều kiện: POS ghi nhận khách trả bằng MoMo/VNPay thành công, nhưng trong file sao kê ngày không xuất hiện giao dịch này.
   - Hành động: Đánh dấu rủi ro cao (**High Risk / Fraud Suspect**), cách ly lập tức để thanh tra chống thất thoát.
5. **`STATUS_CONFLICT` (Xung đột trạng thái giao dịch)**:
   - Điều kiện: Một bên ghi nhận `SUCCESS`, bên kia ghi nhận `REVERSED` (hoàn tiền) hoặc `FAILED`.
   - Hành động: Đẩy vào luồng giải quyết khiếu nại hoàn tiền cho khách.

---

## 1.4. Kiến Trúc Lưu Trữ & Chuyển Hóa Qua Các Tầng Lakehouse

1. **Bronze Zone (MinIO Raw Storage)**:
   - Đường dẫn: `s3a://tcmart-bronze/fintech_settlement/year=YYYY/month=MM/day=DD/settlement_YYYYMMDD_<partner>.csv`
   - Tính chất: Lưu trữ nguyên trạng (Immutable Raw), không sửa đổi, giữ nguyên checksum đối tác gửi.
2. **Silver Zone (Standardized & Reconciled Zone)**:
   - Bảng chuẩn hóa: `silver.payment_reconciliation` (định dạng Parquet / Iceberg).
   - Chứa thông tin đã được làm sạch, kiểm tra chất lượng (Data Quality), và kết quả phân loại đối soát (`reconciliation_status`).
   - Các bản ghi sai lệch được đẩy vào: `s3a://tcmart-quarantine/fintech_settlement/`.
3. **Gold Zone (ClickHouse Enterprise Star Schema)**:
   - Bảng sự kiện thanh toán: `gold.FACT_PAYMENT` được bổ sung các trường:
     - `partner_code`: Nhà cung cấp giải pháp thanh toán (`VNPAY`, `MOMO`, `CASH`, ...).
     - `reconciliation_status`: Trạng thái đối soát (`MATCHED_CLEAN`, `AMOUNT_MISMATCH`, v.v.).
     - `settlement_gross_amount`: Số tiền đối tác sao kê.
     - `partner_fee_amount`: Phí giao dịch đối tác thu.
     - `net_settlement_amount`: Số tiền thực thu về tài khoản siêu thị.
     - `discrepancy_amount`: Độ lệch chênh lệch tiền ($\Delta_{\text{Amount}}$).

---

## 1.5. Tiêu Chuẩn Kiểm Thử & Nghiệm Thu Nghiệp Vụ

1. **Bộ Mock Data thử nghiệm**:
   - Generator phải sinh được ít nhất 1,000 giao dịch đối soát sao kê.
   - Bắt buộc cấy cố ý:
     - 95% giao dịch `MATCHED_CLEAN`.
     - 2% giao dịch `AMOUNT_MISMATCH` (lệch từ 1,000 VND đến 50,000 VND).
     - 1.5% giao dịch `MISSING_IN_POS` (rớt mạng POS).
     - 1.5% giao dịch `MISSING_IN_GATEWAY` (nghi ngờ gian lận quầy).
2. **Độ chính xác của Pipeline**:
   - PySpark Job phải nhận diện chính xác 100% các bản ghi cấy lỗi.
   - Không làm mất mát hay sai lệch số tiền của các giao dịch hợp lệ.
   - Báo cáo số liệu đối soát hiển thị rõ ràng trên bảng điều khiển Superset.
