# Implementation plan: Synthetic multi-project readiness batch
**Spec**: spec.md

## Summary
Extend the existing in-memory canonical session and wire allowlist, not a duplicate server or third-party integration. Reuse the prior single-project result logic. The two fictional projects simulate batch routing only; they are not native desktop instances.

## Technical approach
Python standard library and existing MCP dependency. Shared strict target-shape validator validates exactly two objects with exact field keys/types; wire check precedes SDK validation, session repeats it. All projects authorized and revisions verified under one lock; then generate separate results in input order. Fixed scope, no arbitrary call forwarding or execution. Single audit entry per success or denial. Avoid mixing batches with non-null legacy single-target arguments; optional null equals omission. SDK schema is generic, exact nested shape checked by server.

## Constitution check
Canonical five tools, fail closed, TDD, R0, isolated branch and independent review. No network or native CAD, and no third-party installation beyond prior approved temporary locked toolchain.

## Files
src/omnibridge/synthetic_aec.py, src/omnibridge/server.py, tests/test_synthetic_batch.py, README.md, specification and evidence.

## Deferred
Actual JSON API/Tapir or MultiConn Archicad discovery, connection, real project/revision authentication, project-level permissions, native desktop and licensed compatibility testing, installation and any modification require separate approval.
