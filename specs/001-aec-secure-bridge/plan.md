# Implementation Plan: AEC secure bridge containment

**Branch**: `feature/aec-secure-bridge` | **Date**: 2027-01-01 | **Spec**: [spec.md](./spec.md)

## Summary
Fail closed at the untrusted MCP boundary while preserving existing internal adapters. This first increment does not provide project-bound queries or approval grants; these are prerequisites for subsequent live functionality.

## Technical Context
- Python 3.10+ project; test on 3.12 with existing MCP 1.x and AnyIO; no runtime dependency changes.
- pytest 8.4.2 isolated; Spec Kit 1.5.1 isolated. No persistent model data.
- Platform: local stdio MCP; synthetic Linux tests; no actual CAD desktop applications.
- Performance: no host calls for static catalogue, no network listener. No new services.

## Constitution Check
Pass for planned scope: canonical interface, fail-closed, TDD, R0, isolated branch, no deployment. Independent review is a later release gate, not claimed by implementation. Post-design check: all live access disabled; CLI/direct bridge remains privileged, not secured by this change.

## Project Structure
- `src/omnibridge/server.py`: restricted MCP public tool handlers and transport guard.
- `src/omnibridge/cli.py`: clean non-stdio denial and accurate help, as requested by independent review.
- `tests/test_mcp_containment.py`: direct handler and registered MCP call tests, synthetic backend sentinel.
- `README.md`: prominent containment limitation and safe scope.
- `specs/001-aec-secure-bridge/`: plan, research, contract, quickstart, tasks and evidence.

## Complexity Tracking
Intentionally preserve privileged adapter internals. Reject automatic script filtering as an unsafe sandbox. Reject remote service enablement until separately verified. No new runtime dependencies.
