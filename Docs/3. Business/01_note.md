# 1. Quy Định Quản Lý Tài Liệu Nghiệp Vụ (Business Documentation Rules)

> Status: IMPLEMENTED
> Verified against: integration/lakehouse-baseline/6b14d52
> Last verified: 2026-11-03

Tài liệu này áp dụng cho toàn bộ các file trong thư mục `Docs/3. Business/` và mọi thành viên/AI phát triển dự án TC MART Data Lakehouse:

1. **Nguyên tắc Append-Only (Chỉ viết thêm, không ghi đè)**:
   - Nghiêm cấm ghi đè hoặc xóa bỏ nội dung đặc tả nghiệp vụ cũ.
   - Khi có thay đổi nghiệp vụ hoặc phát hiện yêu cầu trước đây chưa chính xác, **phải giữ nguyên nội dung cũ** và bổ sung phần điều chỉnh/sửa đổi xuống phía cuối file kèm lý do (Rationale), ngày cập nhật và phiên bản.

2. **Bảo tồn Lịch sử & Bối cảnh Sai/Sửa**:
   - Việc giữ lại các thiết kế/nghiệp vụ cũ bị lỗi hoặc điều chỉnh giúp con người và AI hiểu được lý do tại sao kiến trúc lại tiến hóa, ngăn chặn việc AI lặp lại các giải pháp sai lầm trong tương lai.

3. **Tính Đồng bộ & Nhất quán**:
   - Mọi quy tắc nghiệp vụ dùng chung trên toàn hệ thống phải được quy tụ vào file `02_business_rules_common.md`.
   - Các nghiệp vụ đặc thù theo từng miền (Store, Product, POS, Loyalty, Inventory) được tách thành các file chuyên biệt nhưng phải kế thừa từ bộ luật chung.

4. **Controlled overwrite cho Business/Technical**:
   - Khi người dùng yêu cầu đồng bộ với source hiện tại, chỉ được ghi đè có
     kiểm soát trong `Docs/2. Technical/` và `Docs/3. Business/`.
   - Phải giữ lịch sử quan trọng, thêm metadata `Status`, `Verified against`,
     `Last verified`, và ghi entry trong `changelog/`.
   - `Docs/1. Diagram/`, `Docs/4. Plan/`, `Docs/5. Done/` và `Docs/6. Test/`
     vẫn append-only/protected nếu không có yêu cầu riêng.
