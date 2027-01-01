# Implementation Plan: Project-bound synthetic AEC read queries
**Branch**: `feature/aec-secure-bridge` | **Date**: 2027-01-01 | **Spec**: [spec.md](./spec.md)

## Summary
Extend only constrained `cad_read` with an opt-in in-memory engine, original immutable fixtures and project-grant/revision checks. No use of existing live adapters. Keep static discovery, write and screenshot containment and stdio-only transport.

## Technical Context
Python 3.10+ standard library, existing MCP SDK; test Python 3.12/MCP 1.29.0 and 2.4.1, isolated approved pytest. Synchronous bounded in-memory query; no database, filesystem or network. CLI `serve --synthetic-project ID` may repeat for the two known fixture IDs. Empty flags retain containment. Session instance created once at startup, cleared on shutdown; no global mutable grant modifications through tools. Fixed operation dispatch, no eval/exec/import-path input.

## Constitution Check
Pass: canonical five-tool service, fail-closed default, explicit local synthetic permission, TDD, no real CAD or additional costs, independent review. Recheck after tests. Critical native security/release checks remain open.

## Project Structure
- `src/omnibridge/synthetic_aec.py`: original fixtures, session grants, typed queries, bounded audit.
- `src/omnibridge/server.py`: optional structured fields, session setup and cleanup, safe errors, static guide.
- `src/omnibridge/cli.py`: explicit repeatable synthetic fixture grant option.
- `tests/test_synthetic_aec.py`: actual session and wire-level regression.
- `README.md`: developer usage, limits and safe defaults.

## Complexity Tracking
No generic scripted sandbox, live connector or new runtime dependencies. Keep native authorization out of scope until approved desktop testing and verifiable project identity are available. Audit does not establish tamper-proof or compliance-grade logging.
