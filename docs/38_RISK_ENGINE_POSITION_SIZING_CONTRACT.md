# 38 — Deterministic Risk Engine: Position Sizing Contract

**Stato:** specifica tecnica iniziale per il solo calcolo deterministico della dimensione candidata. Non è un'autorizzazione a operare e non equivale al Risk Engine completo.

**Fonti normative:** `docs/00_MASTER_ARCHITECTURE.md` §4.I, §7, §10; `docs/06_RISK_TRADE_MANAGEMENT_EXECUTION_ENGINE_SOURCE.md` §3; `docs/17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md` §11–12.

## 1. Scopo e confini

Definire il primo nucleo quantitativo del Risk Engine: calcolare una dimensione candidata a partire da equity, budget di rischio approvato, distanza dello stop, valore monetario della variazione di prezzo e costi stimati.

Il componente:
- è deterministico, puro e indipendente da AI, agenti e metodologie;
- non legge direttamente MT5, database, file o rete;
- non invia, modifica o chiude ordini;
- non restituisce mai un'autorizzazione finale all'esecuzione;
- non sostituisce i controlli su margine, esposizione, drawdown, perdita giornaliera, correlazioni, spread e stato del conto.

L'output ammesso è esclusivamente una **candidate position size** oppure un esito di rifiuto/dati insufficienti. La parola `APPROVED` non deve essere usata da questo sottocomponente.

## 2. Input espliciti

Tutti i valori numerici devono essere finiti, tipizzati e accompagnati da unità e provenienza nel livello applicativo che costruisce la richiesta.

### Account snapshot
- `equity`: equity corrente, strettamente positiva.
- `account_currency`: valuta del conto.
- `observed_at`: timestamp dello snapshot.
- `freshness_status`: deve essere `FRESH`; UNKNOWN o STALE bloccano il calcolo.

### Risk policy
- `risk_fraction`: frazione di equity approvata dall'operatore, maggiore di zero e minore o uguale a 1.
- Nessun valore predefinito viene imposto dal motore.
- La policy deve avere ID/versione e validità temporale; una modifica non può essere introdotta dall'AI.

### Instrument snapshot
- `tick_size`: variazione minima di prezzo, strettamente positiva.
- `loss_tick_value_account_currency_per_lot`: perdita monetaria per un tick e un lotto, espressa nella valuta del conto.
- `volume_min`, `volume_max`, `volume_step`: vincoli broker, strettamente positivi e coerenti.
- `instrument_id`, broker/server/symbol e timestamp/provenienza.
- `contract_size` e le altre specifiche restano parte dello snapshot e dei controlli di coerenza; non devono essere usate per inventare un tick value mancante.

Il campo `loss_tick_value_account_currency_per_lot` è intenzionalmente più preciso del generico `tick_value`: il valore deve rappresentare il lato avverso alla posizione e deve essere già espresso nella valuta del conto. Se la fonte non fornisce un valore verificato con questa semantica, il motore restituisce `INSUFFICIENT_DATA`; non effettua conversioni valutarie implicite.

### Trade proposal
- `side`: LONG oppure SHORT.
- `entry_price`: prezzo atteso di ingresso eseguibile.
- `stop_price`: stop loss iniziale.
- `round_turn_cost_buffer_account_currency_per_lot`: buffer conservativo esplicito per costi non già inclusi nei prezzi, nella valuta del conto e per lotto.
- La stima dei costi deve dichiarare cosa include (commissioni, slippage e altri costi applicabili) per evitare doppio conteggio o omissioni. Se non è disponibile una stima utilizzabile, il calcolo è `INSUFFICIENT_DATA`.

## 3. Regole e formula

1. LONG richiede `stop_price < entry_price`; SHORT richiede `stop_price > entry_price`. In caso contrario la proposta è `REJECTED`.
2. Distanza stop: `stop_distance = abs(entry_price - stop_price)`.
3. Budget monetario: `risk_budget = equity × risk_fraction`.
4. Perdita stimata per lotto:

   `price_loss_per_lot = (stop_distance / tick_size) × loss_tick_value_account_currency_per_lot`

   `total_loss_per_lot = price_loss_per_lot + round_turn_cost_buffer_account_currency_per_lot`

5. Se uno degli input necessari non è noto, valido, finito, fresco o coerente, non viene calcolata una size.
6. Volume teorico: `raw_volume = risk_budget / total_loss_per_lot`.
7. Il volume viene sempre arrotondato per difetto sulla griglia broker ancorata a `volume_min`:

   `candidate = volume_min + floor((raw_volume - volume_min) / volume_step) × volume_step`

   Il massimo valido è il più grande valore della stessa griglia non superiore a `volume_max`. Non arrotondare mai verso l'alto.
8. Se `raw_volume < volume_min`, il trade è `REJECTED`: il lotto minimo supererebbe il budget.
9. Dopo il quantizing, ricalcolare la perdita monetaria stimata con il volume candidato. Se supera il budget per qualsiasi ragione numerica, rifiutare; non correggere aumentando o arrotondando il volume.
10. Usare aritmetica decimale per i calcoli monetari e per la griglia dei volumi; non affidarsi all'arrotondamento binario dei float.

Il cap `volume_max` non autorizza a utilizzare automaticamente il massimo: se la size teorica è maggiore del massimo, il risultato è limitato al massimo valido e deve indicare che il rischio effettivo stimato resta sotto il budget. Nessun incremento di size per utilizzare tutto il budget.

## 4. Output e stati

Output immutabile e versionato, contenente almeno:
- `status`: `SIZED_CANDIDATE`, `REJECTED` oppure `INSUFFICIENT_DATA`;
- `reason_codes` deterministici;
- ID/versione di policy e proposta;
- account/instrument snapshot references e timestamp;
- risk budget e valuta;
- stop distance, perdita stimata per lotto, volume teorico e volume candidato;
- perdita monetaria stimata al volume candidato e quota del budget utilizzata;
- volume min/max/step applicati;
- formula/versione del calcolo.

`SIZED_CANDIDATE` significa soltanto che il sizing matematico è stato calcolato. Il successivo Risk Gate deve ancora verificare almeno margine disponibile, rischio/esposizione delle posizioni aperte, rischio aggregato, limiti giornalieri, drawdown, limiti per strumento e correlazione, spread/costi, stato del conto, qualità/freschezza dei dati e coerenza della proposta. Soltanto il Risk Engine completo può emettere un esito di policy; l'Execution Engine resta separato.

## 5. Fail-closed e casi di rifiuto

Rifiutare o restituire dati insufficienti, senza fallback silenziosi, per:
- equity, tick size, tick value avverso, stop o cost buffer mancanti/non finiti/non validi;
- valuta del tick value diversa o non riconciliata con la valuta conto;
- snapshot stale, timestamp incoerenti o strumento non identificato;
- volume min/max/step incoerenti o griglia non rappresentabile;
- stop sul lato errato;
- volume minimo che supera il budget;
- perdita stimata non positiva/non finita o overflow;
- costi non stimabili o semantica dei costi non dichiarata.

Non trasformare UNKNOWN in zero, non assumere commissioni nulle e non inferire il tick value dal solo contract size senza un modello contrattuale e di conversione verificato.

## 6. Casi deterministici da coprire

- LONG e SHORT con stop valido e sizing simmetrico quando gli input lo consentono.
- Stop sul lato errato e stop coincidente con entry.
- Rischio percentuale mancante, zero, negativo o oltre il limite.
- Tick size/value mancanti, zero, negativi, non finiti o in valuta errata.
- Snapshot STALE/UNKNOWN.
- Cost buffer mancante, negativo o non finito.
- Volume teorico sotto il minimo: rifiuto senza forzare il minimo.
- Volume teorico tra due step: arrotondamento sempre per difetto.
- Volume massimo non allineato allo step: massimo valido sulla griglia.
- Verifica post-quantizing che la perdita non superi il budget.
- Riproducibilità: stessi input/versioni producono lo stesso output.
- Costi inclusi una sola volta e valuta coerente.
- Nessuna chiamata a MT5, nessun accesso a storage, nessun ordine.

I test saranno scritti prima dell'implementazione e non eseguiti senza autorizzazione esplicita.

## 7. Dipendenze e sequenza

Prima del runtime:
1. verificare la semantica reale di `trade_tick_value_loss` e la valuta restituita dal broker/MT5 per gli strumenti iniziali;
2. mappare i campi già acquisiti in `mt5_adapter.py` e `SQLiteStore`, senza presumere che il campo storico `tick_value` soddisfi il nuovo contratto;
3. definire il contratto completo di account snapshot, open positions e cost estimates;
4. completare i controlli Risk Gate e i limiti approvati dall'operatore;
5. scrivere test deterministici e reviewarli;
6. implementare il nucleo puro solo quando il gate documentale/runtime del progetto lo consente.

Questo documento non chiude A-015/A-016, non autorizza adapter metodologici, non modifica il Risk Policy e non autorizza operatività demo o reale.


## 8. Verifica statica del runtime attuale (24 novembre 2026)

La lettura di `mt5_adapter.py` e `storage.py` su `main` conferma che:
- `MT5Adapter.instrument_info()` recupera l'oggetto simbolo da `symbol_info`, ma non espone un contratto normalizzato per il tick value loss-side;
- `SQLiteStore.record_instrument()` persiste `trade_tick_size` e `trade_tick_value` generico, non `trade_tick_value_loss` e `trade_tick_value_profit`;
- `MT5Adapter.account_context()` espone valuta, broker/server, login e stato terminale, ma non equity, balance, free margin o margine usato;
- non esiste ancora un account snapshot versionato con timestamp/freshness e provenienza, né un registro delle posizioni aperte con rischio residuo.

Queste sono assenze osservate nel percorso runtime esaminato, non prove che ogni broker/strumento esponga gli stessi campi. Prima di estendere il contratto dati occorre verificare le proprietà effettivamente disponibili nell'API MT5 e la semantica per ogni simbolo. La persistenza deve distinguere il dato raw del broker dal valore normalizzato e non deve sovrascrivere uno dei due con l'altro.

**Conseguenza:** il position sizing non è implementabile in sicurezza usando soltanto i campi storage correnti. Il prossimo task data-contract, prima del motore di calcolo, è definire e acquisire in modo read-only: account snapshot (equity, balance, free margin, currency, observed_at), instrument risk specification (tick size, tick value loss/profit, valuta/unità, contract size, volume grid, observed_at) e open-position exposure snapshot. Non attivare ordini né modifiche MT5.


## 9. Contratto degli input snapshot

Il sizing dipende dai tre contratti definiti in `docs/39_RISK_INPUT_SNAPSHOTS_CONTRACT.md`:
- `AccountSnapshot`;
- `InstrumentRiskSnapshot`;
- `OpenPositionExposureSnapshot`.

Il Risk Engine deve usare esclusivamente snapshot immutabili, freschi, coerenti per broker/server/account scope e con skew temporale entro policy versionata. L'assenza di posizioni può essere dichiarata soltanto dopo query riuscita e completa; `positions_get() is None` è errore, non lista vuota. Una posizione senza stop non equivale a rischio zero.

Prima di implementare il sizing vanno acquisiti e normalizzati questi snapshot in modalità read-only. Pending orders e conversioni valutarie restano dipendenze separate.


## 10. Implementazione iniziale del candidate sizing (24 novembre 2026)

Creato `src/market_intelligence/risk_engine.py` con:
- dataclass immutabili `RiskPolicy`, `TradeProposal`, `PositionSizingResult`;
- funzione pura `calculate_candidate_position_size(account, instrument, policy, proposal)`;
- aritmetica Decimal, validazione freshness/quality e identità broker/server/account_scope;
- verifica esplicita valuta e unità del tick value loss-side;
- cost buffer esplicito per lotto, budget da equity × risk fraction;
- quantizzazione per difetto su griglia broker ancorata a volume_min e cap sul massimo valido;
- stati limitati a `SIZED_CANDIDATE`, `REJECTED`, `INSUFFICIENT_DATA`.

La funzione non legge posizioni aperte, margine, storage o MT5 e non approva/esegue ordini. La sua uscita è soltanto una size candidata: non sostituisce il Risk Gate completo. La policy freshness/skew e l'aggregazione dell'esposizione restano controlli esterni obbligatori prima di qualsiasi decisione.

Aggiunti casi deterministici in `tests/test_risk_engine.py` per LONG/SHORT, griglia, cap, budget insufficiente, stop errato, freshness, identità, valuta/unità, cost buffer e riproducibilità. Test NON ESEGUITI; nessun import/lint/CI.


## 11. Hardening runtime — policy validity e account scope (24 novembre 2026)

La prima implementazione ora richiede anche:
- RiskPolicy.account_scope, che deve coincidere con lo scope pseudonimo dell'AccountSnapshot;
- valid_from e valid_until timezone-aware; la finestra è semiaperta [valid_from, valid_until);
- TradeProposal.proposed_at timezone-aware; la policy deve essere valida all'istante della proposta;
- approval_reference non vuoto, conservato nell'output per tracciabilità.

Policy fuori finestra o associata a un account diverso → REJECTED. Timestamp/finestra mancanti o non validi e approval reference assente → INSUFFICIENT_DATA. Il riferimento di approvazione è un identificatore di audit fornito dal livello applicativo: questa slice non verifica firme digitali o autenticità della persona approvante.

PositionSizingResult conserva account scope, validità, approval reference e proposed_at insieme agli snapshot IDs. Test aggiunti per policy scaduta/non ancora valida, scope errato, approval reference assente e timestamp naive. Test NON ESEGUITI.

Questo hardening non amplia il candidate sizing a Risk Gate: esposizione aperta, pending orders, margine post-trade, daily loss, drawdown, correlazioni e freshness/skew TTL restano fuori dal modulo.
