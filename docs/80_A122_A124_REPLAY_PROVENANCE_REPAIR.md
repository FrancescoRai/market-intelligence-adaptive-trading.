# A-122 through A-124 — Replay provenance serialization repair

Date: 2026-11-25

Static review of A-121 integration found malformed source text in the Replay Lab file and newline-escaped regression tests, which would have made the implementation invalid Python. The malformed integration was corrected and the test file rewritten with valid source formatting.

- A-123: restored Replay Lab schema 0.4 provenance/fingerprint implementation, validated metadata type, and controlled JSON serialization errors.
- A-124: rewrote regression file with valid Python formatting, covering fingerprint reproducibility, metadata retention, invalid metadata, non-finite fingerprint payload, duplicate IDs and basic closed/open metrics.
- Commit A-123: a8f4d76bbc75b8cce28dc2b9b81ee0382ce9c1bb
- Commit A-124: 496f0535fd5c98e6ea8ea4ec828ecfc10fa10d39

Tests remain AUTHORED — NOT EXECUTED. Runtime is not verified. This repair is a reminder that GitHub content commits do not replace local syntax/runtime checks.
