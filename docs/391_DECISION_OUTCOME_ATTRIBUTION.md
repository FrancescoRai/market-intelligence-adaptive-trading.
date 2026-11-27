# A391 — Shadow Decision Outcome Attribution

Added `decision_outcome_attribution.py` to score historical shadow-decision direction against closed future observations by timeframe and configurable bar horizons. It preserves immature observations, filters decisions after the cutoff, and reports skipped records explicitly.

This is not fill, trade, profitability, or execution attribution. The function requires explicit decision reference price and timeframe. It deliberately remains a research utility until persistence/read-back of historical decision records is connected in a future integration tranche.

Tests authored, not run. Execution and live trading disabled.
