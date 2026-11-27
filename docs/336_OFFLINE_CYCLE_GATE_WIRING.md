# A336 — Primo wiring di gate nella Offline Intelligence Cycle

## Obiettivo
Portare i componenti di qualità, freshness, lineage e Decision Packet validation da diagnostiche isolate a un'aggregazione consumata direttamente nel ciclo offline.

## Implementazione
- Aggiunta `evaluate_offline_cycle_gates` in `offline_intelligence_cycle.py`.
- Collega il Parquet inventory al Data Freshness Gate usando cutoff, timestamp ultimo bar e threshold conservative per M15/H1/H4/D1.
- Collega report di OHLC quality/context alle Source Quality Scorecard; espone check per timeframe e non attribuisce indipendenza al LOCAL_PARQUET.
- Consuma scenario candidate availability e lineage verification.
- Costruisce un decision packet candidato UNDECIDED e lo passa al Decision Packet Validator.
- Espone blockers e diagnostic gates nell'output del ciclo.
- Risk assessment resta NOT_ASSESSED e blocca: non vengono inventati account/equity/position snapshots o sizing.
- Execution/order/live flags restano false.

## Test
Creati test di integrazione del helper per:
1. dati freshness/quality/scenario/lineage validi ma blocco risk non valutato;
2. freshness stale e lineage invalid;
3. quality invalid e scenarios assenti.

Test authored, **non eseguiti**: in questa sessione manca il checkout/runtime Python del repository.

## Limiti
- Freshness thresholds sono default conservativi, non broker/session-calibrated.
- Il Parquet review usa l'ultimo timestamp nel partition inventory; non sostituisce la verifica del calendario di mercato e della chiusura bar.
- Gate di quality scorecard è una checklist engineering, non probabilità di affidabilità.
- Questa slice non produce trade candidate, sizing, backtest o paper execution.

## Prossimo P0
1. Runtime checkout ed esecuzione test baseline.
2. Verificare output del helper con real Parquet fixtures.
3. Integrare Risk Snapshot/explicit controls in modo causale, senza generare rischio da dati incompleti.
4. Colmare i mismatch di schema e consumare gate blockers downstream.
