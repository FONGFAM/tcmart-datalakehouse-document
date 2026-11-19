# Rule: Controlled Documentation Updates

AI MUST NOT edit, modify, overwrite, move, or delete existing documentation by default.
The USER has explicitly authorized a controlled exception: documents under `Docs/3. Business/`
and `Docs/2. Technical/` may be overwritten when they must be synchronized with the current
`src/` implementation.

## Mandatory Guidelines:
1. **Preserve Protected Documentation**: Existing markdown files, diagrams, specifications, test plans, and business requirements under `Docs/` remain authoritative and MUST NOT be modified or deleted during code implementation or refactoring, except for the explicit Business/Technical synchronization scope below.
2. **Directory Structure Protection**: The structure of `Docs/` (1. Diagram, 2. Technical, 3. Business, 4. Plan, 5. Done, 6. Test) must remain strictly intact.
3. **Business/Technical Synchronization**: With explicit user instruction, documents only under `Docs/3. Business/` and `Docs/2. Technical/` may be overwritten to match verified current behavior in `src/`. Do not invent behavior or requirements not supported by source/tests.
4. **Explicit Consent Required**: Any change outside the Business/Technical synchronization scope requires separate explicit user instruction.
5. **Append-Only Outside Exception**: For documents outside the authorized Business/Technical scope, retain previous content and add revised notes at the bottom with explicit date and reasoning.
6. **Mandatory Changelog**: Every Business/Technical overwrite must be recorded in a root `changelog/` entry containing date, affected files, reason, source/test evidence, summary of changes, and compatibility impact.
