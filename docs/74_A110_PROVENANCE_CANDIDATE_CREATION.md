# A-110 — Provenance-driven candidate creation
- A bridge now creates a durable lifecycle candidate only from the validated provenance schema v0.2.
- Candidate payload retains the provenance envelope and optional metadata; lifecycle remains CREATED until explicit transition.
- Strict safety flags: risk review not performed, paper-only, trading unauthorized.
- The bridge does not perform risk evaluation, sizing, paper activation or order execution.
- Tests authored, not executed. Cross-store orchestration and local runtime validation remain outstanding.
