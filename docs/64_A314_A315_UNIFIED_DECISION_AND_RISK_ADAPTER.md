# A-314 / A-315 — Unified Decision Pipeline & Risk Adapter

## A-314
Added a review-only composition contract accepting a frozen intelligence packet and explicit decision assessment. It validates cutoff timezone, instrument, declared intelligence status, lineage status where present, decision classification and decision ID. Blockers are explicit and deterministic. The packet is hashed and explicitly disables execution and order submission.

## A-315
Added strict adapter around the existing A-308 decision-risk bridge. Required risk-review fields are checked and the bridge's own fail-closed blockers remain authoritative. Missing risk data cannot be interpreted as approval.

## Validation status
Test files authored; runtime tests not run in this environment. Caller-supplied intelligence/risk payloads are not independently authenticated. These modules do not place orders or enable live/paper execution.
