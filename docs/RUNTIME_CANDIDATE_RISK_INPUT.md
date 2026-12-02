# Runtime candidate-risk input bundle

The shadow runner's `--candidate-risk-inputs-json` accepts a strict wrapper, not raw Python objects. It reconstructs a typed, review-only input from a hash-verified broker snapshot package and the separately validated explicit risk controls.

```json
{
  "schema": "runtime-candidate-risk-input/0.2.0",
  "snapshot_package_path": "./risk-snapshot-package.json",
  "risk_controls_path": "./risk-controls.json",
  "expected_account_scope": "demo-account"
}
```

Relative paths resolve from the wrapper file. The snapshot package must pass its integrity hash, identity, quality, freshness and point-in-time checks. The controls file must use the strict `miat-explicit-risk-controls/1.0.0` contract and match the account scope.

The loader supports either an empty `optional_controls` object (core controls only) or a complete typed bundle. Partial bundles and unknown keys are rejected. A complete bundle contains `risk_profile`, `account_state_policy`, `daily_loss_policy`, `drawdown_policy`, `transaction_cost_policy`, `quote_snapshot`, `quote_max_age_seconds`, `pending_order_snapshot`, `pending_order_max_age_seconds`, `risk_snapshot_max_age_seconds`, `risk_snapshot_max_skew_seconds`, `aggregate_risk_limit`, `projected_margin_policy`, `candidate_margin_requirement`, `margin_calculation_basis`, `risk_reference_store_path`, `circuit_breaker_store_path`, and `capture_daily_baseline_if_missing`. Policy objects have strict keys; values are converted to typed Decimal/policy objects. Quote, account, instrument, exposure, pending-order, and margin-evidence snapshots must be valid, fresh, received no later than the decision cutoff, within configured age, and within configured observation-time skew. Identity must match the account/broker/server scope.

Aggregate stop-risk admission accepts a verified empty pending-order snapshot or fully described BUY/SELL LIMIT orders. Each active limit order must provide a unique order ID, instrument, limit price, protective stop, remaining quantity, observed time, source, and snapshot ID. Risk is computed from limit-to-stop distance and verified instrument tick-loss in account currency, then included with open-position and candidate risk against the configured cap. Stop, stop-limit, market, and other order types remain blocked: this calculator does not bound gap or eventual fill-price risk for them. The loader does not infer a zero-order state from a missing snapshot or empty unverified list.

`candidate_margin_requirement` is a `broker-margin-estimate/0.1.0` object with explicit amount and account currency, instrument, side, quantity, account/broker/server identity, observed/received timestamps, source, snapshot ID, quality/freshness, and calculation basis. The estimate must match the proposal and account identity, be visible by cutoff and within snapshot age/skew, and its quantity must equal deterministically sized candidate volume. The runtime packet retains the source and snapshot ID. This validates the evidence contract and binding; it does not independently authenticate the named source or establish the broker's margin formula.

Persistent circuit-breaker and risk-reference records are read as of the decision timestamp. The full ledgers are integrity-checked, and later records are excluded. Capturing a missing daily baseline is permitted only from an account snapshot received by the decision cutoff. These controls are still review-only and depend on correctly sourced and approved input data.

The deterministic risk-to-shadow adapter requires complete statuses for account state, daily loss, drawdown, transaction cost, aggregate stop risk, projected margin, risk profile, circuit breaker and risk-reference store. Missing inputs leave the candidate gate blocked. Stop-risk for non-limit pending orders, verified broker-calibrated margin, representative source-backed runs, and full operational acceptance remain open. This wrapper never approves a trade or enables broker submission.
