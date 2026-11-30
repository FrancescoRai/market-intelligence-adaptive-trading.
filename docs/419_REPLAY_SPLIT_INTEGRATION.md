# A419 — Replay Lab split integration and correction

Corrected a serialization issue introduced in the prior replay diagnostics wiring (literal escaped newline sequences in source were replaced with actual line breaks).

Replay Lab now accepts optional `split_manifest`, requires the manifest-only schema/status and nonempty periods, validates period timestamps, and assigns each setup's entry timestamp to exactly one period label/role. Inputs outside or ambiguously inside periods are rejected. The split manifest is included in the replay fingerprint and returned packet.

This assignment is metadata isolation scaffolding only: it does not automatically segregate candle paths or independently prove out-of-sample evaluation. Regressions authored but NOT RUN; runtime/backtests remain deferred.
