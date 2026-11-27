# A334 — Decision Packet Validator hardening

- Validator aggiornato a schema 0.1.1.
- Validazione timestamp as_of ISO timezone-aware.
- Probability validation ora respinge boolean, NaN, Infinity e fuori range.
- Scenarios richiedono lista non vuota di oggetti.
- Validazione esplicita flags execution_authorized, order_submission_allowed, live_trading_enabled.
- Test ampliati per timestamp, scenarios, risk, probabilities, NO_TRADE reason e execution flags.
- Test authored; non eseguiti in ambiente runtime in questa sessione.
- Il validator resta una validazione strutturale; non sostituisce gates collegati, risk engine, broker checks o integrazione end-to-end.
