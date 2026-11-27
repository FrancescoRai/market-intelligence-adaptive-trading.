# A-304 — Forecast Outcome Evaluator (read-only)

## Capabilità
Nuovo `forecast_outcome_evaluator.py`:
- Scansiona il Forecast Ledger append-only.
- Filtra instrument e record FORECAST.
- Non valuta forecast prima della fine del loro horizon.
- Legge OHLC Parquet locali nel timeframe congelato nell'evaluation.
- Usa availability conservativa via timestamp della barra successiva.
- Seleziona l'ultima barra chiusa disponibile entro l'horizon end e al cutoff di valutazione.
- Applica il threshold operator congelato (gt/gte/lt/lte/eq).
- Produce candidati di outcome collegati a forecast ID, bar evidence e hash ID deterministico.
- Non scrive automaticamente nel ledger: output review-only, per prevenire mutazioni involontarie.

## Limiti
- Il test è una singola condizione di threshold, non performance, PnL o calibrazione.
- La disponibilità della barra è inferita dalla barra successiva osservata; feed discontinuo/sessioni richiedono attenzione.
- Candidati non persistiti; chiamata esplicita separata a record_outcome necessaria.
- Test e runtime non eseguiti.

Commit codice: `8f5d2bebb84fbce6b9c216b1a55577847ba83728`.


## 2026-11-27 — Explicit outcome persistence bridge
- Evaluator now exposes `persist_evaluated_outcomes(candidates=...)` to persist only caller-selected review candidates into the append-only Forecast Ledger.
- Persistence validates via existing ledger schema and immutable write semantics; no automatic persistence during evaluation.
- Regression tests for explicit persistence and incomplete candidate rejection authored (not run).
- Commits: source 1842f9f5edda50be53940a76993257b3bba4913d; tests 24936b4061bebf3832abdcb2566fb628f1b54fc3.

## 2026-11-27 — Range excursion evidence
- Evaluator adds observed OHLC excursion envelope over eligible closed bars through horizon cutoff: bar count, max_high, min_low, range_points. Does not imply directional MFE/MAE or profitability; direction-neutral range only.
- Missing high/low explicitly reports available=false.
- Regression test authored; not run.
- Commits: source 5c1fbd066142c6d2f0b9b41abbd84e3c07c2ac08; test a634cc5f959fe1da58312acb8e121010f6fd21ca.
