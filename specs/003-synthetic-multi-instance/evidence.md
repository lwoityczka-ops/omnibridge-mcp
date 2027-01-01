# Candidate evidence: synthetic multi-instance readiness
Date 2027-01-01. Baseline 88c9b3f145348799332c6eae014820c1047b2db1; same already reviewed hash-locked temporary Spec Kit 1.5.1 and pytest 8.4.2 restored offline. No additional dependencies or paid tooling.

RED: 22 expected failures before implementing the batch contract. GREEN: 24 targeted tests, including actual stdio and no-computation-before-all-grants/revisions assertions. Full suite: 137 passed on MCP 1.29.0/Python 3.12 (known upstream Pydantic lifespan warning); 137 passed with MCP 2.4.1/Python 3.12 (no warning). No native adapter used.

Independent reviewer independently ran 24/24 in MCP 1.29, verified bounded nested validation, ordering, atomic authorization, audit sanitation, containment and existing five tool names. PASS candidate only, no critical/important findings. Clarified optional explicit JSON null equals omission; generic SDK schema exact shape enforced at server boundary.

Limits: synthetic fixtures only, no real Archicad processes/ports, JSON API, Tapir, multiconn, native model authorization, IFC compliance, actual SDK/license/desktop testing. SDK unknown tool-name diagnostics and arbitrary protocol envelopes remain out of scope; no sensitive values in protocol metadata. No merge, settings change, deployment, desktop use or new third-party installation.
