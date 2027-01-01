# AEC-INT-001 containment evidence — 2027-01-01

## Owner authority and base
Approved phased programme, isolated branches, R0, independent verification, no merges/settings changes; separately approved temporary Spec Kit and pytest only. Desktop access unconfirmed; no CAD installations or models. OmniBridge parent cd742a1f6ca7083d923a9ff4e897bc6582ffbb90, verified tree 9e0362735ccc7516e23da27d4e09c532bd5af7f4. ECC main advanced to f15c76c42a386cc6bb84e623aaff6f6f4ad5b211 (scanner pilot workflow only); skills main c1819dc707f150ef6b21633839e5712f68794eee; ArchiStudio main 64afe5b071b884e10c1f9f6797bc4381ad237ee0; milestone 026 e15d2ca4a26019f0892fdcf99912fd149ab907da is 23 ahead and 1 behind (main-only Secret Scan workflow). Reconcile on a future isolated branch, not by merging main now.

## Toolchain
Spec Kit v1.5.1 release commit 76b80b5f439b7413978c2b28c752a09f92918b3e, archive tree matched c2b53aba6b222013ea6f996019b57185c6ee20fd. Tag unsigned; tree integrity verified against API, not a signature. Python 3.12.16, pytest 8.4.2, baseline installed MCP 1.29.0. Separate tool venvs; resolved PyPI dependency metadata and licence inventory, no yanked releases observed, hash-verified dependency installs. Spec Kit dependency MCP 2.4.1 isolated from baseline. Telemetry disabled for Spec Kit commands; no remote CAD or paid services. No global install. Spec Kit init, template resolution, setup-plan, setup-tasks and prerequisite check succeeded; authored feature docs via generated workflow instructions. Generated scaffold licensed under included MIT notice. No claim of complete transitive security audit.

## Observed tests
| Control | Result | Evidence |
|---|---|---|
| Baseline synthetic tests | PASS | 82 passed |
| RED containment regression | PASS (expected failure) | 11 failed for absent guards, 1 passed |
| GREEN containment regression | PASS | 12 passed |
| Full synthetic regression | PASS | 94 passed; one existing MCP/Pydantic settings forward-reference warning on server import |
| Real local MCP stdio protocol | PASS | All five tool names listed; catalogue and guide succeed; read/modify/screenshot return errors |
| Project-aware typed read operations / authorization grants | NOT TESTED | Not implemented; all live MCP access disabled |
| Legacy local CLI/direct bridge safety | NOT TESTED | Privileged code retained; not safe for autonomous access |
| Desktop CAD, SDKs, IFC, GPU | NOT TESTED | Owner desktop availability unconfirmed |
| Independent review | NOT TESTED | Reviewer must verify; implementer cannot approve release |

## Scope and rollback
This is a deliberately restrictive candidate branch, not an operational live integration. Preserve five tool names, deny scripts/screenshots/network transport, catalogue static only. Restore previous behavior only by returning to parent in an isolated test context; the old behavior is not a safe release. No main merge, no workflow rerun, no settings changes. Remaining AEC-INT-001 phases and release gates remain open.

### Additional engineering checks
- MCP 2.4.1 direct-handler smoke in isolated Spec Kit environment: 28 static app rows and all three live-operation handlers denied. Full regression and wire protocol exercised under MCP 1.29.0 only.
- Existing source uses CRLF; `git -c core.whitespace=cr-at-eol diff --check` passes without altering unrelated line endings.
- Resolved lock SHA-256s (scratch-only; no runtime dependency modifications): Spec Kit runtime `4630f1db64fb678a131737954a4ee455af33a9d8f1cf5b9058afb19824d74cbf`; build `bbc3ed5f549f9bf29d450483a3b0bdbf6adf4fae14d7e156afed1bd9a0e082e4`; pytest `c7e891c27b4ec9856f7fb5013aeb81dad3d033129f8745c13835324743687b1b`. Hashes record evidence, not a replacement for future dependency review.

## Independent candidate review and corrections
First independent reviewer independently ran 94 tests (pass), identified no critical scoped defect, and requested persistent registered-tool wire tests, a clean CLI transport denial, and documentation corrections. All three addressed. CLI negative test observed RED before fix; automated subprocess wire test added. Final full suite: 96 passed, one existing dependency warning. Independent re-review ran 14 targeted tests (pass) and returned PASS for candidate commit only, no remaining Critical/Important finding within containment. Minor: historical README architecture diagram/examples are qualified by the containment banner; run wire tests only in isolated no-CAD environments. This supersedes the earlier independent-review NOT TESTED line for the candidate increment only. Independent release approval remains NOT TESTED; no main merge or live CAD authorization.

The committed toolchain lock evidence normalizes only path-specific comments (published Spec Kit lock SHA-256 e4c2cf907d276754d56f4afdd0a62878e5e8192663fb41e10d25cabf099febb5). Restore feature selection locally using `.specify/feature.json` with `feature_directory: specs/001-aec-secure-bridge` (machine-local, ignored), then the Spec Kit prerequisite script. Next: specification for typed read-only project discovery, project identity, command allowlisting, and negative authorization tests; no real CAD access until separately approved and independently verified.
