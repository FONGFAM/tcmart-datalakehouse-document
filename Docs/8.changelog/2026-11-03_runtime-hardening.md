# Changelog — Runtime Hardening Phase 0-2

- Date: 2026-11-03
- Baseline: `integration/lakehouse-baseline`
- Scope: runtime correctness, secret configuration and reproducibility.

## Changes

1. POS full and incremental extractors now aggregate per-table failures and
   raise a non-zero job failure after logging table, run date and exception.
2. Secret access is centralized in `src/shared/runtime_config.py`; production
   execution requires injected values, while demo values require explicit
   `DEMO_MODE=true`.
3. MinIO, MSSQL and ClickHouse clients no longer contain usable credential
   literals in Python runtime code.
4. Airflow and Superset startup scripts fail fast on placeholder credentials
   and no longer ignore admin/database initialization failures.
5. Docker environment examples use `CHANGE_ME` placeholders.
6. Java build output is ignored and previously tracked `target/classes` files
   are removed from the source release.
7. Added unit coverage for secret validation and extractor failure propagation.

## Validation evidence

- `python -m pytest tests -q`: 50 passed.
- `python -m compileall -q src tests`: passed.
- Docker Compose config validation: all three Compose files passed.
- `git diff --check`: passed.

## Follow-up validation

- Pytest discovery now includes both `test_*.py` and legacy `Test*.py` files
  through `pytest.ini`.
- `python -m pytest tests -q`: 92 passed, 9 skipped.
- The skipped tests require live services or Windows Hadoop `winutils`; they
  are not counted as passing integration coverage.
- Spark unit timestamps use UTC for deterministic cross-platform assertions.
- Gold publication tests provide an explicit unit-test ClickHouse secret.
- POS contract tests document the Windows `winutils` prerequisite for local
  parquet writes.

## Remaining scope

Live MinIO, SQL Server, Iceberg, ClickHouse, Airflow and Superset validation
still requires the Docker stack and injected environment secrets. This change
does not claim production readiness or end-to-end live validation.
