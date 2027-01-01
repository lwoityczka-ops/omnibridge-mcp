# Feature Specification: AEC secure bridge foundation

**Feature Branch**: `feature/aec-secure-bridge`

**Created**: 2027-01-01

**Status**: Owner-approved programme; first containment increment only

**Input**: AEC-INT-001, offline synthetic testing, R0, no automatic merges, separate installation and desktop approvals.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Contain unsafe model operations (Priority: P1)
An AI client can learn the supported application catalogue without causing a live connection or execution. It cannot run scripts, capture project images or change models during containment.

**Why this priority**: Protect project integrity and confidentiality without deleting the existing desktop integrations.

**Independent Test**: Invoke the five public tools using synthetic callers and assert no backend is called.

**Acceptance Scenarios**:
1. Given a client presenting a read or modify script, when called, then deny before adapter execution.
2. Given a viewport request, when called, then deny before capture.
3. Given catalogue or guide queries, when called, then return static capabilities with a clear containment notice, never claim live availability.

### User Story 2 - Establish local trust boundaries (Priority: P2)
The operator can use local stdio for static capability discovery; network MCP transports remain unavailable during containment.

**Independent Test**: Invoke the service with denied transports and observe no listener startup.

**Acceptance Scenarios**:
1. Given HTTP, streaming HTTP, or SSE transport, when service starts, then refuse it before opening a listener.
2. Given stdio, when requested, then start only the restricted MCP server.

### Edge Cases
Unknown application, untrusted script text, empty or malformed input, misleading availability status, and unsupported transport fail closed. Privileged desktop adapter and CLI calls remain out of scope of this increment and are not safe for autonomous use.

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: All MCP read/modify script calls MUST fail before adapter access, regardless of caller input.
- **FR-002**: Screenshot calls MUST fail before adapter access.
- **FR-003**: App discovery MUST be static and distinguish unknown availability from a connected model; filtering for available applications returns none while live checks are disabled.
- **FR-004**: Guide output MUST state that script instructions are not authorized through MCP.
- **FR-005**: Only stdio transport MUST be permitted during containment.
- **FR-006**: Preserve existing internal driver code and five tool names. Do not enable live queries, write grants, installation or deployment in this increment.

### Key Entities
- Static capability: application ID, name, availability-not-checked status.
- Tool request: untrusted caller input, denied for live operations.

## Success Criteria *(mandatory)*

### Measurable Outcomes
- **SC-001**: All negative tool tests prove no backend operation executes.
- **SC-002**: Existing synthetic adapter regression tests pass without changing their semantics.
- **SC-003**: No HTTP/SSE listener starts through the MCP serve entry point.
- **SC-004**: Independent review and desktop acceptance remain open; no production readiness claim.

## Assumptions
Owner approved the phased programme, not use of real desktop models. This conservative containment is the first step; project identity, restricted typed queries, per-operation approval, transport authentication and adapter boundary enforcement are follow-on specifications before live use.
