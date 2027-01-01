# Research decisions
- Existing server uses mode hints but accepts arbitrary code. Deny live operations at the public MCP entry point instead of trying to parse arbitrary Python safely.
- Static registry capability information is sufficient for initial discovery. Report live state as unknown, not disconnected or connected.
- Retain legacy CLI/direct adapter code as trusted developer path; this is not a sandbox, and must not be exposed to an autonomous agent.
- Restrict server transport to stdio until authentication, authorization and project-bound sessions are specified and tested.
- Reviewed upstream release pins: Spec Kit v1.5.1 commit 76b80b5f439b7413978c2b28c752a09f92918b3e; pytest 8.4.2. Installation in isolated scratch environments only, no runtime dependency changes. No CAD installers approved or used.
