# 1. Technical — Gold và ngoại lệ

## 1.1. Công việc

1. Validate schema, row count, null key và unique key.
2. Publish qua staging/exchange.
3. Ghi audit run, batch, counts, duration và error.
4. Giữ live table khi staging validation thất bại.

## 1.2. Kiểm thử

1. Publish retry không duplicate.
2. Validation fail không drop live table.
3. Gold truy nguyên được về Bronze/Silver.
