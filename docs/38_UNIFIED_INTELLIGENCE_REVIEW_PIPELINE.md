# Unified Intelligence Review Pipeline — 0.1

## Purpose and safety boundary
This pipeline composes caller-supplied, frozen artifacts into a deterministic review report. It is not a market data adapter, strategy validator, risk certification or execution authorization. It never submits orders and always reports execution authorization false.

## Bundle schema
JSON root fields allowed:
- `as_of`: timezone-aware ISO-8601
- `decisions`: array of decision objects
- `scenarios`: array of scenario objects
- `forecasts`: array of frozen forecast records
- `risk_reviews`: map keyed by decision_id (optional, but linked decisions fail closed if absent)
- `operational_inputs`: operational audit arguments (optional)

## Python usage
```python
from market_intelligence.unified_intelligence_review_pipeline import run_review_bundle_file
result = run_review_bundle_file("review_bundle.json", "reports/reviews")
print(result["report"]["status"])
print(result["persistence"]["report_hash"])
```

## Report lifecycle
Reports are content-addressed by their hash and persisted as immutable JSON files. Repeating the same report is idempotent. A hash mismatch is rejected. The bundle file itself remains caller-managed and should be preserved with source provenance.

## Recovery checkpoint audit
```python
from market_intelligence.recovery_checkpoint_audit import audit_recovery_checkpoints
result = audit_recovery_checkpoints(state_paths=["state/run.json"])
```
Audit is read-only; it does not resume runs or repair state.

## Limitations / operational gates
- Caller-provided data only; no refresh.
- Missing linked risk/scenario/forecast blocks the gate.
- Review-only readiness is not paper/live readiness.
- Runtime pytest and broader integration validation remain required.
- Live execution and order submission remain disabled.


## CLI integration
The repository CLI exposes the review and checkpoint audit:

```bash
miat unified-review --bundle review_bundle.json --report-root data/review_reports
miat audit-recovery-checkpoints --paths checkpoint_paths.json --output checkpoint_audit.json
```

The checkpoint path argument file must be a JSON array of paths. Exit codes: 0 when the report is review-only-ready or audit passed; 2 when blockers/failed audit are reported; 1 for invocation or parsing errors. This does not enable trading.

## CI
A GitHub Actions workflow was added to install editable package + dev extras, run pytest, and run Ruff on `src` and `tests`. CI outcome remains pending until GitHub executes a workflow run.
