# 1. Business — Bronze và quarantine

## 1.1. Quy tắc

1. Bronze giữ batch bất biến.
2. Record lỗi phải có rule, checksum và thời điểm phát hiện.
3. Sửa lỗi phải qua recheck, không ghi thẳng vào Silver.

## 1.2. Trạng thái

1. `OPEN`
2. `EDITED_PENDING_RECHECK`
3. `APPROVED_WITH_EXCEPTION`
4. `EXPIRED`
5. `OUTDATED`
6. `RESOLVED`
