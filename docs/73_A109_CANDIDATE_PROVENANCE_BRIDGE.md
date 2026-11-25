# A-109 — Candidate provenance bridge

- Added deterministic `candidate_provenance.py` to create an immutable candidate provenance envelope linking assessment ID/input hash, scenario ID, instrument, cutoff, evidence references and recorded time.
- Validates assessment eligibility, scenario identity, unique references, timezone-aware availability and point-in-time cutoff. Rejects evidence arriving after the assessment cutoff.
- Produces SHA-256 provenance hash and explicitly marks risk review not performed, paper-only and trading unauthorized.
- Tests authored; NOT EXECUTED. This helper is not yet wired into automatic CLI orchestration or stores.
