# Changelog — Business/Technical Documentation Sync

- Date: 2026-11-03
- Baseline: `integration/lakehouse-baseline` at `6b14d52`
- Scope: `Docs/2. Technical/` và `Docs/3. Business/`
- Reason: đồng bộ tài liệu với baseline đã hợp nhất 5 nhóm ETL trước khi tiếp tục kế hoạch cải thiện.

## Files updated

- `Docs/2. Technical/03_lakehouse_architecture.md`
- `Docs/2. Technical/04_naming_and_coding_standards.md`
- `Docs/3. Business/0.common/02_business_rules_common.md`
- `Docs/3. Business/0.common/06_multi_source_landscape.md`
- `Docs/3. Business/0.common/07_tong_quan_nghiep_vu_toan_du_an.md`
- `Docs/3. Business/1.source_oltp/01_retail_pos_domains.md`
- `Docs/3. Business/3.bronze_lake/02_business_rules_external_rates_api.md`
- `Docs/3. Business/01_note.md`

## Changes

1. Added verification metadata and explicit `IMPLEMENTED`, `PARTIAL`,
   `PLANNED` and `FUTURE` boundaries.
2. Documented the actual integrated baseline, runtime bucket names, DAG paths,
   current ClickHouse scope and current ETL domains.
3. Added business-rule-to-DQ mapping and separated business contracts from
   technical enforcement.
4. Marked unverified technologies, marts, latency and production claims as
   target/future rather than current facts.
5. Recorded the controlled-overwrite and changelog requirement in Business
   documentation rules.

## Source and test evidence

- Source DDL: `infra/sources/init-scripts/sqlserver/01_tao_bang_ban_le_pos.sql`
  and `infra/lakehouse/clickhouse/01_tao_bang_kho_du_lieu_gold.sql`.
- Runtime definitions: `infra/sources/docker-compose.yml`,
  `infra/lakehouse/docker-compose.yml`, `src/orchestration/dags/`.
- DQ and reconciliation: `src/shared/config_data_quality.yml`,
  `src/jobs/transform/CleanseAndValidateData.py`,
  `tests/unit/test_data_quality_config.py` and
  `tests/unit/test_reconciliation_logic.py`.
- External rates: `src/generator/FetchExternalRates.py`,
  `src/jobs/extract/ExtractExternalRates.py` and
  `src/jobs/transform/AuditFxAndWeather.py`.
- Validation after documentation sync: `python -m pytest tests -q` (47 passed),
  `python -m compileall -q src tests` (pass), and all three Docker Compose
  configurations (pass).

No files under Diagram, Plan, Done or Test were modified by this sync.
