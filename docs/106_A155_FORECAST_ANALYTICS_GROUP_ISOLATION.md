# A-155 — Isolamento dell'aggregazione Forecast Quality

Review statica ha rilevato che il report aggregava forecast con stessa tipologia, scenario ID e regola di valutazione anche se appartenevano a strumenti o timeframe diversi. Ciò poteva produrre frequenze descrittive non confrontabili.

- Il grouping ora include `instrument` e `timeframe` come dimensioni obbligatorie.
- Le dimensioni sono esposte nel gruppo aggregato.
- Aggiunto test di regressione per tre gruppi distinti (NAS100/MULTI, XAUUSD/MULTI, NAS100/H1).
- I valori restano frequenze osservate descrittive; non sono probabilità predittive, calibrazione o performance finanziaria.
- Test aggiunti, NON ESEGUITI; verifica runtime bloccata dall'assenza del runtime locale collegato.
