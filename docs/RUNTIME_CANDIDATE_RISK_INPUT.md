# Runtime candidate-risk input bundle

The shadow runner's `--candidate-risk-inputs-json` accepts a strict wrapper, not raw Python objects. It reconstructs a typed, review-only input from a hash-verified broker snapshot package and the separately validated explicit risk controls.

```json
{
  "schema": "runtime-candidate-risk-input/0.1.0",
  "snapshot_package_path": "./risk-snapshot-package.json",
  "risk_controls_path": "./risk-controls.json",
  "expected_account_scope": "demo-account"
}
```

Relative paths resolve from the wrapper file. The snapshot package must pass its integrity hash, identity, quality, freshness and point-in-time checks. The controls file must use the strict `miat-explicit-risk-controls/1.0.0` contract and match the account scope.

The loader supports either an empty `optional_controls` object (core controls only) or a complete typed bundle. Partial bundles and unknown keys are rejected. A complete bundle contains `risk_profile`, `account_state_policy`, `daily_loss_policy`, `drawdown_policy`, `transaction_cost_policy`, `quote_snapshot`, `quote_max_age_seconds`, `aggregate_risk_limit`, `projected_margin_policy`, `candidate_margin_requirement`, `margin_calculation_basis`, `risk_reference_store_path`, `circuit_breaker_store_path`, and `capture_daily_baseline_if_missing`. Policy objects have strict keys; values are converted to typed Decimal/policy objects. The quote must be valid, fresh, received no later than the decision cutoff, within its configured maximum age, and match the account/broker/server identity.

Persistent circuit-breaker and risk-reference records are read as of the decision timestamp. The full ledgers are integrity-checked, and later records are excluded. Capturing a missing daily baseline is permitted only from an account snapshot received by the decision cutoff. These controls are still review-only and depend on correctly sourced and approved input data.

The deterministic risk-to-shadow adapter requires complete statuses for account state, daily loss, drawdown, transaction cost, aggregate stop risk, projected margin, risk profile, circuit breaker and risk-reference store. Missing inputs leave the candidate gate blocked. Pending-order exposure is not yet incorporated into portfolio exposure, and the complete operational pipeline has not passed readiness acceptance. This wrapper never approves a trade or enables broker submission.
