# A-149 — Replay transaction-cost input regression

Static review confirmed cost model convention: spread and slippage inputs are explicitly round-trip tick costs; commission is account-currency round-trip; all multiplied by tick value and volume. Risk denominator uses stop distance/tick size × tick value × volume. No costs are inferred from broker metadata; callers must not supply a separate spread deduction if already represented in costs_r.

Added regression cases: zero cost, invalid/zero metadata, negative inputs, nonfinite inputs and costs exceeding 1R (must remain visible, not silently capped). Test authored, NOT EXECUTED. Assumptions still need instrument/broker calibration.
