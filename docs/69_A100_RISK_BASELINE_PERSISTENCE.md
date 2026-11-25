# A-100 — Persistenza baseline di rischio

## Obiettivo
Persistenza locale transazionale dei riferimenti daily-session e peak equity, con scope account e sessione UTC espliciti.

## Comportamento
- Session initialization è idempotente: una seconda chiamata non riscrive il baseline di apertura.
- Observations aggiornano il peak equity solo verso l'alto.
- Baselines sono isolate per account_scope e session_date_utc.
- Nessun reset implicito: il chiamante deve fornire una session date UTC verificata.
- Osservazioni senza baseline esistente falliscono.
- Equità positive, finite e timezone-aware sono richieste.
- SQLite WAL e BEGIN IMMEDIATE per scritture concorrenti.

## Limiti
Non è broker adapter, scheduler, guard integrator, order gateway o garanzia di recovery runtime. La correttezza temporale del session date e la fonte equity restano responsabilità del caller. Non è testato in esecuzione in questa milestone.

## File
- src/market_intelligence/risk_baseline_store.py
- tests/test_risk_baseline_store.py
