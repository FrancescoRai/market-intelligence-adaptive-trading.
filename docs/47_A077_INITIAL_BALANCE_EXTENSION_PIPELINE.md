# A-077 — CLI orchestration Initial Balance Extension

## Implementazione

Quando `analyze-features` produce una Initial Balance non vuota, il runtime calcola automaticamente le estensioni causali usando `measure_ib_extensions(initial_balance, frame, as_of=analysis_as_of)` con multipli predefiniti 0.5, 1.0, 1.5 e 2.0.

- output: `initial_balance_extensions.parquet`
- Evidence Graph: source `initial_balance_extensions`
- Market State: campo `initial_balance_extensions`, filtrato dal contratto causale
- report CLI: conteggio `initial_balance_extensions`
- nessun parametro configurativo aggiuntivo richiesto; configurazione IB e sessioni restano quelle già presenti.

## Limiti

Calcolo descrittivo su barre OHLC completate, per IB COMPLETE. Non inferisce acceptance/rejection, breakout valido, probabilità, trade o sizing. Nessun test/runtime eseguito in questa tranche.
