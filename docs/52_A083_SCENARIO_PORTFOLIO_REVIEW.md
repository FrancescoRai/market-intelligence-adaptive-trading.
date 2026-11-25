# A-083 — Revisione aggregata degli scenari

Nuovo `scenario_review.py` aggrega gli scenari configurati esistenti senza ordinarli o assegnare probabilità. Rende espliciti i conteggi per stato, i trigger/invalidation matched, copertura mancante, timeframe e orizzonte descrittivo.

Il controllo segnala conflitto quando più scenari sono contemporaneamente ACTIVE e richiede review quando la copertura è insufficiente, stati sconosciuti/non configurati o conflitti sono presenti. Il risultato è integrato nel briefing.

ACTIVE rimane esclusivamente corrispondenza delle condizioni configurate, non setup operativo, segnale, trade o autorizzazione.

Test aggiunti, NON ESEGUITI; nessuna runtime, CLI, replay, backtest, MT5 o live trading verificati.
