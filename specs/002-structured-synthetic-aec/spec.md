# Feature Specification: Project-bound synthetic AEC read queries

**Feature Branch**: `feature/aec-secure-bridge`
**Created**: 2027-01-01
**Status**: Approved programme, synthetic-only increment
**Input**: AEC-INT-002 after containment commit 245750ab1d3288274a48eb890f5636f06353ea90.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Discover explicitly granted synthetic projects (P1)
An operator launches the local service with one or both built-in fictional projects. The client sees only those projects and their revisions, marked synthetic, not connected desktop models.

**Independent Test:** Launch with no grants or one grant; no-grant requests fail; one-grant listing excludes the other project. Unknown grants fail at startup. No arbitrary paths, environment grants or desktop ports allowed.

### User Story 2 - Query a selected revision (P1)
A client asks for project summary, element counts or provisional IFC data-readiness indicators for the exact granted project and revision. A missing grant, wrong identity, stale revision, script, unknown operation, unsupported application or instance port is rejected. No live adapters or file/network access are required by this query path.

**Independent Test:** Compare known fixture counts and readiness flags; verify alternate-project, stale-revision, script, wrong-app and port denial. Actual MCP stdio protocol must enforce the same boundary.

### User Story 3 - Inspect a bounded local audit trail (P2)
The operator can inspect operation outcomes without logging caller scripts, unknown identifiers, credentials, files or screenshots. Grants and records are process-local and end with the session.

**Independent Test:** Generate legitimate and rejected requests; inspect sanitized bounded records; ensure a later launch has no previous grants or events.

### Edge Cases
Empty and unknown project/revision, unknown operation, extra script/port/timeout override, malformed requests, unsupported app, startup duplicate grants, unauthorized project, simultaneous requests, audit overflow, non-stdio transport. Default containment behavior remains unchanged. No live modifications/screenshots, no desktop access.

## Requirements *(mandatory)*
- FR-001: Only an explicit local startup grant for an original built-in synthetic project enables any typed read; no grant is fail-closed.
- FR-002: Only the named list, summary, counts, readiness and audit operations are recognized, with exact scoped project/revision for model queries; never execute caller scripts.
- FR-003: Results carry synthetic provenance, scope and revision; readiness is an illustrative data-completeness indicator, not IFC compliance, geometry validation or professional approval.
- FR-004: Denials do not expose ungranted project/revision details or caller input. Record bounded sanitized operation outcomes in memory only.
- FR-005: Retain five MCP tool names, deny live access and non-stdio transport, keep legacy privileged adapter/CLI untouched except startup option.
- FR-006: No external network, CAD installation or project file access; no runtime dependency changes. Independent review and full synthetic regression before candidate commit.

## Success Criteria *(mandatory)*
- SC-001: All grant, isolation, stale-revision, wrong-app, arbitrary-script and invalid-operation negative tests pass, including actual registered-tool stdio tests.
- SC-002: Fixture counts and data flags match hand-calculated expected values; no actual IFC acceptance claim.
- SC-003: Audit cannot exceed configured maximum and never echoes rejected user input; session reset verified.
- SC-004: Prior 96 regression tests pass; independent reviewer approves candidate only. Real desktop acceptance remains NOT TESTED.

## Assumptions
Owner approved offline/synthetic testing only. Native CAD adapters and project identity protocols remain unvalidated; synthetic grant/revision semantics are a contract prototype, not native project authentication.
