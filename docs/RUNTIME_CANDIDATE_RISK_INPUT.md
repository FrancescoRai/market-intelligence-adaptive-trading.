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

The current loader rejects every non-empty `optional_controls` object because those values do not yet all have typed runtime loaders. It does not silently drop requested controls. In addition, the deterministic risk-to-shadow adapter requires complete statuses for account state, daily loss, drawdown, transaction cost, aggregate stop risk, projected margin, risk profile, circuit breaker and risk-reference store. Missing inputs leave the candidate gate blocked. This wrapper never approves a trade or enables broker submission.
