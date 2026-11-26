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
