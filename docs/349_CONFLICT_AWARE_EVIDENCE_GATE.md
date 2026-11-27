# A349 — Conflict-aware evidence ledger gate

Mixed bullish/bearish ledger evidence is a normal market-information state, not a data-integrity fault. The cycle gate therefore treats MIXED as REVIEW_ONLY_INCOMPLETE (conflict remains visible for analyst review), while SYNTHESIZED passes and other statuses remain incomplete. This prevents directional disagreement from hard-blocking the review cycle. Regression test updated. Not executed remotely.
