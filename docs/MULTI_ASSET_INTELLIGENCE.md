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
