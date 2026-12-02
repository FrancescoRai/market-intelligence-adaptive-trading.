# A323 — NO-TRADE episode ledger

MIATS records explicit no-trade sessions and closed-period missed-opportunity reviews without treating counterfactuals as trades or strategy performance.

- `record_episode` requires a timezone-aware cutoff, instrument/session/reason and unique context references. A retrospective review is accepted only with `reviewed_at`, a matching session ID and an evaluation window closed by that timestamp. Any outcome other than `NOT_TESTABLE` also requires a frozen `rule_card_id`, unique evidence references and non-empty observations; missing grounding cannot be recorded as `SUPPORTED`, `INVALIDATED` or `MIXED`.
- `append_episode` writes a sequenced append-only JSONL hash chain and refuses corrupt ledgers, duplicate identities and out-of-order append timestamps. Identical retries are idempotent.
- `list_episodes(as_of=...)` reconstructs only records both observed and persisted by the cutoff; `audit_episodes` verifies the complete chain.
- CLI: `miat-no-trade-episodes record --ledger-dir <dir> --input-json <file>`, `list --ledger-dir <dir> --as-of <timestamp>`, and `verify --ledger-dir <dir>`. Input JSON rejects duplicate keys and non-standard constants.
- Retrospective labels (`SUPPORTED`, `INVALIDATED`, `MIXED`, `NOT_TESTABLE`) remain descriptive. Evidence references are caller-supplied and not independently authenticated. The ledger does not infer a missed trade, calculate hypothetical P&L, change methodology rules or authorize execution.

Tests cover idempotency, hash tampering, cutoff reconstruction, closed review linkage and the CLI workflow.
