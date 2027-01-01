# Tasks: Project-bound synthetic AEC read queries
- [x] T001 Confirm exact baseline and restore approved locked tools offline; author spec, plan and contract with Spec Kit.
- [x] T002 [US1] RED synthetic session, explicit grant and listing tests in `tests/test_synthetic_aec.py`.
- [x] T003 [US2] RED scoped query, stale revision, wrong app, script/port and readiness tests in `tests/test_synthetic_aec.py`.
- [x] T004 [US3] RED audit bounds, sanitation and startup reset tests in `tests/test_synthetic_aec.py`.
- [x] T005 [US1] Implement fixture and grant session in `src/omnibridge/synthetic_aec.py`.
- [x] T006 [US2] Implement fixed dispatch and MCP wiring in `src/omnibridge/server.py` and `src/omnibridge/cli.py`.
- [x] T007 [US3] Implement bounded safe audit records and session cleanup.
- [x] T008 Document `README.md`, full regression and actual MCP stdio tests, verify no live adapters used.
- [x] T009 Independent reviewer, fix findings, record evidence; candidate commit only; live CAD/release gates deferred.

Dependencies: T001 then T002-T004 before T005-T007; T008 after implementation; T009 before candidate publication. No parallel edits to the same code. MVP synthetic only.
