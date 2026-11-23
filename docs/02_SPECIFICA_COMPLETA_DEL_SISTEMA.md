# SPECIFICA COMPLETA DEL SISTEMA
Versione 0.3 — baseline funzionale da dettagliare nei contratti tecnici.

## 1. Prodotto
Ambiente personale di ricerca e supporto decisionale che integra mercato, macro, conoscenza metodologica, memoria storica e ricerca quantitativa. Deve spiegare evidenze, alternative, condizioni, invalidazioni e risultati. Non deve essere un generatore opaco di buy/sell.

## 2. Mercati e ambiente
Prima fase: XAUUSD e Nasdaq CFD; primo adapter MT5. Registrare broker, simbolo, specifiche contrattuali, timezone, sessioni, spread e caratteristiche dei dati. Risultati e caratteristiche non si trasferiscono automaticamente tra broker.

## 3. Ingresso e qualità dati
Acquisire OHLC/tick quando disponibili e dati macro da fonti autorizzate. Ogni record deve avere tempo evento, tempo ricezione, fonte, simbolo, timeframe, unità e qualità. Gestire buchi, duplicati, ritardi, correzioni e sessioni. Distinguere volume centralizzato, tick volume e proxy.

## 4. Analisi di mercato
Calcolare misure e descrittori multi-timeframe: trend, range, swing, volatilità, espansione/contrazione, sessioni, livelli e reazioni. Definizioni di BOS/CHoCH, liquidity sweep, OB, FVG, supply/demand, CRT, Wyckoff e altre metodologie devono essere esplicite e versionate. Un pattern non prova automaticamente attività istituzionale.

## 5. Macro e intermarket
Raccogliere eventi, attese, valori effettivi, revisioni, banche centrali, tassi nominali/reali, valute, indici e correlazioni. Le relazioni sono dinamiche e condizionali. Allineare i dati al momento in cui erano pubblicamente disponibili.

## 6. Conoscenza e metodologie
Catalogare fonti con autore, titolo, data, origine, affidabilità e versione. Estrarre concetti conservando conflitti e varianti. Le regole devono avere input, condizioni, output, invalidazione, timeframe, contesto e limiti. Separare descrizione, interpretazione e prova empirica.

## 7. Scenari e forecast
Ogni scenario contiene ID, mercato, data emissione, orizzonte, evento definito, trigger, invalidazione, assunzioni, evidenze, alternative, rischi, confidenza, versione modello e outcome. I forecast non si sovrascrivono. Probabilità numeriche vietate finché non esistono dataset e calibrazione adeguati.

## 8. Memoria
Conservare episodi, contesto, setup, scenari, decisioni, no-trade, esecuzioni simulate/reali e outcome. Le analogie storiche devono avere misure di similarità e limiti; evitare selezione dei soli casi favorevoli. Ricostruzioni point-in-time senza dati futuri.

## 9. Ricerca e validazione
Ogni idea entra come ipotesi falsificabile con protocollo definito prima del test. Registrare dataset, strumenti, periodo, parametri, benchmark, costi e metriche. Eseguire replay cronologico, controllare look-ahead, leakage, costi e ambiguità intrabar. Separare sviluppo, validazione e OOS. Misurare rendimento, drawdown, rischio di coda, stabilità, turnover, esposizione e sensibilità. Nessun singolo backtest autorizza live.

## 10. Agenti
Agenti specialistici producono analisi strutturate e indipendenti. L'orchestratore attiva analisi in base a eventi, registra fonti e dissensi e richiede revisioni. Non usa maggioranza e non trasforma output LLM in ordini. Calcoli e controlli critici restano deterministici.

## 11. Rischio ed esecuzione
Il Risk Engine verifica equity, rischio per trade, esposizione aggregata, limiti giornalieri, perdita massima, correlazioni, spread, slippage e stato sistema. Sizing basato sulle specifiche broker. Gestire ordini rifiutati, fill parziali, disconnessioni e riavvii. Default no-trade e kill switch. Il live richiede gate esplicito e revocabile.

## 12. Interfaccia
Mostrare stato dati, strumenti, timeframe, contesto, scenari alternativi, evidenze, dissensi, forecast precedenti, rischio, esperimenti e log. Distinguere visivamente fatto, misura, ipotesi e previsione; non occultare incertezza.

## 13. Qualità
Riproducibilità, auditabilità, determinismo dei componenti critici, modularità, testabilità, resilienza a disconnessioni, backup/restore verificabili, gestione errori, versionamento di dati/metodologie, osservabilità locale e protezione segreti.

## 14. Fasi
A. Chiusura documentale e risoluzione conflitti.  
B. Contratti, schemi, interfacce e criteri di accettazione.  
C. Data foundation read-only e storico locale.  
D. MIE e replay.  
E. KME e fonti metodologiche.  
F. Macro/historical intelligence e memoria.  
G. Scenari, forecast e orchestrazione agenti.  
H. Research/validation e report.  
I. Risk Engine in simulazione.  
J. Shadow/paper e solo successivamente valutazione separata del live.

Ogni passaggio richiede criteri di completamento e approvazione; nessuna fase successiva parte automaticamente.
