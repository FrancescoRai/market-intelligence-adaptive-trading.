# Functional tranche — deterministic risk and no-trade gate

## Risk sizing module
Added a deterministic position-size calculator using equity, risk fraction, stop distance, point/unit value, step rounding, optional costs, min/max quantity and a risk-fraction cap. The calculation fails closed on invalid inputs, zero stop distance, under-minimum quantity or configured risk cap breach. It returns a structured result and is not connected to execution.

## No-trade gate
Added an explicit, fail-closed gate requiring confirmed data quality, risk approval, scenario validity, acceptable spread, freshness and evidence consistency. Missing/unknown inputs block. Additional blockers can be passed in. A clear gate returns ELIGIBLE_FOR_REVIEW only and execution authorization remains false.

## Tests
Tests authored for size calculation, step rounding, caps, costs, invalid inputs, fail-closed cases and gate blockers. Tests not executed in this environment.

## Limitations
- Contract/point value and account-currency conversion are caller-supplied; instrument/broker metadata integration remains needed.
- This is a sizing primitive, not full portfolio risk, margin, correlated exposure or drawdown control.
- No trade gate has no automated thresholds and depends on correctly supplied assessments; it is an explicit gate contract, not complete market analysis.
