# A-187 — Forecast pipeline orchestrator
A staged orchestrator coordinates explicit local inputs: freeze jobs (review/template JSON pairs), outcome jobs (forecast ID + CSV archive + evaluated_at), lifecycle inventory and analytics. Jobs are isolated where applicable. Paths in configuration are relative to the config file unless absolute. Report carries a deterministic fingerprint/report ID for its computed contents, though the as_of cutoff is supplied or defaults to wall clock.

CLI: `miat run-forecast-pipeline --config pipeline.json [--as-of ISO] [--output report.json]`

Example:
```json
{"freeze_jobs":[{"review":"reviews/review.json","template":"templates/template.json"}],"outcome_jobs":[{"forecast_id":"fc_example","bars_csv":"bars/XAUUSD_M15.csv","evaluated_at":"2026-11-26T15:00:00Z"}],"as_of":"2026-11-26T15:00:00Z"}
```
No acquisition, risk approval or execution. Static review only; tests authored, not executed.
