# Multi-Instrument Operational Review
Compiles one integrated operational review per instrument at a shared,
timezone-aware information cutoff. Outputs deterministic instrument ordering,
per-symbol postures, blocker/warning counts, order-book counts and prioritized
operator actions. Duplicate instruments and malformed inputs are rejected.
An optional shared portfolio context is passed through but never treated as a
calculated cross-asset exposure measure. The aggregator never submits orders,
connects to brokers or enables live trading. Model invocation is opt-in.

## Batch CLI
`miat-multi-review batch.json --output batch-report.json`
Input JSON contains a common `as_of` and a `cycles` array. Use
`--invoke-model --model <name>` only for deliberate local-model analysis.
The model adapter accepts loopback HTTP endpoints only.


## Portfolio exposure completeness

When multi_asset_inputs includes portfolio_contract_inputs, the batch also requires complete evidence for open positions, MIATS paper orders/fills and broker pending orders. A blocked portfolio exposure defers shortlist selection and increments the batch LIMITED count; correlation completeness remains separately observable. The detailed contract is in PORTFOLIO_CONTRACT_EXPOSURE.md.
