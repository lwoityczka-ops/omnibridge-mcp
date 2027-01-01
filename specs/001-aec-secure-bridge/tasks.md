# Tasks: AEC secure bridge containment

## Phase 1: Setup
- [x] T001 Establish exact baseline and isolated toolchain in `research.md`.
- [x] T002 Initialize and resolve Spec Kit templates; prepare `spec.md`, `plan.md`, `contracts/mcp.md`.

## Phase 2: User Story 1 (P1)
- [x] T003 [US1] Write and observe failing negative tests in `tests/test_mcp_containment.py`.
- [x] T004 [US1] Contain live tool operations and provide static catalogue in `src/omnibridge/server.py`.

## Phase 3: User Story 2 (P2)
- [x] T005 [US2] Test denial of network transport in `tests/test_mcp_containment.py` before code changes.
- [x] T006 [US2] Enforce stdio-only in `src/omnibridge/server.py`.

## Phase 4: Polish and assurance
- [x] T007 Document deliberate incompatibility in `README.md` and run full synthetic suite.
- [x] T008 Record evidence and open gates in `evidence.md`.
- [x] T009 Independent reviewer approves this containment candidate only; live desktop acceptance, remaining hardening and independent release approval deferred.

Dependencies: T001-T002 precede tests; T003/T005 precede implementation; T004/T006 precede regression; T009 is independent and not implementer-approved. Single shared server file means implementation tasks sequential. MVP is containment, not live model integration.
