# A-080 — Market Briefing integrato

Il comando `analyze-mtf` assembla ora un briefing leggibile da dati già prodotti: copertura timeframe, direzioni strutturali senza voto, regime, contesto storico, grafo evidenze, scenari configurati e applicabilità metodologica.

Output dedicato: `market_briefing.json`, accanto al `multi_timeframe_context.json`. Il briefing viene anche incorporato nel contesto multi-timeframe e il riepilogo CLI espone stato e percorso.

Il briefing non crea evidenze, non inferisce una direzione, non assegna probabilità e non autorizza operazioni. Contrasti, copertura incompleta e limiti rimangono espliciti.

Test `tests/test_market_briefing.py` aggiunti, NON ESEGUITI. Nessuna CLI, import, runtime, backtest, MT5 o operazione live eseguita in questa tranche.
