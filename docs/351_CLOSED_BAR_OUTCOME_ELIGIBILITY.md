# A351 — Closed-candle forecast outcome eligibility

Outcome tracker now uses timeframe durations to require a future bar's opening timestamp plus timeframe duration to be at or before evaluation cutoff. A candle still forming at cutoff is excluded, preventing a partial bar from being scored as closed. Supported durations include M1/M5/M15/M30/H1/H4/D1/W1; unsupported timeframe yields unsupported horizon/reference status. Regression authored, NOT RUN. Live execution remains disabled.
