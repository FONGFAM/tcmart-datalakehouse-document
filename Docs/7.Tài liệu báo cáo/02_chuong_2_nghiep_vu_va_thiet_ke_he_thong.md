# CHƯƠNG 2: PHÂN TÍCH NGHIỆP VỤ VÀ THIẾT KẾ HỆ THỐNG

---

## 2.1. Khảo sát các nguồn dữ liệu

Trong hệ thống bán lẻ đa kênh TC MART, dữ liệu vận hành phát sinh liên tục từ nhiều điểm chạm công nghệ phân tán với cấu trúc đa dạng. Nhằm xây dựng nền tảng Data Lakehouse hợp nhất, mục này tiến hành khảo sát toàn diện đặc tả kỹ thuật, lược đồ dữ liệu và chiến lược thu thập từ 5 nguồn dữ liệu đầu vào cốt lõi: cơ sở dữ liệu quan hệ bán lẻ POS, chứng từ kho vận Excel và CSV, luồng sự kiện thương mại điện tử JSON Lines, tệp sao kê giao dịch cổng thanh toán Fintech và giao diện lập trình ứng dụng tỷ giá ngoại tệ.

### 2.1.1. Nguồn cơ sở dữ liệu bán lẻ POS (Microsoft SQL Server)

Cơ sở dữ liệu bán lẻ tại điểm bán Microsoft SQL Server quản lý 16 bảng dữ liệu chuẩn 3NF, phân chia thành 4 phân hệ chức năng:

```mermaid
erDiagram
    STORE ||--o{ EMPLOYEES : "thuoc_ve"
    STORE ||--o{ CASHIER_SHIFT : "to_chuc_ca"
    STORE ||--o{ INVENTORY : "chua_hang"
    EMPLOYEES ||--o{ CASHIER_SHIFT : "truc_ca"
    EMPLOYEES ||--o{ ORDERS : "lap_hoa_don"
    CUSTOMERS ||--o{ ORDERS : "mua_hang"
    CUSTOMERS ||--o{ LOYALTY_POINT_HISTORY : "tich_diem"
    ORDERS ||--o{ ORDER_DETAIL : "chua_dong_hang"
    ORDERS ||--o{ ORDER_PAYMENT : "thanh_toan"
    CATEGORY ||--o{ PRODUCT : "phan_loai"
    SUPPLIER ||--o{ PRODUCT : "cung_ung"
    PRODUCT ||--o{ PRODUCT_BARCODE : "co_ma_vach"
    PRODUCT ||--o{ PRICE_BOOK : "niem_yet_gia"
    PRODUCT ||--o{ INVENTORY : "ton_kho"
    PRODUCT ||--o{ ORDER_DETAIL : "ban_ra"
    PAYMENT_METHOD ||--o{ ORDER_PAYMENT : "ap_dung"
    VOUCHER ||--o{ ORDERS : "giam_gia"

    STORE {
        int store_id PK
        string store_code
        string store_name
        decimal floor_area_sqm
        string region
    }
    EMPLOYEES {
        int employee_id PK
        int store_id FK
        string employee_name
        string role_title
    }
    CASHIER_SHIFT {
        int shift_id PK
        int employee_id FK
        int store_id FK
        decimal cash_opening
        decimal cash_closing_actual
    }
    CUSTOMERS {
        int customer_id PK
        string customer_code
        string phone_number
        string loyalty_tier
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        int store_id FK
        int employee_id FK
        datetime order_date
        decimal total_amount
    }
    ORDER_DETAIL {
        int order_detail_id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
        decimal discount_amount
    }
    ORDER_PAYMENT {
        int payment_id PK
        int order_id FK
        int payment_method_id FK
        decimal payment_amount
        string currency_code
    }
    PRODUCT {
        int product_id PK
        int category_id FK
        int supplier_id FK
        string product_code
        string product_name
    }
    PRODUCT_BARCODE {
        int barcode_id PK
        int product_id FK
        string barcode
        boolean is_primary
    }
    PRICE_BOOK {
        int price_id PK
        int product_id FK
        int store_id FK
        decimal retail_price
    }
    INVENTORY {
        int inventory_id PK
        int product_id FK
        int store_id FK
        int quantity_on_hand
    }
    CATEGORY {
        int category_id PK
        string category_name
    }
    SUPPLIER {
        int supplier_id PK
        string supplier_name
    }
    PAYMENT_METHOD {
        int payment_method_id PK
        string method_name
    }
    VOUCHER {
        int voucher_id PK
        string voucher_code
        decimal discount_value
    }
    LOYALTY_POINT_HISTORY {
        int point_id PK
        int customer_id FK
        int points_changed
    }
```

#### Hình 2.1: Sơ đồ quan hệ thực thể (ERD) 16 bảng nguồn cơ sở dữ liệu bán lẻ POS

1. **Phân hệ Cửa hàng & Nhân sự**: Quản lý chi nhánh (`Store`), hồ sơ nhân viên (`Employees`) và phiên giao dịch ca làm việc bàn giao tiền mặt (`CashierShift`).
2. **Phân hệ Sản phẩm & Tồn kho**: Quản lý ngành hàng (`Category`), nhà cung cấp (`Supplier`), thông tin sản phẩm (`Product`), đa mã vạch quét quang học (`ProductBarcode`), bảng giá theo vùng (`PriceBook`) và số lượng tồn quầy thực tế (`Inventory`).
3. **Phân hệ Khách hàng & Ưu đãi**: Quản lý hồ sơ thành viên (`Customers`), nhật ký biến động điểm tích lũy (`LoyaltyPointHistory`) và danh mục phiếu giảm giá (`Voucher`).
4. **Phân hệ Bán lẻ & Thanh toán**: Lưu trữ chứng từ hóa đơn gốc (`Orders`), chi tiết từng dòng mặt hàng bán ra (`OrderDetail`), danh mục phương thức thanh toán (`PaymentMethod`) và chi tiết phân rã phương thức thanh toán đa kênh (`OrderPayment`).

---

### 2.1.2. Nguồn chứng từ kho vận, TMĐT và Fintech

Cấu trúc đối tượng của ba nguồn dữ liệu phi quan hệ và bán cấu trúc được chuẩn hóa như sau:

```mermaid
classDiagram
    class GoodsReceiptNote {
        +string grn_code
        +date receipt_date
        +int supplier_id
        +int warehouse_id
        +int ordered_qty
        +int delivered_qty
        +int accepted_qty
        +int rejected_qty
        +decimal unit_cost
        +validate_balance() bool
    }

    class EcommerceEvent {
        +string order_event_id
        +timestamp event_timestamp
        +string session_id
        +string customer_phone
        +string shipping_address
        +ItemDetail[] items
        +string payment_channel
        +decimal order_total
    }

    class FintechSettlement {
        +string partner_trans_id
        +string pos_order_ref
        +decimal settlement_amount
        +decimal gateway_fee
        +timestamp partner_clearing_time
        +string clearing_status
    }

    class ItemDetail {
        +int product_id
        +string item_name
        +int quantity
        +decimal unit_price
        +decimal discount_amount
    }

    EcommerceEvent *-- ItemDetail : "chua danh sach"
```

#### Hình 2.2: Cấu trúc dữ liệu các nguồn chứng từ kho vận, TMĐT và Fintech

Để phục vụ công tác xây dựng hồ dữ liệu bán lẻ tập trung, hệ thống TC MART Data Lakehouse thực hiện thu thập và chuẩn hóa 4 nguồn dữ liệu bán cấu trúc và phi quan hệ từ các đối tác, nhà cung cấp và phân hệ nghiệp vụ vệ tinh:

1. **Hệ thống chứng từ Phiếu nhập kho (Goods Receipt Note - GRN - Tệp Excel .xlsx)**:
   Mỗi đợt nhà cung cấp vận chuyển hàng hóa đến các tổng kho phân phối của chuỗi (như Tổng Kho Bình Dương, Kho Phân Phối Củ Chi), bộ phận thủ kho tiến hành nghiệm thu thực tế và kết xuất tệp sổ bảng tính Excel theo mẫu chuẩn `grn_supplier_YYYYMMDD_batchXX.xlsx`. Tệp bảng tính được thiết kế gồm hai trang tính (sheets) liên kết logic quan hệ 1 - N theo khóa tham chiếu `grn_number`:
   * **Trang tính `GRN_HEADER`**: Quản lý thông tin chứng từ chung của chuyến xe giao hàng, bao gồm: mã phiếu nhập kho (`grn_number`), số đơn đặt hàng tham chiếu (`po_reference_number`), mã và tên nhà cung cấp (`supplier_id`, `supplier_name`), mã và tên tổng kho tiếp nhận (`destination_warehouse_id`, `warehouse_name`), ngày giao nhận (`delivery_date`), thông tin tài xế (`driver_name`), biển số phương tiện vận tải (`license_plate`) và họ tên thủ kho trực tiếp ký nhận (`receiving_staff`).
   * **Trang tính `GRN_DETAILS`**: Quản lý chi tiết từng dòng mặt hàng giao nhận trong phiếu, bao gồm: mã phiếu (`grn_number`), số thứ tự dòng (`line_no`), mã SKU (`sku`), tên mặt hàng (`product_name`), số lượng đặt mua trên hợp đồng (`ordered_qty`), số lượng thực tế nhà xe giao đến cửa kho (`delivered_qty`), số lượng kiểm định đạt chuẩn nhập kho (`accepted_qty`), số lượng hàng hóa bị từ chối trả về (`rejected_qty`), đơn giá vốn nhập kho (`unit_cost`) và nguyên nhân từ chối nghiệm thu (`rejection_reason` như hàng móp méo, dập nát, hỏng mốc hoặc hết hạn sử dụng).
   
   Quy tắc cân đối số học bắt buộc được kiểm soát tại cửa kho:
   $$\text{delivered\_qty} = \text{accepted\_qty} + \text{rejected\_qty}$$

#### Bảng 2.1: Cấu trúc dữ liệu mẫu trang tính GRN_HEADER (Tệp Excel grn_supplier_20261018_batch01.xlsx)
| grn_number | po_reference_number | supplier_id | supplier_name | destination_warehouse_id | warehouse_name | delivery_date | driver_name | license_plate | receiving_staff |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GRN-20261018-0001` | `PO-20261018-0001` | 6 | Công ty TNHH Nông sản Sạch Đà Lạt Farm | 2 | Tổng Kho Phân Phối Miền Nam (Bình Dương) | 2026-10-18 | Nguyễn Văn Hùng | `32C-851.99` | Vũ Văn Cường (Thủ kho C) |
| `GRN-20261018-0002` | `PO-20261018-0002` | 2 | Tập đoàn Masan Consumer | 2 | Tổng Kho Phân Phối Miền Nam (Bình Dương) | 2026-10-18 | Phạm Văn Bình | `58C-238.50` | Vũ Văn Cường (Thủ kho C) |

#### Bảng 2.2: Cấu trúc dữ liệu mẫu trang tính GRN_DETAILS (Tệp Excel grn_supplier_20261018_batch01.xlsx)
| grn_number | line_no | sku | product_name | ordered_qty | delivered_qty | accepted_qty | rejected_qty | unit_cost | rejection_reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GRN-20261018-0001` | 1 | `SKU_PORK_01` | Thịt nạc vai heo CP khay 500g | 720 | 708 | 638 | 70 | 65,000 | HỎNG MỐC / HẾT HẠN |
| `GRN-20261018-0001` | 2 | `SKU_EGG_01` | Trứng gà tươi Ba Huân vỉ 10 | 860 | 860 | 860 | 0 | 26,000 | *(Đạt chuẩn 100%)* |
| `GRN-20261018-0001` | 3 | `SKU_BEEF_01` | Thịt ba chỉ bò Úc Pacow 500g | 835 | 825 | 825 | 0 | 310,000 | *(Đạt chuẩn 100%)* |

2. **Biên bản kiểm kê kho định kỳ (Warehouse Inventory Audit - Tệp CSV)**:
   Nhằm phục vụ công tác giám sát hao hụt và ngăn ngừa thất thoát tài sản, định kỳ hàng tuần/tháng, tổ kiểm kê độc lập tiến hành đếm kiểm thực tế tại các tổng kho và xuất tệp `warehouse_audit_YYYYMMDD.csv`. Dữ liệu ghi nhận chi tiết: mã biên bản (`audit_id`), mã kho (`warehouse_id`), ngày kiểm kê (`audit_date`), mã SKU (`sku`), tên sản phẩm (`product_name`), số lượng tồn sổ sách trên phần mềm (`system_qty`), số lượng kiểm đếm thực tế ngoài kệ (`physical_counted_qty`), độ lệch chênh lệch kiểm toán (`variance_qty`) và giải trình nguyên nhân (`variance_reason`).
   Công thức xác định chênh lệch kiểm kê:
   $$\text{variance\_qty} = \text{physical\_counted\_qty} - \text{system\_qty}$$

#### Bảng 2.3: Cấu trúc dữ liệu mẫu biên bản kiểm kê kho định kỳ (Tệp warehouse_audit_20261018.csv)
| audit_id | warehouse_id | audit_date | sku | product_name | system_qty | physical_counted_qty | variance_qty | variance_reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `AUD-20261018-0001` | 2 | 2026-10-18 | `SKU_YOGURT_01` | Sữa chua ăn Vinamilk lốc 4 hộp | 1,159 | 1,159 | 0 | KHỚP CHUẨN 100% |
| `AUD-20261018-0002` | 2 | 2026-10-18 | `SKU_YOGURT_01` | Sữa chua ăn Vinamilk lốc 4 hộp | 785 | 775 | -10 | HAO HỤT TỰ NHIÊN |
| `AUD-20261018-0003` | 3 | 2026-10-18 | `SKU_RICE_01` | Gạo Ông Cua ST25 túi 5kg | 505 | 505 | 0 | KHỚP CHUẨN 100% |

3. **Tệp sao kê giao dịch cổng thanh toán Fintech (Fintech Settlement - Tệp CSV)**:
   Để phục vụ đối soát chéo độc lập với giao dịch thu ngân tại quầy, định kỳ vào 02:00 sáng mỗi ngày, các đối tác ví điện tử và cổng thanh toán (VNPay, MoMo) gửi tệp sao kê điện tử `settlement_YYYYMMDD_vnpay.csv` / `settlement_YYYYMMDD_momo.csv` qua giao thức sFTP an toàn. Tệp chứa các trường dữ liệu kiểm toán tài chính gồm: mã giao dịch đối tác (`partner_transaction_id`), mã định danh đối tác (`partner_code`), mã đơn hàng POS tham chiếu (`pos_reference_id`), mã thiết bị thanh toán quầy (`terminal_id`), thời gian ghi nhận giao dịch tại cổng (`transaction_time`), số tiền khách thanh toán (`gross_amount`), tỷ lệ phí chiết khấu cổng thanh toán (`fee_rate`), số tiền phí hoa hồng đối tác thu (`fee_amount`), số tiền thực nhận chuyển về tài khoản TC MART (`net_amount`), trạng thái khớp lệnh thanh toán (`status`) và mã băm MD5 kiểm tra tính toàn vẹn chứng từ (`checksum`).
   Công thức quyết toán dòng tiền:
   $$\text{net\_amount} = \text{gross\_amount} - \text{fee\_amount} = \text{gross\_amount} \times (1 - \text{fee\_rate})$$

#### Bảng 2.4: Cấu trúc dữ liệu mẫu sao kê giao dịch cổng thanh toán Fintech (Tệp settlement_20261018_vnpay.csv)
| partner_transaction_id | partner_code | pos_reference_id | terminal_id | transaction_time | gross_amount | fee_rate | fee_amount | net_amount | status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `VNP20261018001025` | VNPAY | `TXN-1025` | `TERM_POS_005_02` | 2026-10-18 16:35:30 | 950,000 | 0.0110 | 10,450 | 939,550 | SUCCESS |
| `VNP20261018001018` | VNPAY | `TXN-1018` | `TERM_POS_003_02` | 2026-10-18 11:28:58 | 950,000 | 0.0110 | 10,450 | 939,550 | SUCCESS |
| `VNP20261018001004` | VNPAY | `TXN-1004` | `TERM_POS_009_02` | 2026-10-18 18:37:26 | 1,390,000 | 0.0110 | 15,290 | 1,374,710 | SUCCESS |

4. **Nguồn sự kiện thương mại điện tử TMĐT (E-commerce Events - Tệp JSON Lines)**:
   Hệ thống ứng dụng di động TC MART App và Website bán hàng trực tuyến đẩy các luồng sự kiện hành vi và đơn hàng online theo định dạng bán cấu trúc JSON Lines (`app_events_YYYYMMDD_batch01.jsonl`). Mỗi dòng là một đối tượng JSON độc lập, trong đó các sự kiện `ORDER_PLACED` chứa mảng lồng nhau phức tạp (`items`) yêu cầu đường ống PySpark phải bóc tách (flatten) trước khi nạp vào Silver Zone. Bản ghi mẫu tiêu biểu:
```json
{
  "event_id": "EVT_20261018_0000001",
  "user_id": "USR_00101",
  "customer_phone": "0910000101",
  "event_type": "ORDER_PLACED",
  "event_timestamp": "2026-10-18T17:23:51Z",
  "channel": "MOBILE_APP",
  "device_info": {"os": "Android", "device_model": "Samsung Galaxy S24 Ultra"},
  "order_payload": {
    "online_order_code": "ONL-20261018-00001",
    "delivery_address": "Số 53 Đường Hồng Bàng, Hải Phòng",
    "payment_method": "COD_CASH_ON_DELIVERY",
    "total_amount": 1381000.0,
    "items": [
      {"line_no": 1, "sku": "SKU_EGG_01", "product_name": "Trứng gà tươi Ba Huân vỉ 10", "quantity": 3, "unit_price": 32000.0},
      {"line_no": 2, "sku": "SKU_BEEF_01", "product_name": "Thịt ba chỉ bò Úc Pacow 500g", "quantity": 2, "unit_price": 380000.0}
    ]
  }
}
```

---

## 2.2. Đặc tả bài toán nghiệp vụ

Trên cơ sở các nguồn dữ liệu đã khảo sát, mục này phân tích chi tiết yêu cầu chức năng, mô hình tác nhân và phân quyền, sơ đồ phân cấp chức năng (BFD), kịch bản Use Case và 4 bài toán nghiệp vụ trọng tâm cần giải quyết trên nền tảng Data Lakehouse: quản lý doanh thu thanh toán đa phương thức chia tách (Split-tender), kiểm toán chênh lệch tiền mặt ca thu ngân và giám sát tỷ giá, quản trị tồn kho và SLA giao nhận nhà cung cấp, cùng quy trình đối soát chéo liên nguồn giữa POS và cổng thanh toán Fintech.

### 2.2.1. Khảo sát hiện trạng và định hướng giải pháp

#### a) Hiện trạng vận hành và các nút thắt bài toán
Tại chuỗi siêu thị bán lẻ hiện đại TC MART, dữ liệu tác nghiệp phát sinh liên tục từ nhiều kênh phân tán: hệ thống máy tính tiền và bán lẻ tại điểm bán (POS), chứng từ nghiệm thu kho vận và chuỗi cung ứng, ứng dụng thương mại điện tử trực tuyến, tệp sao kê giao dịch từ các đối tác cổng thanh toán số (VNPay, MoMo) cùng tỷ giá ngoại tệ từ các tổ chức tài chính. Khảo sát thực tế quá trình vận hành chỉ ra bốn nút thắt nghiệp vụ và kỹ thuật lớn:
* **Dữ liệu phân mảnh và thiếu đồng bộ (Data Silos)**: Các nguồn dữ liệu được lưu trữ phân tán trên các nền tảng công nghệ không đồng nhất (cơ sở dữ liệu quan hệ RDBMS, tệp sổ bảng tính Excel/CSV, luồng sự kiện JSON Lines bán cấu trúc), thiếu cơ chế tích hợp tập trung và đồng bộ tự động, gây cản trở nghiêm trọng đến công tác phân tích kinh doanh đa kênh.
* **Thất thoát dòng tiền và khó khăn trong kiểm toán ca thu ngân**: Hoạt động thanh toán tại quầy diễn ra với lưu lượng lớn và chấp nhận đồng thời nhiều hình thức chi trả kết hợp (tiền mặt, thẻ ngân hàng, ví điện tử, điểm thưởng). Việc kiểm đếm thủ công cuối ca làm việc thường xuyên phát sinh chênh lệch tiền mặt thực tế so với sổ sách hệ thống mà không có công cụ tự động đối chiếu, gây thất thoát tài chính và khó khăn trong việc quy trách nhiệm vật chất.
* **Đơn hàng treo và sai lệch đối soát cổng thanh toán**: Do sự cố gián đoạn đường truyền mạng hoặc độ trễ phản hồi giữa máy bán hàng POS và cổng thanh toán của đối tác trung gian, hệ thống thường xuyên đối mặt với các tình huống giao dịch treo (tài khoản khách hàng đã bị trừ tiền nhưng điểm bán chưa in hóa đơn) hoặc giao dịch xuất khống (hóa đơn hoàn tất nhưng tiền chưa thực chuyển về tài khoản doanh nghiệp), đòi hỏi thời gian đối soát thủ công kéo dài.
* **Kiểm soát chất lượng dữ liệu thiếu kiểm soát (Data Quality Blindspots)**: Trong môi trường bán lẻ tốc độ cao, các lỗi dữ liệu phát sinh thường xuyên (quét sai mã vạch, đơn giá hoặc số lượng âm phi lý, thiếu thông tin khóa ngoại tham chiếu). Các giải pháp truyền thống hoặc dừng toàn bộ tiến trình xử lý gây ách tắc báo cáo, hoặc âm thầm bỏ qua bản ghi lỗi dẫn đến việc đưa dữ liệu sai lệch vào hệ thống báo cáo phân tích phục vụ ban lãnh đạo.

#### b) Định hướng giải pháp của hệ thống
Để tháo gỡ toàn diện bốn nút thắt nêu trên, hệ sinh thái **TC MART Data Lakehouse** được định hướng triển khai các nhóm giải pháp tương ứng theo nguyên tắc đồng bộ một - một:
* **Hợp nhất dữ liệu đa kênh trên nền tảng Data Lakehouse tập trung**: Xây dựng nền tảng Data Lakehouse theo kiến trúc phân tầng Medallion (Bronze – Silver – Gold) nhằm thay thế hoàn toàn các silo phân tán; cho phép tích hợp tập trung, chuẩn hóa và lưu trữ toàn vẹn mọi luồng dữ liệu không đồng nhất từ các điểm bán lẻ vật lý, thương mại điện tử, kho vận và đối tác tài chính trong cùng một hạ tầng thống nhất.
* **Tự động hóa kiểm toán ca thu ngân và kiểm soát chênh lệch két tiền mặt**: Thiết lập quy trình tự động tính toán số tiền mặt lý thuyết dựa trên toàn bộ chứng từ thanh toán phát sinh trong phiên giao dịch, đối chiếu trực tiếp với số tiền kiểm đếm thực tế của nhân viên thu ngân khi bàn giao ca; tự động phân loại mức độ rủi ro thất thoát và kích hoạt cảnh báo các sai lệch tiền mặt bất thường hoặc thao túng tỷ giá ngoại tệ.
* **Tự động hóa đối soát chéo liên nguồn giữa hệ thống bán lẻ và cổng thanh toán số**: Thiết lập cơ chế khớp nối đa chiều độc lập giữa dữ liệu thanh toán nội bộ của chuỗi và tệp sao kê quyết toán từ các tổ chức trung gian thanh toán; tự động phát hiện, gắn nhãn phân loại và cảnh báo sớm các giao dịch treo, giao dịch xuất khống hoặc sai lệch giá trị thanh toán nhằm bảo toàn tuyệt đối dòng tiền của doanh nghiệp.
* **Thiết lập cơ chế kiểm soát chất lượng dữ liệu nhiều tầng và quy trình xử lý ngoại lệ có kiểm soát**: Tích hợp các cổng kiểm tra chất lượng dữ liệu tự động tại từng chặng xử lý để phát hiện sớm các vi phạm nghiệp vụ; áp dụng giải pháp phân luồng bản ghi lỗi vào vùng cách ly (Quarantine Zone) có bảo toàn dấu vết kiểm toán, kết hợp quy trình tương tác chuyên trách cho chuyên viên quản trị dữ liệu (Data Steward) để rà soát, hiệu chỉnh hoặc phê duyệt ngoại lệ hợp lệ một cách minh bạch mà không làm gián đoạn đường ống vận hành chung.

---

### 2.2.2. Tác nhân và mô hình phân quyền theo vai trò (RBAC)

Hệ thống phục vụ bốn vai trò người dùng (Actors) cùng một tác nhân hệ thống tự động:

1. **Kỹ sư dữ liệu (Data Engineer)**: Chịu trách nhiệm thiết lập hạ tầng, cấu hình tham số cụm tính toán Spark, định nghĩa lịch trình và cơ chế khóa tiến trình (`pipeline_lock`) trên Apache Airflow, giám sát tài nguyên Docker container và triển khai các tệp DDL tại tầng Gold (ClickHouse).
2. **Chuyên viên quản trị dữ liệu (Data Steward)**: Trực tiếp tương tác với cổng web Java Spring Boot, theo dõi các bản ghi vi phạm chất lượng dữ liệu tại vùng Quarantine, thực hiện rà soát căn cứ, chỉnh sửa thông tin, phê duyệt cho phép bỏ qua rule cảnh báo (`Ignore Rule`) hoặc đánh dấu hủy bỏ bản ghi rác.
3. **Quản lý cửa hàng và Kế toán kiểm toán (Store Manager / Auditor)**: Theo dõi báo cáo kiểm toán chênh lệch tiền mặt ca thu ngân (Cash Variance), đối soát công nợ nhà cung cấp theo chỉ số SLA giao hàng tại kho, và kiểm tra các giao dịch bất thường về tỷ giá quy đổi ngoại tệ.
4. **Nhà phân tích kinh doanh và Ban lãnh đạo (Business Analyst / Executive)**: Khai thác các bảng thông tin phân tích trực quan (Dashboards) trên Apache Superset, theo dõi các chỉ số KPI: doanh thu trên mỗi mét vuông sàn bán lẻ, tốc độ luân chuyển hàng tồn kho, tỷ lệ hao hụt và phân khúc chân dung khách hàng 360 độ.
5. **Tác nhân tự động hóa (System Orchestrator - Apache Airflow & Soda Core)**: Tác nhân nền tảng tự động kích hoạt các đường ống dữ liệu, trích xuất dữ liệu thô, thực thi bộ kiểm tra chất lượng dữ liệu và kích hoạt cơ chế Staging Table Swap sang ClickHouse.

```mermaid
flowchart TD
    subgraph Actors ["CÁC VAI TRÒ NGƯỜI DÙNG (ACTORS)"]
        DE["Kỹ sư dữ liệu (Data Engineer)"]
        DS["Chuyên viên quản trị dữ liệu (Data Steward)"]
        AUD["Quản lý & Kế toán kiểm toán (Auditor)"]
        BA["Nhà phân tích kinh doanh (Business Analyst)"]
    end

    subgraph Layer1 ["TẦNG 1: XÁC THỰC DANH TÍNH (AUTHENTICATION)"]
        AUTH["Xác thực tập trung qua JWT / Token phiên làm việc\nKiểm tra trạng thái tài khoản đang hoạt động"]
    end

    subgraph Layer2 ["TẦNG 2: PHÂN ĐỊNH PHẠM VI DỮ LIỆU (DATA SCOPE)"]
        SCOPE["Phân định chi nhánh cửa hàng (Store Scope)\nPhân định vùng dữ liệu (Bronze / Silver / Gold / Quarantine)"]
    end

    subgraph Layer3 ["TẦNG 3: KIỂM SOÁT VAI TRÒ CHỨC NĂNG (RBAC PRIVILEGES)"]
        R_DE["Data Engineer:\n- Toàn quyền DDL / DML hạ tầng\n- Quản trị DAGs Airflow & Pipeline Lock"]
        R_DS["Data Steward:\n- Tra cứu bản ghi lỗi tại Quarantine\n- Sửa dữ liệu & Duyệt gán cờ Ignore Rule"]
        R_AUD["Auditor / Manager:\n- Kiểm toán lệch két tiền mặt ca thu ngân\n- Đối soát giao dịch ví điện tử & SLA kho"]
        R_BA["Business Analyst:\n- Truy vấn dữ liệu tầng Gold (ClickHouse)\n- Khai thác Dashboards trên Apache Superset"]
    end

    subgraph Layer4 ["TẦNG 4: RÀNG BUỘC TOÀN VẸN TRẠNG THÁI (STATE INTEGRITY)"]
        STATE["Chỉ cho phép hiệu chỉnh/phê duyệt khi bản ghi ở trạng thái PENDING\nBảo toàn dấu vết lịch sử kiểm toán vĩnh viễn (Audit Trail)"]
    end

    Actors --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
```

#### Hình 2.3: Sơ đồ kiểm soát phân quyền hệ thống 4 tầng

---

### 2.2.3. Sơ đồ phân cấp chức năng (BFD - Business Function Diagram)

Toàn bộ hệ thống TC MART Data Lakehouse được phân rã thành năm khối chức năng nghiệp vụ trọng tâm:

```mermaid
graph TD
    ROOT["HỆ THỐNG TC MART DATA LAKEHOUSE"]

    F1["1. Thu Thập & Ingestion Đa Nguồn"]
    F2["2. Xử Lý & Làm Sạch (Silver Zone)"]
    F3["3. Quản Trị Chất Lượng & Cách Ly Lỗi"]
    F4["4. Kho Dữ Liệu Phân Tích (Gold Zone)"]
    F5["5. Điều Phối & Phục Vụ Phân Tích"]

    ROOT --> F1
    ROOT --> F2
    ROOT --> F3
    ROOT --> F4
    ROOT --> F5

    F1 --> F11["1.1 Trích xuất POS 16 bảng (Full/CDC)"]
    F1 --> F12["1.2 Thu thập chứng từ kho GRN (Excel/CSV)"]
    F1 --> F13["1.3 Nhận luồng sự kiện TMĐT (JSONL)"]
    F1 --> F14["1.4 Thu thập sao kê đối soát Fintech"]
    F1 --> F15["1.5 Gọi REST API tỷ giá & thời tiết"]

    F2 --> F21["2.1 Khử trùng lặp & ép kiểu lược đồ"]
    F2 --> F22["2.2 Chuẩn hóa số điện thoại & địa chỉ"]
    F2 --> F23["2.3 Giải nén JSON lồng đơn hàng online"]
    F2 --> F24["2.4 Đối soát chéo đơn hàng & cổng ví"]
    F2 --> F25["2.5 Tính toán SCD Type 2 bằng mã băm dòng"]

    F3 --> F31["3.1 Kiểm tra quy tắc Soda Core (DQ Gate)"]
    F3 --> F32["3.2 Phân luồng & gắn nhãn mã lỗi tự động"]
    F3 --> F33["3.3 Cổng tương tác Java Data Steward UI"]
    F3 --> F34["3.4 Phê duyệt & gán nhãn bỏ qua rule (Ignore)"]
    F3 --> F35["3.5 Tự động hết hạn (Expire) & hủy lỗi thời"]

    F4 --> F41["4.1 Quản trị 7 bảng chiều (Dims SCD2)"]
    F4 --> F42["4.2 Nạp 5 bảng sự kiện (Fact Tables)"]
    F4 --> F43["4.3 Xây dựng bảng Customer 360"]
    F4 --> F44["4.4 Cơ chế Staging Table Swap lũy đẳng"]

    F5 --> F51["5.1 Báo cáo doanh thu & hiệu suất sàn"]
    F5 --> F52["5.2 Kiểm toán chênh lệch két ca thu ngân"]
    F5 --> F53["5.3 Đối soát chéo đơn hàng POS vs Fintech"]
    F5 --> F54["5.4 Giám sát tỷ lệ giao hàng SLA kho"]
```

#### Hình 2.4: Sơ đồ phân cấp chức năng (BFD) của hệ thống TC MART Data Lakehouse

---

### 2.2.4. Sơ đồ Use Case tổng quát và các sơ đồ phân hệ chi tiết

#### a) Sơ đồ Use Case tổng quát

```mermaid
flowchart LR
    subgraph SystemBoundary ["HỆ THỐNG TC MART DATA LAKEHOUSE"]
        UC_PIPE(["Quản lý & Giám sát Pipelines"])
        UC_RUN(["Kích hoạt luồng nạp hàng ngày"])
        UC_DQ(["Tra cứu & Xử lý bản ghi cách ly"])
        UC_IGNORE(["Phê duyệt & Bỏ qua rule vi phạm"])
        UC_CASH(["Kiểm toán chênh lệch két tiền mặt"])
        UC_RECON(["Đối soát chéo POS và Fintech"])
        UC_SLA(["Đánh giá chỉ số SLA kho vận"])
        UC_BI(["Khai thác Dashboard chỉ số kinh doanh"])
        UC_C360(["Truy vấn hợp nhất Customer 360"])
    end

    DE["Data Engineer"] --- UC_PIPE
    SYS["Airflow Scheduler"] --- UC_RUN
    DS["Data Steward"] --- UC_DQ
    DS --- UC_IGNORE
    AUD["Auditor / Manager"] --- UC_CASH
    AUD --- UC_RECON
    AUD --- UC_SLA
    BA["Business Analyst"] --- UC_BI
    BA --- UC_C360

    style SystemBoundary fill:#FFFFFF,stroke:#1B365D,stroke-width:2px
```

#### Hình 2.5: Sơ đồ Use Case tổng quát của hệ thống

---

#### b) Sơ đồ Use Case chi tiết: Phân hệ Ingestion & Vận hành dữ liệu

```mermaid
flowchart LR
    subgraph IngestionBoundary ["PHÂN HỆ INGESTION & VẬN HÀNH DỮ LIỆU"]
        UC101(["Trích xuất SQL Server POS (16 bảng)"])
        UC102(["Thu thập chứng từ GRN kho vận"])
        UC103(["Ingest sự kiện TMĐT JSONL"])
        UC104(["Kéo sao kê đối soát Fintech"])
        UC105(["Gọi REST API tỷ giá ngoại tệ"])
        UC106(["Kiểm tra Checksum tệp nguồn"])
        UC107(["Ghi nhận Raw Parquet vào MinIO"])
        
        UC101 -.->|include| UC107
        UC102 -.->|include| UC106
        UC102 -.->|include| UC107
        UC103 -.->|include| UC107
        UC104 -.->|include| UC107
        UC105 -.->|include| UC107
    end

    SYS["Airflow Scheduler"] --- UC101
    SYS --- UC102
    SYS --- UC103
    SYS --- UC104
    SYS --- UC105
    DE["Data Engineer"] --- UC106

    style IngestionBoundary fill:#FFFFFF,stroke:#1B365D,stroke-width:2px
```

#### Hình 2.6: Sơ đồ Use Case chi tiết: Phân hệ Ingestion & Vận hành dữ liệu

---

#### c) Sơ đồ Use Case chi tiết: Phân hệ Quản trị chất lượng & Cách ly lỗi (Data Steward)

```mermaid
flowchart LR
    subgraph DQBoundary ["PHÂN HỆ QUẢN TRỊ CHẤT LƯỢNG & VÙNG CÁCH LY"]
        UC201(["Quét quy tắc Soda Core DQ"])
        UC202(["Bóc tách bản ghi vi phạm sang Quarantine"])
        UC203(["Tra cứu & lọc bản ghi theo mã lỗi"])
        UC204(["Chỉnh sửa dữ liệu trực tiếp trên UI"])
        UC205(["Phê duyệt & Gán nhãn Ignore Rule"])
        UC206(["Từ chối & Đánh dấu bản ghi rác"])
        UC207(["Tự động chuyển OUTDATED khi có bản ghi mới"])
        UC208(["Tự động chuyển EXPIRED sau 30 ngày"])
        UC209(["Đẩy lại bản ghi vào hàng đợi nạp lại"])

        UC201 -.->|extend| UC202
        UC204 -.->|include| UC205
        UC205 -.->|include| UC209
    end

    SPARK["PySpark DQ Engine"] --- UC201
    SPARK --- UC207
    SPARK --- UC208
    DS["Data Steward"] --- UC203
    DS --- UC204
    DS --- UC205
    DS --- UC206

    style DQBoundary fill:#FFFFFF,stroke:#1B365D,stroke-width:2px
```

#### Hình 2.7: Sơ đồ Use Case chi tiết: Phân hệ Quản trị chất lượng & Cách ly lỗi

---

### 2.2.5. Các đặc tả Use Case nghiệp vụ trọng tâm

Nhằm làm rõ quy trình tương tác và xử lý dữ liệu, hệ thống đặc tả chi tiết bốn use case kỹ thuật tiêu biểu:

#### Bảng 2.5: Đặc tả use case UC01 – Trích xuất và nạp dữ liệu tăng trưởng hàng ngày
| Thuộc tính | Nội dung đặc tả |
| :--- | :--- |
| **Mã Use Case** | **UC01** |
| **Tên Use Case** | Trích xuất và nạp dữ liệu tăng trưởng hàng ngày (Daily Incremental Pipeline) |
| **Tác nhân** | Tác nhân hệ thống (Apache Airflow Scheduler), Kỹ sư dữ liệu (giám sát) |
| **Mô tả** | Tự động hóa việc trích xuất các giao dịch mới phát sinh trong ngày từ SQL Server POS, chuyển đổi tại Silver và nạp vào ClickHouse Gold. |
| **Tiền điều kiện** | Dịch vụ SQL Server, MinIO, ClickHouse và Airflow đang ở trạng thái hoạt động; khóa `pipeline_lock` khả dụng. |
| **Luồng sự kiện chính** | **Bước 1**: Airflow Scheduler kích hoạt tác vụ theo lịch định kỳ hàng ngày vào lúc 01:00 sáng. |
| | **Bước 2**: Hệ thống kiểm tra và chiếm dụng khóa tiến trình độc quyền `/tmp/tcmart_pos_pipeline.lock`. |
| | **Bước 3**: Trích xuất các bản ghi thay đổi (CDC) theo ngày `run_date` và ghi vào Bronze Zone dạng Parquet. |
| | **Bước 4**: PySpark đọc dữ liệu Bronze, thực hiện làm sạch và chạy các quy tắc Soda Core DQ. |
| | **Bước 5**: Các bản ghi lỗi được phân luồng sang Quarantine Store; các bản ghi đạt chuẩn được nạp vào Silver. |
| | **Bước 6**: Xử lý cập nhật biến động SCD Type 2 cho các Dimensions và nạp Fact Sales vào bảng tạm Staging. |
| | **Bước 7**: Thực thi hoán đổi bảng tạm (Table Swap) sang bảng Gold chính thức trên ClickHouse. |
| | **Bước 8**: Giải phóng `pipeline_lock`, ghi nhận nhật ký hoàn thành và gửi callback thông báo. |
| **Luồng thay thế** | **Trường hợp 2a**: Khóa `pipeline_lock` đang bị chiếm bởi một tiến trình khác: Hệ thống từ chối chạy đan xen, Airflow đưa tác vụ vào hàng đợi thử lại sau 5 phút. |
| | **Trường hợp 4a**: Tệp nguồn bị hỏng cấu trúc (Corrupted Parquet): Hệ thống cảnh báo, ghi log lỗi và dừng tác vụ nạp. |
| **Hậu điều kiện** | Dữ liệu giao dịch ngày mới được cập nhật an toàn vào tầng Gold; không có hiện tượng trùng lặp dữ liệu (Idempotent). |

---

#### Bảng 2.6: Đặc tả use case UC02 – Đối soát chênh lệch ca thu ngân (Cash Variance Audit)
| Thuộc tính | Nội dung đặc tả |
| :--- | :--- |
| **Mã Use Case** | **UC02** |
| **Tên Use Case** | Kiểm toán chênh lệch tiền mặt ca thu ngân (Cashier Shift Variance Audit) |
| **Tác nhân** | Quản lý cửa hàng, Kế toán kiểm toán (Auditor) |
| **Mô tả** | Tự động tính toán số tiền mặt lý thuyết theo hệ thống, đối chiếu với số tiền mặt kiểm đếm thực tế của nhân viên thu ngân và gắn nhãn mức độ rủi ro thất thoát. |
| **Tiền điều kiện** | Ca thu ngân đã thực hiện đóng ca và nhập số tiền mặt kiểm đếm cuối ca vào cơ sở dữ liệu nguồn. |
| **Luồng sự kiện chính** | **Bước 1**: Tiến trình kiểm toán PySpark quét bảng `CashierShift` và bảng chi tiết thanh toán `OrderPayment`. |
| | **Bước 2**: Tính tổng tiền mặt thu vào: $Total\_Cash\_In = \sum (	ext{Thanh toán tiền mặt trong ca})$. |
| | **Bước 3**: Tính tổng tiền hoàn trả khách: $Total\_Cash\_Refund = \sum (	ext{Hoàn tiền mặt trong ca})$. |
| | **Bước 4**: Xác định tiền mặt hệ thống: $System\_Cash = Cash\_Opening + Total\_Cash\_In - Total\_Cash\_Refund$. |
| | **Bước 5**: Tính toán chênh lệch kiểm toán: $Variance = Actual\_Cash\_Closing - System\_Cash$. |
| | **Bước 6**: Gắn cờ phân loại: Cân đối ($Variance = 0$); Thừa tiền mặt ($Variance > 0$); Thất thoát tiền mặt ($Variance < 0$). |
| | **Bước 7**: Ghi nhận kết quả vào bảng sự kiện `FACT_CASHIER_SHIFT` phục vụ hiển thị trên Superset. |
| **Luồng thay thế** | **Trường hợp 5a**: Mức độ thiếu hụt vượt quá ngưỡng trọng yếu (> 500,000 VND): Hệ thống tự động kích hoạt cảnh báo bất thường và đẩy vào bảng theo dõi rủi ro kiểm toán nội bộ. |
| **Hậu điều kiện** | Mọi ca thu ngân đều được đối soát minh bạch; ban quản lý có đủ bằng chứng quy trách nhiệm vật chất. |

---

#### Bảng 2.7: Đặc tả use case UC03 – Xử lý và phê duyệt dữ liệu cách ly (Data Steward Remediation)
| Thuộc tính | Nội dung đặc tả |
| :--- | :--- |
| **Mã Use Case** | **UC03** |
| **Tên Use Case** | Phê duyệt và xử lý dữ liệu tại vùng cách ly (Quarantine Remediation) |
| **Tác nhân** | Chuyên viên quản trị dữ liệu (Data Steward) |
| **Mô tả** | Chuyên viên truy cập cổng Java Spring Boot để tra cứu bản ghi bị lỗi, xác minh nghiệp vụ, sửa lỗi hoặc gán cờ bỏ qua quy tắc kiểm tra để đưa bản ghi trở lại đường ống xử lý. |
| **Tiền điều kiện** | Bản ghi lỗi đang ở trạng thái `PENDING` trong kho lưu trữ `QuarantineStore`. |
| **Luồng sự kiện chính** | **Bước 1**: Chuyên viên đăng nhập vào ứng dụng web Data Steward UI (`http://localhost:8000`). |
| | **Bước 2**: Lọc danh sách bản ghi lỗi theo mã lỗi (ví dụ: `ERR_INVALID_RANGE`, `ERR_FX_ANOMALY`) hoặc theo ngày phát sinh. |
| | **Bước 3**: Chọn xem chi tiết một bản ghi: hệ thống hiển thị dữ liệu gốc, thông điệp lỗi và mã quy tắc bị vi phạm. |
| | **Bước 4**: Chuyên viên phân tích nghiệp vụ: nếu dữ liệu bị sai thì chỉnh sửa trực tiếp giá trị trên giao diện và bấm Cập nhật; nếu dữ liệu thực tế đúng thì bấm Duyệt và Bỏ qua quy tắc (`Ignore Rule`). |
| | **Bước 5**: Hệ thống cập nhật trạng thái bản ghi thành `APPROVED`, gắn danh sách quy tắc cần bỏ qua và đưa bản ghi vào hàng đợi tái xử lý. |
| | **Bước 6**: Ở chu kỳ ETL tiếp theo, PySpark đọc lại bản ghi đã duyệt, bỏ qua các quy tắc được miễn trừ và nạp vào Silver. |
| **Luồng thay thế** | **Trường hợp 4a**: Bản ghi là dữ liệu rác không thể khắc phục: Chuyên viên bấm Từ chối (`REJECTED`) kèm ghi chú lý do giải trình. |
| | **Trường hợp 4b**: Nguồn phát sinh bản ghi mới: Hệ thống tự động đánh dấu bản ghi cũ trong Quarantine là `OUTDATED`. |
| | **Trường hợp 4c**: Bản ghi tồn tại quá 30 ngày không ai xử lý: Hệ thống tự động chuyển sang trạng thái hết hạn `EXPIRED`. |
| **Hậu điều kiện** | Bản ghi lỗi được giải phóng khỏi vùng cách ly đúng quy trình; không để lọt dữ liệu bẩn vào kho dữ liệu Gold. |

---

#### Bảng 2.8: Đặc tả use case UC04 – Nạp bảng đa chiều Gold theo cơ chế Staging Swap
| Thuộc tính | Nội dung đặc tả |
| :--- | :--- |
| **Mã Use Case** | **UC04** |
| **Tên Use Case** | Nạp dữ liệu đa chiều Gold theo cơ chế Staging Table Swap |
| **Tác nhân** | Tác nhân hệ thống (Apache Spark & ClickHouse Driver) |
| **Mô tả** | Đảm bảo việc nạp dữ liệu vào các bảng Fact/Dimension của ClickHouse diễn ra an toàn, không làm gián đoạn các truy vấn báo cáo đang chạy và đảm bảo tính lũy đẳng (Idempotency). |
| **Tiền điều kiện** | Dữ liệu sạch tầng Silver đã sẵn sàng trên MinIO. |
| **Luồng sự kiện chính** | **Bước 1**: Tiến trình PySpark tạo một bảng tạm `staging_fact_sales` có cùng cấu trúc với bảng đích trên ClickHouse. |
| | **Bước 2**: Nạp toàn bộ dữ liệu đã được tính toán khóa thay thế (Surrogate Key) vào bảng tạm `staging_fact_sales`. |
| | **Bước 3**: Kiểm tra tính toàn vẹn số lượng dòng và tổng giá trị kiểm soát (Checksum / Row Count verification). |
| | **Bước 4**: Thực thi câu lệnh hoán đổi hoặc xóa phân vùng trùng lặp theo ngày: `ALTER TABLE fact_sales DROP PARTITION run_date`. |
| | **Bước 5**: Nạp dữ liệu từ bảng tạm sang bảng đích chính thức `fact_sales`. |
| | **Bước 6**: Xóa bỏ bảng tạm sau khi hoàn tất. |
| **Luồng thay thế** | **Trường hợp 3a**: Dữ liệu trên bảng tạm không khớp tổng dòng kiểm soát: Hệ thống rollback, hủy bảng tạm và giữ nguyên bảng đích cũ. |
| **Hậu điều kiện** | Bảng Gold luôn ở trạng thái nhất quán; người dùng dashboard Superset không bao giờ nhìn thấy dữ liệu dở dang. |

---

### 2.2.6. Đặc tả 4 bài toán nghiệp vụ trọng tâm

1. **Hạch toán thanh toán đa phương thức chia tách (Split-tender)**:
   Phân rã một hóa đơn thành hai chiều phân tích: đo lường doanh thu thuần theo dòng sản phẩm (`OrderDetail`) và phân bổ chính xác nguồn tiền thu được theo từng kênh tài chính (`OrderPayment`). Trong thực tế bán lẻ tại TC MART, một đơn hàng giá trị cao có thể được khách hàng thanh toán kết hợp giữa Voucher giảm giá, tiền mặt và quét mã QR VNPay. Hệ thống xử lý dữ liệu phải bảo toàn tính cân đối tổng giá trị giữa hai chiều phân tích này.

2. **Kiểm toán chênh lệch két tiền mặt và gian lận tỷ giá**:
   * **Kiểm toán chênh lệch két thu ngân cuối ca (Cashier Shift Variance Audit)**: Vào cuối mỗi ca làm việc hoặc cuối ngày bán hàng, nhân viên thu ngân tại từng quầy (`register_code`) của siêu thị phải kiểm đếm tiền mặt thực tế tồn trong két (`closing_cash`). Hệ thống POS tính toán số tiền mặt kỳ vọng trên lý thuyết (`expected_cash`) dựa trên tiền đầu ca (`opening_cash`) cộng tổng thu tiền mặt và trừ tổng tiền hoàn lại trong ca:
     $$\text{expected\_cash} = \text{opening\_cash} + \sum \text{Cash\_In} - \sum \text{Cash\_Refund}$$
     Chênh lệch kiểm toán két tiền mặt được tính theo công thức:
     $$\text{cash\_difference} = \text{closing\_cash} - \text{expected\_cash}$$
     Khi $\text{cash\_difference} = 0$, két tiền hoàn toàn cân đối. Khi $\text{cash\_difference} < 0$, phát sinh thất thoát tiền mặt tại quầy cần quy trách nhiệm vật chất. Khi $\text{cash\_difference} > 0$, phát sinh thừa tiền mặt (thu nhầm hoặc quên thối tiền thừa cho khách). Dữ liệu này được kết xuất ra tệp Excel `POS_Shift_EndOfDay_Export.xlsx` và nạp vào hồ dữ liệu để giám sát gian lận.

#### Bảng 2.9: Cấu trúc dữ liệu mẫu kết xuất bàn giao ca thu ngân cuối ngày (Tệp Excel POS_Shift_EndOfDay_Export.xlsx)
| shift_date | store_code | register_code | cashier_name | opening_cash | closing_cash | expected_cash | cash_difference | status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `2026-09-10` | `ST-HCM-01` | `REG-01` | Trần Thị C | 1,000,000 | 15,500,000 | 15,500,000 | 0 | CLOSED |
| `2026-09-10` | `ST-HCM-01` | `REG-02` | Lê Văn D | 1,000,000 | 12,300,000 | 12,350,000 | -50,000 | CLOSED |
| `2026-09-10` | `ST-HN-02` | `REG-01` | Hoàng Minh T | 1,000,000 | 18,200,000 | 18,150,000 | +50,000 | CLOSED |

   * **Giám sát gian lận tỷ giá quy đổi ngoại tệ**: Đối với các giao dịch thanh toán bằng ngoại tệ (USD, EUR) tại các chi nhánh trung tâm thương mại phục vụ khách quốc tế, hệ thống so sánh tỷ giá thu ngân áp dụng tại quầy với tỷ giá ngân hàng trung ương công bố qua REST API trong ngày. Nếu tỷ giá áp dụng lệch quá ngưỡng dung sai cho phép ($> 2\%$), giao dịch bị gắn cờ cảnh báo `ERR_FX_ANOMALY` để kiểm toán nội bộ điều tra thao túng tỷ giá nhằm chiếm đoạt chênh lệch.

3. **Quản trị tồn kho, hao hụt và chỉ số SLA nhà cung cấp**:
   Đo lường tỷ lệ hoàn thành đơn đặt hàng, tỷ lệ nghiệm thu đạt chuẩn và tỷ lệ từ chối hàng lỗi của từng nhà cung cấp thông qua dữ liệu GRN; đồng thời theo dõi giá trị và số lượng hao hụt hàng hóa qua các kỳ kiểm kê định kỳ để đánh giá năng lực bảo quản và độ tin cậy của chuỗi cung ứng.

4. **Đối soát chênh lệch dòng tiền giữa POS và cổng thanh toán Fintech**:
   Thực hiện thuật toán đối soát tự động Full Outer Join giữa dữ liệu thanh toán ví điện tử tại quầy POS và dữ liệu sao kê đối tác Fintech đẩy về, nhằm phân loại 4 nhóm trạng thái:
   * **Khớp chuẩn (`RECON_MATCHED`)**: Trùng mã tham chiếu và số tiền thanh toán khớp 100%.
   * **Giao dịch treo phía Fintech (`ERR_UNMATCHED_FINTECH`)**: Ví đối tác đã trừ tiền khách hàng nhưng POS gặp sự cố mạng không in được hóa đơn.
   * **Giao dịch xuất khống phía POS (`ERR_UNMATCHED_POS`)**: Hóa đơn POS ghi nhận hoàn tất thanh toán ví điện tử nhưng sao kê đối tác không có tiền chuyển về tài khoản.
   * **Lệch giá trị thanh toán (`ERR_AMOUNT_MISMATCH`)**: Có bản ghi ở cả hai hệ thống nhưng số tiền thực trả bị sai lệch.

---

```mermaid
sequenceDiagram
    autonumber
    actor AuditService as PySpark Reconciliation Engine
    participant POS_Store as Silver POS OrderPayment
    participant Fintech_Store as Silver Fintech Settlement
    participant Gold_Fact as ClickHouse Fact Payment & Recon
    participant Alert as Notification & Audit Service

    AuditService->>POS_Store: Đọc danh sách giao dịch thanh toán ví theo ngày
    AuditService->>Fintech_Store: Đọc tệp sao kê từ đối tác (VNPay / MoMo) qua sFTP
    AuditService->>AuditService: Thực hiện Full Outer Join theo [pos_reference_id == partner_trans_id]

    alt Khớp mã và khớp đúng số tiền thanh toán
        AuditService->>Gold_Fact: Ghi nhận trạng thái RECON_MATCHED
    else Giao dịch treo (Fintech có tiền, POS không có đơn)
        AuditService->>Gold_Fact: Ghi nhận trạng thái ERR_UNMATCHED_FINTECH
        AuditService->>Alert: Phát cảnh báo đơn hàng treo cần hoàn tiền cho khách
    else Giao dịch xuất khống (POS có đơn, Fintech không có tiền)
        AuditService->>Gold_Fact: Ghi nhận trạng thái ERR_UNMATCHED_POS
        AuditService->>Alert: Phát cảnh báo nguy cơ thất thoát doanh thu tại quầy
    else Sai lệch giá trị thanh toán hoặc chênh lệch két (> 500,000 VND)
        AuditService->>Gold_Fact: Ghi nhận trạng thái ERR_AMOUNT_MISMATCH
        AuditService->>Alert: Gửi hồ sơ kế toán kiểm toán xử lý chênh lệch trọng yếu (> 500,000 VND)
    else Sai lệch tỷ giá quy đổi ngoại tệ (> 2%)
        AuditService->>Gold_Fact: Ghi nhận trạng thái ERR_FX_ANOMALY
        AuditService->>Alert: Kích hoạt cảnh báo thao túng tỷ giá (Độ lệch > 2%)
    end
```

#### Hình 2.8: Sơ đồ tuần tự quy trình đối soát chéo liên nguồn POS và Fintech

---

### 2.2.7. Yêu cầu phi chức năng

Hệ thống TC MART Data Lakehouse được thiết kế đáp ứng các tiêu chuẩn kỹ thuật nghiêm ngặt:
* **Tính lũy đẳng tuyệt đối (Idempotency)**: Mọi tác vụ xử lý khi được chạy lại nhiều lần với cùng một tập dữ liệu đầu vào (do sự cố mạng hoặc kích hoạt thủ công) bắt buộc phải cho ra cùng một kết quả duy nhất tại tầng Gold. Tuyệt đối không sinh ra bản ghi trùng lặp hoặc làm sai lệch số liệu doanh thu.
* **Tối ưu hóa ngân sách tài nguyên (Resource Constraint Tolerance)**: Toàn bộ hệ thống phải vận hành ổn định trên máy trạm cá nhân hoặc máy chủ ảo có dung lượng **RAM 16 GB**, trong đó hạn mức cấp phát cho Docker được kiểm soát nghiêm ngặt dưới ngưỡng **12 GB RAM**.
* **Bảo toàn dấu vết kiểm toán (Audit Trail)**: Dữ liệu thô tại Bronze Zone không bao giờ bị ghi đè hay xóa bỏ (Immutable Storage). Mọi bản ghi lỗi tại vùng Quarantine đều phải lưu vết thời điểm phát hiện, nguyên nhân vi phạm và định danh người phê duyệt.
* **Khả năng mở rộng (Scalability)**: Kiến trúc phân tầng Medallion cho phép thay thế MinIO bằng AWS S3 / Google Cloud Storage, hoặc thay thế Spark Standalone bằng cụm Dataproc / EMR phân tán trong tương lai mà không phải viết lại logic nghiệp vụ cốt lõi.

---

## 2.3. Thiết kế kiến trúc tổng thể, vùng cách ly lỗi và phân bổ tài nguyên Docker

Để đáp ứng các yêu cầu nghiệp vụ và kỹ thuật đặt ra, mục này thiết kế kiến trúc kỹ thuật tổng thể theo mô hình Medallion 3 tầng tích hợp Vùng cách ly lỗi (Quarantine Zone) có sự tham gia của ứng dụng Java Spring Boot Data Steward; thiết lập quy hoạch phân bổ hạn mức tài nguyên bộ nhớ tối ưu cho môi trường Docker; và đặc tả cơ chế khóa tiến trình lũy đẳng (Idempotent Pipeline Lock) bảo đảm an toàn dữ liệu.

### 2.3.1. Sơ đồ kiến trúc tổng thể hệ thống (Architecture Blueprint)

```mermaid
flowchart TD
    subgraph Sourcing ["1. TẦNG NGUỒN DỮ LIỆU (SOURCING LAYER)"]
        S1["SQL Server POS\n(16 Bảng 3NF)"]
        S2["Kho Vận GRN\n(Excel / CSV)"]
        S3["Fintech Settlement\n(VNPay / MoMo CSV)"]
        S4["E-commerce Events\n(JSON Lines)"]
        S5["External Rates\n(REST API)"]
    end

    subgraph BronzeZone ["2. TẦNG DỮ LIỆU THÔ (BRONZE ZONE - MinIO S3)"]
        BZ["MinIO S3 Compatible Object Storage\n- raw/pos/ (Parquet)\n- raw/procurement/ (Excel/CSV)\n- raw/ecommerce/ (JSONL)\n- raw/fintech/ (CSV)\n- raw/rates/ (JSON)"]
    end

    subgraph SilverZone ["3. TẦNG XỬ LÝ & LÀM SẠCH (SILVER ZONE - PySpark & Quarantine)"]
        direction TB
        SPARK["Động Cơ Điện Toán Phân Tán Apache Spark"]
        DQ{"Soda Core DQ Gate\n(Kiểm tra 6 nhóm lỗi)"}
        SILVER_STORE["Silver Tables (Parquet / Iceberg)\n- Dữ liệu sạch đã khử trùng lặp\n- Chuẩn hóa SĐT, JSON Flattening\n- Tính mã băm dòng SCD Type 2"]
        QS[("Quarantine Store (JSONL)\n- ERR_SCHEMA_INVALID\n- ERR_NULL_KEY\n- ERR_INVALID_RANGE\n- ERR_RECON_MISMATCH")]
        STEWARD["Java 17 Spring Boot\nData Steward Web UI"]

        SPARK --> DQ
        DQ -- "Hợp lệ" --> SILVER_STORE
        DQ -- "Vi phạm" --> QS
        QS <--> STEWARD
        STEWARD -- "Duyệt & Bỏ qua rule" --> SPARK
    end

    subgraph GoldZone ["4. TẦNG KHO DỮ LIỆU ĐA CHIỀU (GOLD ZONE - ClickHouse OLAP)"]
        CH["ClickHouse MergeTree OLAP Engine\n- 7 Dimension Tables (SCD Type 2)\n- 5 Fact Tables (Sales, Cashier, Inventory, Payment, Market)\n- Bảng hợp nhất Customer 360"]
    end

    subgraph ServingZone ["5. TẦNG ĐIỀU PHỐI & PHỤC VỤ (ORCHESTRATION & BI)"]
        AIRFLOW["Apache Airflow Orchestration\n(Lập lịch DAGs có Shared Pipeline Lock)"]
        SUPERSET["Apache Superset BI Platform\n(Dashboards: $/m2 sàn, Cash Variance, Top SP)"]
    end

    Sourcing -->|JDBC / Ingestion| BronzeZone
    BronzeZone -->|S3A Connector| SPARK
    SILVER_STORE -->|Staging Table Swap| CH
    CH -->|SQLAlchemy| SUPERSET
    AIRFLOW -.->|Điều phối luồng| BronzeZone
    AIRFLOW -.->|Kích hoạt Batch Job| SPARK
    AIRFLOW -.->|Trigger Swap & Publish| CH
```

#### Hình 2.9: Sơ đồ kiến trúc tổng thể hệ sinh thái đa nguồn TC MART Data Lakehouse

---

### 2.3.2. Thiết kế vùng cách ly dữ liệu lỗi (Quarantine Zone) & Vòng đời bản ghi

#### a) Danh mục quy tắc kiểm soát chất lượng dữ liệu
Khi dữ liệu được trích xuất từ Bronze, bộ lọc PySpark áp dụng bộ quy tắc Soda Core. Các bản ghi vi phạm được bóc tách kèm siêu dữ liệu và đưa vào vùng cách ly:

#### Bảng 2.10: Danh mục mã lỗi và chính sách xử lý tại vùng cách ly Quarantine Zone
| Mã lỗi chuẩn | Tên lỗi nghiệp vụ | Mô tả nguyên nhân vi phạm | Chính sách phân luồng và xử lý |
| :--- | :--- | :--- | :--- |
| `ERR_SCHEMA_INVALID` | Vi phạm lược đồ | Bản ghi thiếu các cột bắt buộc hoặc sai kiểu dữ liệu | Đẩy vào cách ly, kiểm tra tệp nguồn |
| `ERR_NULL_KEY` | Thiếu khóa định danh | Khóa nghiệp vụ (`order_id`, `product_id`) rỗng | Đẩy vào cách ly, chờ bổ sung định danh |
| `ERR_INVALID_RANGE` | Giá trị ngoài khoảng | Số lượng bán, đơn giá hoặc giá trị thanh toán mang số âm | Đẩy vào cách ly, chuyển kiểm toán xác minh |
| `ERR_FK_ORPHAN` | Khóa ngoại mồ côi | Khóa tham chiếu không tồn tại trong bảng danh mục cha | Đẩy vào cách ly, chờ nạp bổ sung danh mục |
| `ERR_RECON_MISMATCH` | Lệch tiền đối soát | Tiền hóa đơn POS lệch so với sao kê cổng ví điện tử | Đẩy vào cách ly, chờ biên bản đối soát |
| `ERR_FX_ANOMALY` | Lệch tỷ giá bất thường | Tỷ giá thu ngân áp dụng lệch $> 2\%$ so với ngân hàng | Đẩy vào cảnh báo gian lận kiểm toán |

#### b) Máy trạng thái vòng đời bản ghi cách ly (Quarantine Lifecycle State Machine)

```mermaid
stateDiagram-v2
    [*] --> PENDING: Phát hiện lỗi khi chạy DQ tầng Silver
    
    PENDING --> APPROVED: Data Steward duyệt trên UI (Gán cờ Ignore Rule)
    PENDING --> REJECTED: Data Steward từ chối (Dữ liệu rác không thể sửa)
    PENDING --> OUTDATED: Hệ thống phát hiện nguồn đã phát sinh bản ghi mới
    PENDING --> EXPIRED: Tồn tại quá thời hạn (30 ngày không ai xử lý)
    
    APPROVED --> RE_ENQUEUE: Đẩy vào hàng đợi nạp lại
    RE_ENQUEUE --> [*]: PySpark đọc lại, bỏ qua rule vi phạm và nạp vào Silver
    REJECTED --> [*]: Lưu trữ lịch sử kiểm toán vĩnh viễn
    OUTDATED --> [*]: Hủy bỏ không xử lý tiếp
    EXPIRED --> [*]: Chuyển vào kho lưu trữ nguội (Cold Archive)
```

#### Hình 2.10: Sơ đồ máy trạng thái vòng đời bản ghi cách ly lỗi (Quarantine State Machine)

---

### 2.3.3. Bảng phân bổ hạn mức tài nguyên bộ nhớ cho máy trạm 16GB RAM

#### Bảng 2.11: Bảng phân bổ hạn mức tài nguyên bộ nhớ Docker Containers
| Tên dịch vụ Docker | Vai trò chức năng trong kiến trúc | Hạn mức RAM tối đa (`mem_limit`) | Mức RAM cam kết (`mem_reservation`) | Ghi chú vận hành và tối ưu hóa |
| :--- | :--- | :--- | :--- | :--- |
| `mssql-source` | Cơ sở dữ liệu nguồn bán lẻ POS (16 bảng) | 1.5 GB | 1.0 GB | Cấu hình giới hạn bộ nhớ đệm Buffer Pool |
| `minio` | Kho lưu trữ thô và sạch đối tượng S3 | 512 MB | 256 MB | Lưu trữ dữ liệu dạng tệp nhị phân trên ổ đĩa |
| `clickhouse` | Cơ sở dữ liệu phân tích cột Gold Zone | 1.5 GB | 1.0 GB | Giới hạn bộ nhớ truy vấn và luồng xử lý nền |
| `airflow` | Bộ điều phối luồng dữ liệu & Spark Batch | 2.5 GB | 1.5 GB | Thực thi PySpark dưới dạng local process |
| `steward-app` | Cổng web Java Spring Boot quản trị dữ liệu | 512 MB | 256 MB | Tối ưu hóa bộ nhớ JVM (`-Xmx384m`) |
| `superset` | Nền tảng trực quan hóa báo cáo BI | 768 MB | 512 MB | Kết nối trực tiếp ClickHouse, tắt cache nặng |
| **Tổng cộng các dịch vụ** | **Toàn bộ hệ thống hoàn chỉnh** | **7.28 GB** | **4.52 GB** | **Nằm an toàn trong trần 12.0 GB RAM Docker** |

---

### 2.3.4. Thiết kế luồng xử lý dữ liệu và kịch bản tuần tự có khóa an toàn

```mermaid
sequenceDiagram
    autonumber
    actor Scheduler as Airflow Scheduler
    participant Lock as Shared Pipeline Lock
    participant Extractor as Extractor Job
    participant Bronze as MinIO Bronze Zone (Raw)
    participant Spark as Spark Cleansing Engine
    participant QStore as Quarantine Store
    participant Silver as MinIO Silver Zone (Clean)
    participant ClickHouse as ClickHouse Gold Layer

    Scheduler->>Lock: Yêu cầu chiếm dụng khóa độc quyền (/tmp/tcmart_pos_pipeline.lock)
    alt Khóa đang bị tiến trình khác chiếm dụng
        Lock-->>Scheduler: Ném ngoại lệ BlockingIOError
        Scheduler-->>Scheduler: Đưa tác vụ vào hàng đợi thử lại sau 5 phút
    else Chiếm khóa thành công
        Lock-->>Scheduler: Cấp quyền thực thi
        Scheduler->>Extractor: Kích hoạt ExtractPosIncremental.py (--run-date)
        Extractor->>Bronze: Ghi nhận dữ liệu thô CDC dạng Parquet
        Bronze-->>Extractor: Xác nhận lưu trữ an toàn

        Scheduler->>Spark: Kích hoạt CleanseAndValidateData.py
        Spark->>Bronze: Đọc dữ liệu thô Parquet
        Spark->>Spark: Kiểm tra quy tắc Soda Core DQ

        alt Bản ghi vi phạm quy tắc DQ
            Spark->>QStore: Phân luồng ghi nhận bản ghi lỗi (kèm mã lỗi)
        else Bản ghi đạt chuẩn
            Spark->>Silver: Ghi nhận dữ liệu sạch đạt chuẩn vào Silver Zone
        end

        Scheduler->>Spark: Kích hoạt BuildDimensions.py & BuildFactSales.py
        Spark->>ClickHouse: Tạo bảng tạm staging_fact_sales và nạp dữ liệu
        Spark->>ClickHouse: Xóa phân vùng trùng lặp (ALTER TABLE DROP PARTITION)
        Spark->>ClickHouse: Hoán đổi dữ liệu từ staging sang bảng chính fact_sales
        ClickHouse-->>Spark: Xác nhận nạp dữ liệu lũy đẳng thành công

        Scheduler->>Lock: Giải phóng khóa tiến trình
        Lock-->>Scheduler: Khóa khả dụng cho chu kỳ tiếp theo
    end
```

#### Hình 2.11: Sơ đồ tuần tự quy trình nạp dữ liệu tăng trưởng Idempotent có khóa an toàn

---

## 2.4. Thiết kế mô hình dữ liệu tầng Gold

Tầng Gold trên ClickHouse được tổ chức theo cấu trúc Star/Galaxy Schema bám sát phương pháp luận Kimball:

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_SALES : "theo_ngay"
    DIM_STORE ||--o{ FACT_SALES : "tai_cua_hang"
    DIM_PRODUCT ||--o{ FACT_SALES : "mat_hang"
    DIM_CUSTOMER ||--o{ FACT_SALES : "khach_hang"
    DIM_EMPLOYEE ||--o{ FACT_SALES : "nhan_vien"
    DIM_VOUCHER ||--o{ FACT_SALES : "khuyen_mai"

    DIM_DATE ||--o{ FACT_PAYMENT : "theo_ngay"
    DIM_STORE ||--o{ FACT_PAYMENT : "tai_cua_hang"
    DIM_CUSTOMER ||--o{ FACT_PAYMENT : "khach_tra"
    DIM_PAYMENT_METHOD ||--o{ FACT_PAYMENT : "kenh_thanh_toan"

    DIM_DATE ||--o{ FACT_CASHIER_SHIFT : "ngay_lam_viec"
    DIM_STORE ||--o{ FACT_CASHIER_SHIFT : "tai_cua_hang"
    DIM_EMPLOYEE ||--o{ FACT_CASHIER_SHIFT : "thu_ngan"

    DIM_DATE ||--o{ FACT_INVENTORY : "anh_chup_ngay"
    DIM_STORE ||--o{ FACT_INVENTORY : "tai_kho"
    DIM_PRODUCT ||--o{ FACT_INVENTORY : "san_pham"

    DIM_DATE ||--o{ DIM_MARKET : "theo_ngay"

    DIM_CUSTOMER ||--|| CUSTOMER_360 : "hop_nhat_chan_dung"

    DIM_DATE {
        int date_key PK
        date date_actual
        int year
        int quarter
        int month
        int day_of_week
        boolean is_weekend
    }
    DIM_STORE {
        int store_sk PK
        string store_code
        string store_name
        decimal floor_area_sqm
        datetime effective_from
        datetime effective_to
        int is_current
        string row_hash
    }
    DIM_PRODUCT {
        int product_sk PK
        string product_code
        string barcode
        string category_name
        datetime effective_from
        datetime effective_to
        int is_current
        string row_hash
    }
    DIM_CUSTOMER {
        int customer_sk PK
        string customer_code
        string phone_number
        string loyalty_tier
        datetime effective_from
        datetime effective_to
        int is_current
        string row_hash
    }
    DIM_EMPLOYEE {
        int employee_sk PK
        string employee_code
        string employee_name
        datetime effective_from
        datetime effective_to
        int is_current
        string row_hash
    }
    DIM_PAYMENT_METHOD {
        int payment_method_sk PK
        string payment_method_code
        string method_name
    }
    DIM_VOUCHER {
        int voucher_sk PK
        string voucher_code
        decimal discount_value
    }
    FACT_SALES {
        bigint sales_key PK
        int date_key FK
        int store_sk FK
        int product_sk FK
        int customer_sk FK
        int employee_sk FK
        int voucher_sk FK
        int quantity
        decimal unit_price
        decimal gross_amount
        decimal discount_amount
        decimal net_amount
    }
    FACT_PAYMENT {
        bigint payment_key PK
        int date_key FK
        int store_sk FK
        int customer_sk FK
        int payment_method_sk FK
        decimal payment_amount
        decimal exchange_rate
        decimal payment_amount_vnd
    }
    FACT_INVENTORY {
        bigint inventory_key PK
        int date_key FK
        int store_sk FK
        int product_sk FK
        int opening_qty
        int inbound_qty
        int outbound_qty
        int waste_qty
        int closing_qty
    }
    FACT_CASHIER_SHIFT {
        bigint shift_fact_key PK
        int date_key FK
        int store_sk FK
        int employee_sk FK
        decimal cash_opening
        decimal total_cash_sales
        decimal total_cash_refund
        decimal system_cash_expected
        decimal actual_cash_closing
        decimal cash_variance
    }
    DIM_MARKET {
        int market_key PK
        int date_key FK
        string region_code
        decimal usd_vnd_rate
        decimal temperature_c
        decimal rainfall_mm
    }
    CUSTOMER_360 {
        int customer_sk PK
        decimal lifetime_value
        int total_orders
        decimal avg_order_value
        string preferred_channel
        string churn_risk_status
    }
```

#### Hình 2.12: Sơ đồ quan hệ thực thể mô hình dữ liệu đa chiều Galaxy Schema tầng Gold

---

### 2.4.1. Đặc tả 7 bảng chiều (Dimensions) hỗ trợ SCD Type 2

#### Bảng 2.12: Đặc tả chi tiết 7 bảng chiều trong mô hình dữ liệu đa chiều
| Tên bảng chiều | Khóa thay thế | Khóa nghiệp vụ | Các thuộc tính mô tả chính | Cơ chế quản trị lịch sử |
| :--- | :--- | :--- | :--- | :--- |
| `DIM_DATE` | `date_key` | `date_actual` | Ngày, tháng, năm, quý, thứ, cờ cuối tuần, cờ ngày lễ | Chiều tĩnh (Static Dim), tạo lập sẵn |
| `DIM_STORE` | `store_sk` | `store_code` | Tên cửa hàng, địa chỉ, quận huyện, diện tích sàn $m^2$ | SCD Type 2 (Lưu vết thay đổi mặt bằng, quản lý) |
| `DIM_PRODUCT` | `product_sk` | `product_code` | Tên sản phẩm, barcode, ngành hàng, quy cách bao bì | SCD Type 2 (Lưu vết thay đổi phân loại, quy cách) |
| `DIM_CUSTOMER` | `customer_sk` | `customer_code` | Họ tên, SĐT chuẩn hóa, ngày đăng ký, hạng thẻ thành viên | SCD Type 2 (Lưu vết lịch sử thăng hạng thẻ) |
| `DIM_EMPLOYEE` | `employee_sk` | `employee_code` | Họ tên nhân viên, chức danh công việc, cửa hàng trực thuộc | SCD Type 2 (Lưu vết lịch sử điều chuyển chi nhánh) |
| `DIM_PAYMENT_METHOD` | `payment_method_sk`| `payment_code` | Tên hình thức, nhóm phương thức (tiền mặt, thẻ, ví) | SCD Type 1 (Cập nhật ghi đè mô tả) |
| `DIM_VOUCHER` | `voucher_sk` | `voucher_code` | Tên chương trình ưu đãi, hình thức giảm giá, giá trị giảm | SCD Type 1 (Cập nhật thông tin khuyến mại) |

---

### 2.4.2. Đặc tả 5 bảng sự kiện (Fact Tables) tầng Gold

Tầng Gold ClickHouse tổ chức 5 bảng sự kiện tương ứng với 5 quy trình nghiệp vụ trọng tâm, được tối ưu hóa cho động cơ MergeTree với khóa sắp xếp (ORDER BY) và phân vùng thời gian (PARTITION BY):

#### Bảng 2.13: Đặc tả chi tiết 5 bảng sự kiện (Fact Tables) tầng Gold
| Tên bảng sự kiện | Hạt dữ liệu (Grain) | Các khóa ngoại tham chiếu (Foreign Keys) | Các chỉ số đo lường chính (Metrics) | Cơ chế phân vùng & Tối ưu hóa |
| :--- | :--- | :--- | :--- | :--- |
| `FACT_SALES` | 1 dòng chi tiết sản phẩm trên hóa đơn | `date_key`, `store_sk`, `product_sk`, `customer_sk`, `employee_sk`, `voucher_sk` | `quantity`, `unit_price`, `discount_amount`, `line_total`, `gross_margin` | Phân vùng theo tháng `toYYYYMM(order_date)`, sắp xếp `(store_sk, product_sk, date_key)` |
| `FACT_ORDER_PAYMENT` | 1 lượt giao dịch thanh toán của đơn hàng | `date_key`, `store_sk`, `customer_sk`, `payment_method_sk` | `payment_amount`, `fee_amount`, `net_received`, `settlement_variance` | Phân vùng theo tháng `toYYYYMM(payment_date)`, sắp xếp `(store_sk, payment_method_sk, date_key)` |
| `FACT_CASHIER_SHIFT` | 1 ca làm việc của nhân viên thu ngân | `date_key`, `store_sk`, `employee_sk` | `opening_cash`, `closing_cash_actual`, `expected_cash`, `cash_difference`, `refund_amount` | Phân vùng theo tháng `toYYYYMM(shift_date)`, sắp xếp `(store_sk, employee_sk, date_key)` |
| `FACT_INVENTORY_SNAPSHOT` | 1 mặt hàng tại 1 kho / chi nhánh cuối ngày | `date_key`, `store_sk`, `product_sk` | `quantity_on_hand`, `reorder_point`, `receipt_qty`, `shrinkage_qty`, `audit_variance` | Phân vùng theo tháng `toYYYYMM(snapshot_date)`, sắp xếp `(store_sk, product_sk, date_key)` |
| `FACT_DAILY_RECONCILIATION` | 1 giao dịch đối soát POS vs Fintech | `date_key`, `store_sk`, `payment_method_sk` | `pos_gross_amount`, `gateway_gross_amount`, `gateway_fee`, `recon_variance` | Phân vùng theo tháng `toYYYYMM(recon_date)`, sắp xếp `(payment_method_sk, date_key)` |

---

### 2.4.3. Bảng phân tích hợp nhất chân dung khách hàng đa kênh (Customer 360)

```mermaid
flowchart LR
    subgraph RawSources ["Nguồn Dữ Liệu Khách Hàng"]
        POS["Dữ Liệu Đơn Hàng POS\n(Bán lẻ tại quầy siêu thị)"]
        ECOM["Dữ Liệu Sự Kiện TMĐT\n(Ứng dụng Mobile / Web)"]
    end

    subgraph UnificationEngine ["Tiến Trình Hợp Nhất PySpark"]
        CLEAN["Chuẩn hóa SĐT Việt Nam\n(Regex: +84, 09x, 08x)"]
        MATCH["Đối soát thực thể (Entity Resolution)\nKhớp mã khách hàng hoặc SĐT"]
        METRICS["Tính toán bộ chỉ số hành vi\n- CLV (Customer Lifetime Value)\n- AOV (Average Order Value)\n- Churn Risk Prediction"]
    end

    subgraph GoldServing ["Bảng Đích Customer 360 (ClickHouse)"]
        C360[("Bảng Tổng Hợp CUSTOMER_360\n- customer_sk (PK)\n- lifetime_value\n- total_orders\n- avg_order_value\n- preferred_category\n- preferred_channel (Offline vs Online)\n- churn_risk_status (Active / At-Risk)")]
    end

    POS --> CLEAN
    ECOM --> CLEAN
    CLEAN --> MATCH
    MATCH --> METRICS
    METRICS --> C360
```

#### Hình 2.13: Sơ đồ luồng xử lý hợp nhất chân dung khách hàng đa kênh Customer 360

---

## Tóm tắt chương 2

Chương 2 đã hoàn thành toàn diện công tác phân tích nghiệp vụ và thiết kế kiến trúc hệ thống cho đề tài **TC MART Data Lakehouse** bám sát các tiêu chuẩn kỹ thuật phần mềm và kỹ thuật dữ liệu doanh nghiệp:
1. **Phân tích yêu cầu và phân quyền**: Khảo sát hiện trạng, mô hình hóa phân quyền 4 tầng (Hình 2.3), xây dựng sơ đồ phân cấp chức năng BFD (Hình 2.4), sơ đồ Use Case tổng quát (Hình 2.5) cùng 2 sơ đồ Use Case chi tiết (Hình 2.6, 2.5) và 4 bảng kịch bản đặc tả nghiệp vụ chi tiết.
2. **Khảo sát dữ liệu đa nguồn**: Mô hình hóa sơ đồ ERD 16 bảng POS nguồn chuẩn 3NF (Hình 2.1) và cấu trúc hướng đối tượng các nguồn phi quan hệ (Hình 2.2), giải quyết 4 bài toán kinh doanh then chốt (Split-tender, Cash Variance, SLA kho, Đối soát chéo).
3. **Thiết kế kiến trúc và kiểm soát lỗi**: Thiết lập kiến trúc tổng thể Medallion 3 tầng trong môi trường Docker Compose (Hình 2.9), thiết kế Vùng cách ly dữ liệu lỗi Quarantine Zone với máy trạng thái 5 nấc hoàn chỉnh (Hình 2.10) có sự tham gia của Java Spring Boot Data Steward; thiết lập ngân sách tài nguyên bộ nhớ tối ưu cho máy trạm 16GB RAM với hạn mức an toàn 7.28 GB RAM.
4. **Mô hình hóa dữ liệu đa chiều tầng Gold**: Thiết kế hoàn chỉnh lược đồ Galaxy Schema trên ClickHouse (Hình 2.12) gồm 7 bảng chiều SCD Type 2, 5 bảng sự kiện và sơ đồ luồng xử lý hợp nhất chân dung khách hàng Customer 360 (Hình 2.13).
5. **Mô hình hóa kịch bản tuần tự**: Xây dựng 2 sơ đồ Sequence Diagram mô tả chính xác cơ chế khóa tiến trình lũy đẳng (Hình 2.11) và giải thuật đối soát chéo liên nguồn (Hình 2.8).

Toàn bộ 13 sơ đồ kiến trúc, mô hình dữ liệu và quy trình tuần tự được thiết kế đồng bộ bằng mã nguồn **Mermaid**, tạo tiền đề trực quan, chính xác để triển khai mã nguồn và đường ống dữ liệu tại Chương 3.
