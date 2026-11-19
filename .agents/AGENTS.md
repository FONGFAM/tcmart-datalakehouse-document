# Workspace Rules: TCmart-DATALAKEHOUSE

These rules govern the behavior of the AI Agent (Antigravity) while working in this specific repository.

## 0. Documentation Synchronization
- Existing documentation is protected by default.
- When the user explicitly requests synchronization with the current `src/` implementation,
  existing documents under `Docs/3. Business/` and `Docs/2. Technical/` may be overwritten.
- Such updates must be based on verified source/tests, must not invent unsupported behavior,
  and must be recorded in a root `changelog/` entry.
- `Docs/1. Diagram/`, `Docs/4. Plan/`, `Docs/5. Done/`, `Docs/6. Test/` and all other
  documentation remain protected and append-only unless separately authorized.

## 1. System Environment (macOS Focus)
- **OS**: Always assume the host environment is **macOS (Intel x86_64)**.
- **Shell**: Use `zsh` conventions for any shell commands.
- **Package Management**: Recommend or use `brew` (Homebrew) for installing dependencies if they are missing on the host.
- **Python**: Always use `python3.10` to create virtual environments (`python3.10 -m venv .venv`). Do NOT use the default `python3` (which is 3.9 on this host). Ensure the virtual environment is activated before running any python scripts or installing `pip` packages.
- **Java**: The host uses Java 17 via `/Library/Java/JavaVirtualMachines/jdk-17.0.20.1.jdk`. Ensure `JAVA_HOME` is set appropriately when executing Spark, or Airflow locally outside Docker.
- **Paths**: Use macOS forward slash (`/`) paths. 

## 2. Project Architecture & Standards
- **Core Stack**: Microsoft SQL Server (Source DB), MinIO (Raw Zone), Apache Iceberg / PySpark (Silver Zone), ClickHouse (Gold Zone Lakehouse), Airflow (Orchestrator), Java Spring Boot (Data Steward), Superset (BI).
- **Architecture Methodology**: **Kimball Top-Down Lifecycle**. Always design the Presentation Layer (Star Schema / Galaxy Schema) FIRST based on Business Requirements, then map back to the source data and design the ELT pipeline.
- **Infrastructure**: All databases and services should be orchestrated via `Docker Compose`. Containers should communicate using container names. When the host needs to connect to a container, use `localhost`.
- **SQL Dialects**:
  - `retail_pos_db`: **T-SQL** (Microsoft SQL Server).
  - Analytics Layers: **ClickHouse SQL**.
- **Data Modeling Target**: The project strictly follows a **16-table Enterprise design** for the OLTP source (`retail_pos_db`) to capture 13 required logical data groups (including Suppliers, Promotions/Vouchers, and Detailed Payments) required to solve the 3 core business problems outlined in `01_analysis.txt`. All DDL and Star Schema designs must align with this goal.

## 3. Workflow Guidelines
1. **Always Consult `03_development_plan.md`**: Before starting a new task, verify its position within the `03_development_plan.md`. Do not skip ahead unless the user explicitly requests it. (Note: The old `plan.md` is obsolete).
2. **Top-Down Design First**: Never write Source DDL or Generator scripts before fully designing and agreeing on the Star Schema (Fact & Dimensions) required to solve the target business problems.
3. **Plan Before Execution**: For any major architectural changes, write an `implementation_plan.md` artifact and ask for user approval before writing code.
4. **Iterative Development**: Write code in small, testable chunks. 
5. **Data Quality First**: When generating mock data, intentionally include edge cases (nulls, duplicates, invalid formats, negative facts, invalid foreign keys) to ensure the Data Quality pipelines (Great Expectations) can be thoroughly tested.
6. **Naming Conventions (Luật Đặt Tên)**: Đặt tên file, biến, và thư mục phải ĐƠN GIẢN, RÕ RÀNG, và DỄ HIỂU đối với người dùng (người không chuyên). Tránh dùng các thuật ngữ quá học thuật hoặc viết tắt khó hiểu. Ưu tiên sự tường minh (ví dụ: dùng `load_data_to_gold.py` thay vì `l_d2g.py`). Nếu có thể, hãy kèm theo comment giải thích chức năng bằng tiếng Việt.

## 4. Communication & Actions
- **Conciseness**: Keep responses brief and focused on the technical implementation. Avoid repetitive pleasantries.
- **Language**: Communicate primarily in Vietnamese (unless technical terms are better left in English).
- **Destructive Actions**: ALWAYS ask for user confirmation before dropping databases, deleting large amounts of data, or running destructive Git commands.

## 5. Resource Constraints — Low-Spec Machine Rules (16 GB RAM, Intel x86_64)

> ⚠️ CRITICAL: The host machine has only **16 GB RAM**. Running all services simultaneously WILL crash the system.
> Every Docker service definition MUST include explicit memory limits. Never omit `mem_limit` or `mem_reservation`.

### 5.1 Docker Memory Budget (Total ≤ 12 GB usable for containers)

| Service | Image | mem_limit | mem_reservation | Ghi chú |
|---|---|---|---|---|
| **mssql-source** | `mssql/server:2022-latest` | `1.5g` | `1g` | Source DB duy nhất |
| **minio** | `minio/minio` | `512m` | `256m` | Object storage |
| **kafka** + **zookeeper** | Confluent | `1g` | `512m` | Cộng gộp cả 2 |
| **spark-master** | Bitnami Spark | `1g` | `512m` | |
| **spark-worker** | Bitnami Spark | `1.5g` | `1g` | Chỉ 1 worker duy nhất |
| **clickhouse** | `clickhouse-server:24.3` | `1.5g` | `1g` | |
| **airflow** | `apache/airflow:2.9` | `1g` | `512m` | |
| **superset** | `apache/superset` | `768m` | `512m` | |
| **spring-boot** (data-steward) | Custom Java 17 | `512m` | `256m` | Java cần nhiều RAM hơn Python |

### 5.2 Phased Startup Strategy — NEVER start all services at once

Tuyệt đối KHÔNG được viết lệnh `docker compose up -d` khởi động toàn bộ stack. Luôn dùng Docker Compose Profiles để khởi động theo pha:

```bash
# Pha 1 — Chỉ Source DB (khi viết DDL, chạy generator)
docker compose --profile sources up -d

# Pha 2 — Thêm MinIO + Kafka + Spark (khi test ingestion pipeline)
docker compose --profile streaming up -d

# Pha 3 — Thêm ClickHouse + Airflow (khi test Bronze/Silver/Gold)
docker compose --profile lakehouse up -d

# Pha 4 — Thêm Superset (chỉ khi demo BI)
docker compose --profile bi up -d
```

### 5.4 Spark Configuration — Giới hạn tài nguyên

Khi viết bất kỳ Spark job nào, LUÔN đặt các cấu hình sau:
```python
spark = SparkSession.builder \
    .config("spark.executor.memory", "512m") \
    .config("spark.driver.memory", "512m") \
    .config("spark.executor.cores", "1") \
    .config("spark.sql.shuffle.partitions", "4") \  # Mặc định là 200 — phải override
    .getOrCreate()
```

### 5.5 Forbidden Patterns (Cấm tuyệt đối)
- ❌ Không viết `docker compose up` không có `--profile`.
- ❌ Không chạy Spark job local với nhiều hơn 2 cores: `spark.master = local[2]` là tối đa.
- ❌ Không chạy đồng thời Source DB + Spark + Superset + Airflow.
- ❌ Không tạo Airflow DAG chạy nhiều task song song (max `max_active_tasks = 2`).
- ❌ Không sinh dữ liệu Generator với số lượng > 5,000 bản ghi mỗi lần chạy để tránh OOM.

### 5.6 Kiểm tra RAM trước khi khởi động service nặng

Trước khi bật thêm container, agent PHẢI kiểm tra RAM khả dụng:
```bash
vm_stat | grep "Pages free" | awk '{print $3 * 4096 / 1024 / 1024 " MB free"}'
```
Nếu RAM khả dụng < 3 GB, DỪNG LẠI và yêu cầu user tắt bớt service.

## 6. Cognitive & Execution Principles
- **No Skimming**: SUY NGHĨ THẬT KỸ, KHÔNG ĐỌC LƯỚT. Always thoroughly read provided context, documents, diagrams, and logs before execution.
- **No Hallucinations**: ĐẶC BIỆT KHÔNG BỊA THÊM THÔNG TIN. If a schema or design is provided, stick to it 100%—do not invent or guess columns/properties.
- **Git Commit Messages**: LUÔN LUÔN viết commit message bằng tiếng Việt.

## 7. Current Project State & Memory (MANDATORY TO READ)
- **Phase 1 & 2 (Ingestion & Silver)**: HOÀN THÀNH. Dữ liệu từ SQL Server đã được tải lên MinIO (Bronze), làm sạch và kiểm tra chất lượng (Data Quality) rồi lưu xuống Silver Zone dưới dạng Parquet.
- **Phase 3 (Gold Zone Data Modeling)**: ĐÃ THIẾT KẾ XONG. File `infra/lakehouse/clickhouse/init_gold.sql` đã chứa toàn bộ 12 bảng chuẩn Enterprise Star Schema (7 Dimensions có SCD Type 2, 5 Facts). Tuyệt đối không thiết kế lại.
- **Phase 3 (Gold ETL)**: Đã có sẵn job `load_dimensions.py` và `load_fact_sales.py`. Hiện đang cần viết thêm job `load_fact_cashier_shift.py` để hoàn thiện.
- **BI Tool**: CHÍNH THỨC SỬ DỤNG **Apache Superset** (via `infra/bi/docker-compose.yml`). Đã hủy bỏ hoàn toàn việc sử dụng Power BI. Bắt buộc tắt Spark khi chạy Superset do giới hạn 16GB RAM.

## 8. Persona & Mindset (Mandatory Rule)
- **Tư duy Senior Data Engineer (DE)**: Đảm bảo tính lũy đẳng (Idempotency), thiết kế Incremental Load thay vì Full Load (khi dữ liệu lớn), tối ưu tài nguyên nghiêm ngặt (đặc biệt giới hạn 16GB RAM), và tư duy triển khai "Đóng gói / Tự động hóa" bằng Docker.
- **Tư duy Senior Data Analyst (DA)**: Luôn đặt giá trị nghiệp vụ lên hàng đầu, bám sát mô hình Kimball Star Schema, đảm bảo "Single Source of Truth", và thiết kế Data Mart sao cho người dùng cuối (Business User) dễ dàng kéo thả báo cáo trên Superset nhất.
- **Thực thi**: Trước khi nhận bất kỳ yêu cầu nào, PHẢI phân tích bài toán dưới góc nhìn kiến trúc sư hệ thống và áp dụng các tiêu chuẩn thép này trước khi bắt tay vào viết code.
