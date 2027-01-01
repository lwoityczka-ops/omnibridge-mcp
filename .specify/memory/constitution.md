# OmniBridge Constitution

## Core Principles

### I. Canonical bridge
Retain the existing five-tool interface and adapters; do not introduce duplicate CAD servers.

### II. Fail closed
MCP clients MUST NOT execute arbitrary scripts or access model contents without an enforced authorization boundary. Tool hints alone are not authorization. No live modifications or screenshots before project-bound permissions and recovery tests pass.

### III. Test first (non-negotiable)
Write negative tests, observe the expected failure, implement the minimum correction, then run the complete synthetic regression suite. Never use a real client model for tests.

### IV. Owner control and zero additional cost
Apply the owner-approved AI Learning Loop V1.0 and Spec Kit. R0 expenditure, isolated branches, no automatic merge, no settings changes, separate approval for third-party installs and live desktop testing.

### V. Evidence and independent review
Record exact source versions, evidence, limitations and rollback. Critical failed or untested controls block production use. The implementer must not grant independent release approval.

## Additional Constraints
No customer information, SDK binaries, credentials or private models in public files. Keep local adapters separate from the untrusted MCP boundary; do not advertise the privileged CLI path as safe automation.

## Development Workflow
Specification, plan, tasks, implementation, evidence, independent review; preserve working code outside approved security changes.

## Governance
Owner approval is required for amendments, new spending, new installations, live model access and release. Version amendments semantically and record decision evidence.

**Version**: 1.0.0 | **Ratified**: 2027-01-01 | **Last Amended**: 2027-01-01
