# Paper Execution Engine — A407

## Scopo

Il motore simula localmente i fill di ingresso degli Order Intent persistiti nel journal SQLite. È un simulatore deterministico per ricerca e replay, non un adapter broker e non un'autorizzazione di trading.

## Flusso

1. Legge il journal ordini tramite una proiezione storica al timestamp di apertura della barra.
2. Considera solo ordini già nello stato PAPER_QUEUED, PAPER_OPEN o PAPER_PARTIAL all'apertura. Un ordine creato o messo in coda durante la barra non può sfruttarne il massimo/minimo precedente.
3. Applica un modello esplicito per MARKET_REVIEW, LIMIT_REVIEW, STOP_REVIEW e STOP_LIMIT_REVIEW.
4. Applica spread fisso in unità di prezzo, slippage in basis point sul prezzo di riferimento e commissione per unità.
5. Limita la quantità eseguita alla liquidità esplicita fornita nella barra. Non usa tick_volume come proxy di quantità eseguibile.
6. Registra accettazione, fill, no-fill, scadenza e rifiuto in un journal SQLite append-only con versionamento e hash chain.
7. Registra prima il fill in modo durevole e poi aggiorna il lifecycle ordini. Se il processo si interrompe tra le due operazioni, il replay dello stesso evento riallinea il lifecycle senza creare un secondo fill.

## Contratto input barra

Oggetto JSON con instrument, timeframe, source, open_time, close_time, open, high, low, close, available_quantity, available_quantity_source. bar_id è facoltativo; se assente viene derivato da strumento, timeframe e intervallo temporale. Se viene fornito e riutilizzato con contenuto diverso, il motore blocca.

OHLC sono interpretati come prezzi midpoint. available_quantity deve essere prodotto esplicitamente da un modello di liquidità o da una sorgente documentata; non è il tick volume e non è una promessa di fill del broker. I timestamp devono avere timezone e la barra deve essere chiusa.

## Modello di fill

- MARKET: apertura barra più mezzo spread e slippage avverso.
- LIMIT: fill al prezzo di apertura in caso di gap favorevole, altrimenti al limit quando il range lo tocca; il prezzo non viene peggiorato oltre il limite.
- STOP: trigger su high/low; un gap oltre il trigger usa il prezzo di apertura, quindi il costo peggiora in modo coerente.
- STOP-LIMIT: un trigger e un limite entrambi toccati intrabar non sono sufficienti se il percorso dei prezzi è ignoto; il fill viene rifiutato come ambiguo. Viene ammesso solo un caso già eseguibile all'apertura.
- Se la capacità disponibile è inferiore alla quantità residua, viene registrato un fill parziale; la parte residua resta PAPER_PARTIAL e può essere completata su barre successive.
- Gli ordini sono processati per created_at e intent_id, così la ripartizione della capacità è deterministica.
- Gli ordini scaduti entro la chiusura barra vengono esclusi conservativamente dall'intera barra se il momento intrabar della scadenza non è osservabile.

## CLI

Comando di elaborazione:
miat-paper-execution process-bar --orders-db .\data\order_intents.sqlite --journal-db .\data\paper_execution.sqlite --bar-json .\bar.json --spread 0.20 --slippage-bps 2 --commission-per-unit 0.01

Verifica journal:
miat-paper-execution verify --journal-db .\data\paper_execution.sqlite --intent-id intent-001

## Limiti deliberati

- PAPER_FILLED significa che il simulatore ha completato la quantità dell'intent, non che un broker abbia eseguito l'ordine.
- Sono modellati solo i fill d'ingresso. Gestione delle posizioni aperte, stop-loss/target, uscite parziali, PnL, conversione valuta dei costi e margin impact non sono ancora collegati a questo motore.
- Il modello OHLC non ricostruisce il percorso intrabar; i casi stop-limit ambigui vengono esclusi.
- Non sono implementati sizing, risk approval, MT5, invio ordini o live trading.
- Le suite sono state scritte ma non eseguite nel runtime Windows dell'utente.

## Verifiche previste

Test su idempotenza, replay parziale, gap limit/stop, stop-limit ambiguo, cutoff causale, scadenza, liquidità esplicita, hash-chain, recovery dopo interruzione e manipolazione del journal.


## Recovery dei confini di scrittura

Il simulatore recupera tre punti di interruzione:
1. journal ORDER_ACCEPTED scritto, Order Intent ancora PAPER_QUEUED: il retry riusa l'evento e completa PAPER_OPEN;
2. PAPER_OPEN persistito, ENTRY_FILL non ancora scritto: il retry riprende dalla versione già committata;
3. ENTRY_FILL scritto, lifecycle PAPER_FILLED/PAPER_PARTIAL non ancora aggiornato: il retry riconcilia la quantità dal journal e non duplica il fill.

L'evento di accettazione conserva il suo timestamp originale anche quando il recovery viene eseguito alla barra successiva. Un replay che rileva un evento lifecycle futuro o una policy costi diversa rispetto all'accettazione originale viene bloccato.
