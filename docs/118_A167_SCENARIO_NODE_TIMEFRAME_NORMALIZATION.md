# A-167 — Scenario Evidence Timeframe Normalization

## Finding
Scenario condition evaluation normalizes configured condition timeframes to uppercase, but previously compared them to evidence-node timeframe strings without normalization. A node labelled with surrounding whitespace or a different case could silently fail matching, causing WATCH/WAITING rather than a correct evaluation.

## Change
- Normalize evidence node timeframe during condition candidate matching (trim and uppercase).
- Preserve the node's stored evidence and caller configuration; normalization is comparison-only.
- Add a regression test using a node timeframe with lowercase and surrounding whitespace.

## Safety and limitations
This is a matching robustness fix, not evidence validation, data quality verification, causal proof or strategy approval. Existing evidence graph validation and coverage checks still apply.

## Verification
Test authored; execution not performed in the local Windows/MT5 runtime during this work. GitHub commit/readback is not a test run.
