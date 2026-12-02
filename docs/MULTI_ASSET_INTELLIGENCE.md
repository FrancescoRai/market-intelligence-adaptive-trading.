# Multi-Asset Intelligence
Composes the existing correlation-risk engine and opportunity-universe comparison
into one cutoff-aware cross-asset review artifact. Inputs include per-instrument
opportunity assessments, explicit stop-risk amounts, aligned return series and
their observation cutoff. Outputs include a correlation matrix, concentration
pairs and a cross-instrument review shortlist.

If correlation evidence is insufficient or any assessment is rejected for cutoff
mismatch, shortlist candidates are deferred rather than treating unknown
correlation as zero. Scores remain descriptive. No sizing, allocation, broker
access, order submission or live execution is provided.


## Portfolio contract exposure gate

The optional multi_asset_inputs.portfolio_contract_inputs is passed to the contract-normalized portfolio aggregator. It supports explicit FOREX and LINEAR_CFD models only. A complete open-position snapshot or explicit verified absence, paper order store and fill journal when paper lifecycle states exist (or explicit paper-order absence), and a complete broker pending-order snapshot (or explicit absence) are required. FX conversions require explicit fresh source-tagged snapshots.

Correlation completeness and portfolio exposure completeness are reported independently. If either is incomplete, the cross-asset opportunity review shortlist is deferred; the batch is LIMITED. Each exposure record retains its mark and contract-spec snapshot IDs. This gate does not calculate stop-risk, margin, VaR, PnL or sizing.
