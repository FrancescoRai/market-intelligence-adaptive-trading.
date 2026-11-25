# A-116 / A-117 — Cost-integrated replay and partition metrics
## A-116 — Replay Lab cost integration
- Replay Lab v0.2 accepts either explicit costs in R or a per-setup `cost_spec` using A-114's assumption-driven estimator; inputs are mutually exclusive.
- Estimates retain their assumptions and are labelled estimate-only; they feed net-R replay outcomes.
- No broker-calibrated assumptions or FX conversion; inputs remain explicit.
## A-117 — Chronological partition metrics
- Evaluation helper reports train/validation/test metrics separately after A-115 chronological split.
- Metrics are descriptive-only; sample counts and limitations are reported, and test-set tuning is explicitly prohibited.
- No significance tests, confidence intervals or robustness testing; statistical validation remains NOT ESTABLISHED.
Tests authored, NOT EXECUTED. No local runtime, MT5, replay validation, broker calibration or execution enabled.
