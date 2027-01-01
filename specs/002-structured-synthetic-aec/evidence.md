# AEC-INT-002 candidate evidence

Date: 2027-01-01. Baseline: `245750ab1d3288274a48eb890f5636f06353ea90` (isolated feature branch).

- Spec Kit v1.5.1 scaffolding, approved hash-locked tools reconstructed offline; pytest 8.4.2; no new runtime dependencies or paid tooling.
- RED: initial 16 synthetic tests failed before implementation. Independent review found SDK extra-argument dropping, type coercion and error echo; a new actual stdio test reproduced it before the strict registered-tool validation fix.
- GREEN: 17 targeted tests; full suite 113 passed with MCP 1.29.0 on Python 3.12 (one known upstream Pydantic lifespan warning). Full suite 113 passed with MCP 2.4.1 on Python 3.12 (no warning). Same fictional fixtures; no native adapters executed.
- Independent AEC reviewer re-tested 17/17 and manually verified original protocol failure cases, generic errors, sanitization and static catalogue. PASS for isolated candidate only; no remaining critical or important findings in the registered-tool synthetic boundary.
- Reviewer notes SDK logs unknown tool names on stderr before registered tool handling. Do not put sensitive data into protocol metadata. Before any real data release, review/suppress SDK metadata logs and validate raw wire envelopes; bounded audit covers registered synthetic read outcomes only.
- Scope: one local stdio process, one session; no real identity, live CAD API, IFC geometry/standards validation, GPU, rendering or native licensing verified. Do not install/enable native plug-ins, publish a release or merge on the strength of this evidence. No automatic merges or repository settings changes.
