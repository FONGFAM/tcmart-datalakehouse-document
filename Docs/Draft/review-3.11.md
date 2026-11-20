# 📝 TÓM TẮT BUỔI THÔNG ĐỒ ÁN VỚI GIÁO VIÊN HƯỚNG DẪN

> **Đánh giá chung của Thầy:** Quy mô đồ án hiện tại đã **đủ và đạt yêu cầu về mặt học thuật/đồ án tốt nghiệp** (dù mới đáp ứng khoảng 1/5 so với bài toán thực tế của doanh nghiệp). Hướng tiếp theo là làm giàu dữ liệu, bổ sung các tình huống nghiệp vụ thực tế và hoàn thiện báo cáo.

---

## 1. Hiện trạng đồ án (Phần đã báo cáo)

* **Luồng dữ liệu (Data Pipeline):** Đã hoàn thành từ đầu đến cuối cho 1 nguồn dữ liệu bán lẻ (Retail/POS qua cửa hàng offline) lưu trên **SQL Server** (dữ liệu tự sinh bằng script có tham số).
* **Kiến trúc lưu trữ (Medallion Architecture):** Sử dụng **MinIO** chia làm 3 vùng:
  * **Bronze (Vùng thô):** Lưu trữ dữ liệu gốc.
  * **Silver:** Dữ liệu đã qua xử lý lần 1.
  * **Gold:** Dữ liệu chuẩn hóa (thiết kế theo *Galaxy Schema*) trước khi đẩy sang **ClickHouse** (chỉ dùng để lưu trữ và phục vụ truy vấn).
* **Công cụ xử lý & Điều phối:**
  * **ETL:** Viết bằng Python sử dụng thư viện **PySpark**.
  * **Data Quality (DQ - Chất lượng dữ liệu):** Sử dụng **Soda Core** (bản miễn phí, viết bằng Python) đặt ở 2 chặng (Bronze $\rightarrow$ Silver, và Silver $\rightarrow$ Gold).
  * **Xử lý lỗi (Quarantine):** Dữ liệu nghi ngờ/vi phạm (ở chặng Bronze $\rightarrow$ Silver) được đưa vào vùng *Quarantine*. Đang dựng giao diện (UI) bằng **Java Spring Boot** để con người xử lý thủ công.
  * **Lập lịch (Scheduling):** Dùng **Airflow** chạy định kỳ 1 ngày/lần.
  * **Trực quan hóa (BI):** Sử dụng **Apache Superset**.

---

## 2. Các vấn đề chuyên môn Thầy phản biện & Góp ý (Rất quan trọng)

### A. Về Kiến trúc & Luồng dữ liệu (Data Flow)
* **Vai trò của MinIO và SQL Server:** MinIO chỉ lưu trữ object/file, không có khả năng tính toán hay `JOIN` dữ liệu từ nhiều nguồn. Nếu có nhiều nguồn (ví dụ: Retail, CRM, HRM...), phải gom và đẩy vào một DB trung gian (như một SQL Server lớn đóng vai trò *Data Lake*) để chuẩn hóa cơ bản và có thể *Join/So sánh* dữ liệu giữa các nguồn, sau đó mới đẩy qua các tầng tiếp theo (MinIO $\rightarrow$ ClickHouse).
* **Chuẩn bị câu trả lời bảo vệ:** 
  * *Câu hỏi:* Tại sao bắt buộc mọi thứ phải đi qua MinIO (gây tốn tài nguyên)? Thực tế có những luồng dữ liệu sạch có thể đi tắt (bypass) từ SQL Server thẳng sang Gold/ClickHouse thì sao?
  * *Cần chuẩn bị:* Lý lẽ giải thích về việc thiết lập quy trình chuẩn cho đồ án, nhưng thực tế Spark hoàn toàn có thể cấu hình đi tắt tùy bài toán.

### B. Về Kiểm soát chất lượng dữ liệu (Data Quality - DQ) & Quarantine
* **Bổ sung vùng Quarantine ở chặng 2 (Silver $\rightarrow$ Gold):** 
  * **DQ1 (Bronze $\rightarrow$ Silver):** Chỉ bắt được các lỗi **đơn lẻ** trên từng bản ghi (thiếu trường, trùng lặp, sai định dạng chữ hoa/thường...).
  * **DQ2 (Silver $\rightarrow$ Gold):** Khi gộp dữ liệu từ nhiều nguồn/chi nhánh (ví dụ: Khách hàng ở chi nhánh A ghi SĐT `094...`, sang chi nhánh B gõ nhầm thành `O94...` hoặc `091...`), lúc này mới phát hiện ra lỗi **vi phạm tính đồng nhất**. Do đó, bắt buộc phải có thêm cơ chế *Quarantine* và *UI xử lý* ở chặng này.
* **Logic sau khi sửa dữ liệu trên UI:** 
  * **Vấn đề:** Không nên từ UI gọi thẳng code update sang bảng đích (Silver/Gold) vì nếu bản ghi đó có 2 lỗi (ví dụ: vừa sai SĐT vừa sai loại tiền tệ), người dùng mới sửa 1 lỗi trên UI mà đẩy sang luôn sẽ gây lỗi hệ thống hoặc lọt dữ liệu bẩn.
  * **Giải pháp:** Sau khi sửa trên UI, hãy đẩy bản ghi đó **quay trở lại vùng chờ (bảng gốc/hàng đợi)** để hệ thống tự động chạy lại qua luồng Spark & Soda kiểm tra một lần nữa.
* **Thiếu tình huống "Bỏ qua lỗi" (Ignore Rule / Approve):** 
  * Có những dữ liệu hệ thống nghi ngờ là lỗi nhưng thực tế lại đúng (Ví dụ: Con đặt hàng hộ mẹ nên 1 tài khoản có 2 SĐT nhận hàng khác nhau). 
  * Trên UI cần có nút **"Duyệt / Cho qua"**, khi đó hệ thống sẽ gắn cờ (flag) `Ignore Rule 1`, `Ignore Rule 2`... cho bản ghi đó để lần chạy sau bộ lọc DQ tự động bỏ qua các rule này và chỉ kiểm tra các rule còn lại.
* **Cơ chế Hết hạn (Expire) và Ghi đè (Override/Outdated) dữ liệu lỗi:**
  * **Expire (Hết hạn):** Dữ liệu nằm trong vùng Quarantine quá lâu (ví dụ quá 1 tháng hoặc 1 năm) mà không ai xử lý thì phải có cơ chế tự động hết hạn (Expire), tránh việc 1 năm sau có người bấm duyệt làm sai lệch dữ liệu hiện tại.
  * **Outdated (Lỗi thời):** Hôm qua bản ghi bị lỗi SĐT và nằm chờ ở Quarantine. Hôm nay nhân viên ở cửa hàng đã sửa lại SĐT đúng trên hệ thống gốc (sinh ra bản ghi mới). Khi bản ghi mới vào hệ thống, phải có cơ chế đánh dấu bản ghi cũ trong Quarantine là *Outdated* và hủy bỏ không xử lý nữa (hoặc nếu bản ghi cũ đã lọt sang đích rồi thì phải có cơ chế Update tại đích).

### C. Về Đồng bộ dữ liệu & Demo
* **Tách biệt khái niệm:** Cần phân biệt rõ giữa:
  1. *Tool sinh dữ liệu tự động (Push data)* vào DB nguồn (ví dụ: 1 tiếng bơm 1 lần để giả lập giao dịch phát sinh).
  2. *Airflow* (1 ngày chạy 1 lần vào cuối ngày để điều phối kéo dữ liệu đi ETL). *(Dùng Airflow để lập lịch cho cả tool Push data để dễ demo cũng được, nhưng phải hiểu rõ bản chất 2 việc này độc lập).*
* **Lưu ý khi Demo:** Phải chuẩn bị dữ liệu lịch sử (ví dụ 1 tuần gần nhất) để show trên Airflow và Superset cho hội đồng thấy rõ lịch sử các lần chạy, số lượng bản ghi thay đổi qua từng ngày.
* **Các từ khóa mở rộng (để trả lời câu hỏi hướng phát triển):** 
  * So sánh đối thủ của Soda: **DBT**, **Great Expectations**.
  * Quản lý Log/Audit hành vi của ETL.
  * **Data Orchestrator** (như *Apache NiFi* - giải thích là do máy cá nhân yếu, chạy bị lag nên hiện tại chỉ dùng các công cụ hạng nhẹ).
  * **OpenLineage / DataHub** (quản trị dòng chảy dữ liệu - Downstream/Upstream).

---

## 3. Về Cấu trúc viết Báo cáo (File Word)

* Mẫu báo cáo hiện tại (gom hết lý thuyết vào Chương 1, các chương sau làm kỹ thuật) là mẫu cũ, viết dễ bị lặp lại và kém tường minh.
* **Đề xuất cấu trúc mới của thầy (Khoa học hơn):** Chia các chương theo từng **Bài toán / Thành phần nghiệp vụ**:
  * *Mở đầu:* Tính cấp thiết, mục tiêu, đối tượng, phương pháp nghiên cứu.
  * *Chương 1:* Xử lý và tích hợp dữ liệu (ETL).
  * *Chương 2:* Quản lý chất lượng dữ liệu (Data Quality - gồm cả Soda và UI).
  * *Chương 3:* Thiết kế kiến trúc Data Lakehouse.
* Trong **MỖI CHƯƠNG** sẽ lặp lại cấu trúc 4 phần giống nhau:
  1. **Cơ sở lý thuyết** của phần đó.
  2. **Các giải pháp hiện có trên thị trường** (Ví dụ phần DQ: có DBT, Great Expectations, Soda...).
  3. **Lựa chọn giải pháp cho đồ án** (Tại sao chọn công cụ này, ưu/nhược điểm...).
  4. **Áp dụng / Triển khai thực tế vào dự án** (Thiết kế DB, thiết kế UI, cấu hình, code...).
* *Lưu ý:* Hỏi lại cô hướng dẫn xem trường/khoa có bắt buộc dùng form mẫu cũ không, nếu không bắt buộc thì nên xin phép viết theo cấu trúc mới này.

---

## 4. Checklist công việc cần làm tiếp theo (Action Items)

- [ ] **Làm giàu dữ liệu & Đa dạng nguồn:** Thêm nguồn dữ liệu (ví dụ file CSV/Excel, thêm DB CRM...), tăng số lượng bảng, số lượng bản ghi và số lượng các Rule kiểm tra trong Soda.
- [ ] **Tối ưu & Bổ sung tính năng UI (Spring Boot):** 
  - [ ] Thêm tính năng *Ignore Rule (Cho qua / Đánh cờ bỏ qua rule)*.
  - [ ] Sửa luồng sau khi edit trên UI: Đẩy dữ liệu quay lại vùng chờ (bảng chờ).
  - [ ] Bổ sung xử lý Quarantine cho chặng Silver $\rightarrow$ Gold.
  - [ ] Thêm trạng thái *Expire* và *Outdated* cho dữ liệu trong vùng Quarantine.
- [ ] **Hoàn thiện Dashboard:** Cấu hình thêm các biểu đồ trực quan trên Apache Superset truy vấn từ ClickHouse.
- [ ] **Chuẩn bị kịch bản Demo:** 
  - [ ] Tạo lịch sử chạy 1 tuần gần nhất trên Airflow.
  - [ ] Kịch bản bơm dữ liệu mới.
  - [ ] Kịch bản dữ liệu lỗi bị ghi đè (Outdated) từ nguồn.
  - [ ] Chuẩn bị sẵn một vài câu truy vấn mẫu trên ClickHouse.
- [ ] **Viết báo cáo:** Hỏi lại cô giáo về quy định form báo cáo và tiến hành viết theo hướng dẫn.