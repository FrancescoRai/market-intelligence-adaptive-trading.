# A333 — Hardening dei gate freshness e portfolio risk

Data: 2026-11-27

## Implementato
- Portfolio Risk Gate: reject input boolean/non numerici/non finite, range equity/risk, percent budget oltre 1, tipi mapping, exposures e limiti per asset invalidi. Continua a non autorizzare execution.
- Data Freshness Gate: threshold per ogni required source obbligatorio, numerico finito e non negativo; threshold assente/invalido fail-closed. Missing, future e stale non passano. Flag di execution/order sempre false.
- Schema revision incrementata da 0.1.0 a 0.1.1 per entrambi.

## Test aggiunti
- Numeric robustness: NaN, Infinity, boolean, exposure non valido, limiti e range.
- Freshness: threshold assente, invalido, negative/nonfinite/boolean e timestamp futuro.

## Stato verifica
TESTS AUTHORED — NOT RUN. In questa sessione non è disponibile un checkout Python locale con installazione dipendenze per eseguire la suite. Nessuna validazione MT5 o runtime reale effettuata.

## Limiti
- Risk gate non calcola broker-specific margin, pip value, sizing da stop distance, correlation-aware portfolio risk o exposure in unità normalizzate; il gate resta una primitive budget.
- Freshness gate è un componente standalone e non è ancora wiring verificato nel ciclo decisionale end-to-end.
