# Runtime portfolio stop-risk review input

`runtime-shadow-batch --portfolio-risk-input-json <file>` connects the per-symbol shadow candidates to the existing deterministic portfolio shortlist and budget review. The JSON is an operator-supplied review input; its presence does not authenticate a broker source or authorize orders.

## Envelope

The file must use `runtime-portfolio-risk-review-input/0.1.0` and the exact batch `as_of`. The top-level `portfolio_snapshot_id` and `account_scope` bind every instrument entry to the same account snapshot. Duplicate JSON object keys and nonfinite numeric constants are rejected.

```json
{
  "schema_version": "runtime-portfolio-risk-review-input/0.1.0",
  "as_of": "2026-12-02T10:00:00Z",
  "portfolio_snapshot_id": "account-risk-20261202-1000",
  "account_scope": "broker/server/account-123",
  "account_currency": "USD",
  "risk_inputs": {
    "EURUSD": {
      "as_of": "2026-12-02T10:00:00Z",
      "portfolio_snapshot_id": "account-risk-20261202-1000",
      "account_scope": "broker/server/account-123",
      "source": "validated-account-risk-snapshot",
      "observed_at": "2026-12-02T09:59:30Z",
      "max_snapshot_age_seconds": 120,
      "equity": 10000,
      "open_risk": 80,
      "proposed_risk": 35,
      "max_risk_fraction": 0.01,
      "max_total_risk_fraction": 0.03
    }
  }
}
```

`equity`, `open_risk`, `proposed_risk`, and all limits must use the same account currency. The snapshot ID, scope, source, observation time, age policy, equity, existing open risk, and total risk cap must agree across the selected candidates. The candidate risk input itself may have a different per-trade fraction and proposed stop-risk.

Each runtime candidate's proposed stop-risk must exactly match `risk_review.sizing.estimated_loss_at_candidate`; its account currency, account snapshot ID and policy account scope must match the envelope. This prevents a caller from lowering the loss amount in the budget file or crossing account identity to manufacture a pass. The engine walks the deterministic shortlist in rank order. It starts with the supplied open risk, adds each passing candidate's proposed stop-risk to the reserved amount, and tests later candidates against that increased amount. A blocked candidate reserves nothing. Inconsistent or stale snapshot identity fails closed. Passing this stop-risk review does not imply full portfolio admission.

## Optional complete exposure gate

The envelope may also include `portfolio_contract_inputs`, accepted by `build_portfolio_contract_exposure`. It must include the same `portfolio_snapshot_id`, `account_scope`, and `account_currency`; the contract exposure checks instrument specs, marks, open positions, pending paper/broker orders and FX evidence. If it is absent, budget results remain `REVIEW_ONLY_ACCOUNT_GATE_NOT_SUPPLIED`. If present but incomplete, the risk review is deferred or blocked.

Paths for `order_intent_store_path` and `paper_execution_journal_path` are resolved relative to this JSON file unless absolute. The underlying ledger reads remain read-only during exposure reconstruction.

## Example command

```powershell
python -m market_intelligence runtime-shadow-batch `
  --symbols EURUSD,GBPUSD `
  --as-of 2026-12-02T10:00:00Z `
  --checkpoint .\state\shadow-batch-checkpoint.json `
  --portfolio-risk-input-json .\config\portfolio-risk-review.json `
  --output .\reports\shadow-batches
```

The output contains separate fields for cross-asset shortlist and `portfolio_risk_admission`. The runtime portfolio bridge aggregates the selected candidates' stop-risk and, when every selected candidate has a passing projected-margin review, their candidate margin requirements in shortlist order. Each margin estimate must cite the same portfolio snapshot ID, account scope, account currency, current margin, free margin, policy thresholds, and calculation basis. A later candidate is blocked if the cumulative reservation breaches either margin threshold; a blocked candidate reserves neither stop-risk nor margin. Missing or incoherent configured margin evidence blocks the aggregate margin review. The admission object reports `portfolio_margin_consistency` as `PASS`, `BLOCKED`, or `NOT_CONFIGURED`.

Margin aggregation uses the candidate risk packet's serialized `projected_margin_policy` and `projected_margin_review`. It checks estimate provenance, baseline arithmetic, and implied margin level before reserving amounts. When daily-loss review is configured for any selected candidate, all selected candidates must carry passing reviews using the same session baseline, current snapshot, account currency, and policy. Existing daily loss is reconstructed from baseline/current equity; each candidate's exact linked stop-risk is then reserved in shortlist order against the smaller of the fractional and absolute loss caps. Incomplete or inconsistent daily-loss evidence blocks the aggregate review. The admission reports `portfolio_daily_loss_consistency` as `PASS`, `BLOCKED`, or `NOT_CONFIGURED`.

These reviews do not authenticate broker evidence and remain review-only. Orders are not generated or submitted; live trading stays disabled.
