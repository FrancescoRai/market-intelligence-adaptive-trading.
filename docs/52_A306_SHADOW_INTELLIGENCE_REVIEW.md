# A-306 — Shadow Intelligence Review packet

## Implementazione
- `shadow_intelligence_review.py` compone l'Offline Intelligence Cycle, outcome evaluation candidati (non persistiti) e review degli outcome persistiti.
- Produce packet content-addressed con hash canonico; persistenza immutabile e verifica hash.
- Esplicita pending, candidate, outcome già registrati e conteggi unresolved.
- No automatic outcome persistence, paper order, broker connection or live execution.

## Limiti
- È un compositore offline/review-only, non un loop trading live.
- Outcome threshold review non è PnL, expectancy o calibration.
- Runtime e tests devono essere eseguiti localmente e non sono dichiarati verificati.
