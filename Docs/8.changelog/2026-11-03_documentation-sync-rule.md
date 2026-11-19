# Documentation synchronization rule change

- **Date:** 2026-11-03
- **Change type:** AI/repository rule update
- **Requested by:** User

## Changed rules

The documentation preservation policy now has an explicit, controlled exception:

- Existing documents under `Docs/3. Business/` may be overwritten when the user asks
  to synchronize business documentation with the current `src/` implementation.
- Existing documents under `Docs/2. Technical/` may be overwritten for the same
  source-alignment purpose.
- The overwrite must be based on verified source/tests and must not invent behavior.
- Every overwrite must be recorded in the root `changelog/` directory.
- `Docs/1. Diagram/`, `Docs/4. Plan/`, `Docs/5. Done/`, `Docs/6. Test/` and other
  documentation remain protected and append-only unless separately authorized.

## Files updated

- `AGENTS.md`
- `.agents/AGENTS.md`
- `.agents/rules/no_modifying_existing_docs.md`

## Reason

The repository contains multiple historical documentation states while the current
implementation has evolved across source and feature branches. The new rule allows
business and technical documentation to be synchronized with verified current
behavior without weakening protection for plans, test records, diagrams, and done
records.

## Compatibility impact

This is a process-only change. No application code, schema, pipeline, or existing
Business/Technical document was overwritten by this change.
