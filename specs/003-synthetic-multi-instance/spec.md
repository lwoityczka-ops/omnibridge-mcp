# Feature specification: Explicit multi-project synthetic readiness batch
**Programme**: AEC-INT-001 / Multi-instance automation
**Branch**: feature/aec-secure-bridge
**Date**: 2027-01-01
**Baseline**: 88c9b3f145348799332c6eae014820c1047b2db1

## User scenarios and independent tests
- P1: Operator explicitly grants both fictional projects at local startup. Client lists grants, then requests one read-only readiness batch with exactly two distinct project IDs and exact revisions. Results retain each project identity and counts, in request order.
- P1: Any stale, unknown, ungranted, duplicate or malformed target rejects the entire batch, with no result or partial disclosure. No automatic enumeration, fallback project, scripts, instance ports or implicit grants.
- P2: Audit records one bounded sanitized outcome per batch without retaining caller fields. Existing single-project reads and containment continue unchanged.

## Requirements
- FR-001 Retain the five existing MCP tools; extend cad_read with operation=batch_readiness and optional targets array. Only two explicit distinct grants; no additional runtime dependency.
- FR-002 Each target is an exact object with string project_id and revision; validate the full request before SDK coercion and again inside the session. No non-null top-level project/revision with batch; reject non-null targets on other operations. Explicit JSON null is equivalent to omission.
- FR-003 Validate both grants and revisions before calculating either result; one atomic in-memory snapshot under the session lock; per-project summary, category counts, and illustrative readiness indicators, never summed across projects.
- FR-004 Generic errors and bounded audit; no live CAD, arbitrary code, screenshots, file paths, network, instance ports, modification, or actual IFC compliance claims.
- FR-005 Existing no-grant behavior remains fail-closed. No changes to native adapters, CLI privileged script mechanism, MCP config or repository settings.
- FR-006 Use approved Spec Kit and TDD, independent verification and full local regression on both reviewed available MCP SDKs before publishing the isolated candidate.

## Done criteria
Synthetic success, order, single-grant denial, stale second target, duplicate, malformed nested fields, unexpected parameters, script/port, audit sanitization and actual stdio regression pass. No native multi-instance connection or production approval is inferred.
