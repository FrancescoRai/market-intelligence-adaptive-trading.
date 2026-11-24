# 41 — Risk Gate: Portfolio Exposure & Pre-Trade Admission Contract

**Stato:** contratto architetturale; NON implementato.  
**Dipendenze:** docs/00, docs/06, docs/17, docs/38, docs/39, docs/40.  
**Gate:** docs/17 §32.4 resta NON CHIUSO. Questo documento non autorizza modifiche runtime, adapter, test eseguiti, MT5 o ordini.

## 1. Scopo

Definire il livello deterministico che valuta una proposta già dimensionata dal candidate position sizing rispetto al rischio complessivo del conto. Il Risk Gate è distinto da:
- Market Intelligence e metodologia, che producono scenari/proposte;
- Candidate Position Sizing, che calcola soltanto una size teorica;
- Execution Engine, che in futuro gestirà richieste, ordini, fill, modifiche e riconciliazione.

Il Gate non deve interpretare segnali, modificare la size per discrezione, assumere dati mancanti o inviare ordini. Deve produrre un esito spiegabile, riproducibile e legato agli snapshot e alle policy esatte utilizzate.

## 2. Esiti ammessi

Il Risk Gate non usa il termine `APPROVED`. Stati proposti:

- `ELIGIBLE_FOR_EXECUTION_REVIEW`: tutti i controlli richiesti dalla policy risultano soddisfatti per gli input acquisiti. Non è autorizzazione a inviare un ordine; l'Execution Engine deve ancora applicare controlli operativi e richiedere l'autorizzazione prevista.
- `BLOCKED`: una regola hard-limit è violata oppure è presente una condizione che la policy definisce bloccante (es. posizione esistente senza stop).
- `INSUFFICIENT_DATA`: un dato richiesto è assente, stale, parziale, incoerente o non verificabile. Nessun fallback.
- `HUMAN_REVIEW_REQUIRED`: caso non decidibile in modo deterministico, conflitto o eccezione esplicitamente delegata a un operatore. Non è un via libera.

L'esito è accompagnato da reason codes ordinati, misure osservate, limiti applicati, policy ID/version, snapshot IDs e calculation version. Un risultato non può essere riutilizzato dopo la scadenza della freshness policy o dopo una variazione degli input.

## 3. Input obbligatori

### 3.1 Candidate sizing e proposta

- `PositionSizingResult` con stato `SIZED_CANDIDATE`;
- `TradeProposal` originale, con simbolo, lato, entry, stop, cost buffer e proposta ID;
- risk policy versionata e approvata dall'operatore;
- account e instrument snapshots esatti referenziati dal sizing.

Qualsiasi sizing `REJECTED` o `INSUFFICIENT_DATA` blocca la valutazione ulteriore. Non ricalcolare o alterare silenziosamente il volume.

### 3.2 Account snapshot

Richiede snapshot `VALID`, `FRESH`, coerente per broker/server/account_scope, con:
- equity, balance, account currency;
- margin_used, margin_free, margin_level_percent;
- observed_at e received_at;
- freshness e qualità.

La sola margin_free corrente non rappresenta il margine libero dopo l'apertura proposta. Non è sufficiente per il controllo pre-trade.

### 3.3 OpenPositionExposureSnapshot

Richiede query `SUCCESS`, coverage `COMPLETE`, freshness `FRESH`, e coerenza account/broker/server. `positions_get() = None` o coverage PARTIAL restituisce INSUFFICIENT_DATA.

Per ogni posizione:
- ticket/symbol/side/volume/price_open;
- stop_loss_status e stop_loss;
- strumento snapshot valido e fresco;
- valuta/unità loss-side tick value riconciliata con la valuta conto;
- costi residui o regola verificata per evitare omissioni/doppio conteggio;
- semantica netting/hedging e timestamp.

Una posizione senza stop (`NOT_SET`), con stop sul lato errato, volume/prezzo mancanti o specifica strumento non verificata non può essere ignorata né trattata come rischio zero. In assenza di una policy esplicita più restrittiva, blocca nuove esposizioni con `BLOCKED`; se la condizione è ambigua, `HUMAN_REVIEW_REQUIRED`.

### 3.4 Instrument snapshots per tutti i simboli

Non basta lo snapshot dello strumento della proposta. Occorre uno snapshot valido/fresco per ogni simbolo delle posizioni aperte e della proposta. Tutti i valori di perdita devono essere espressi nella valuta del conto oppure accompagnati da un conversion snapshot point-in-time verificato. Nessuna conversione implicita.

### 3.5 Pending orders

Le posizioni aperte non rappresentano l'intera esposizione potenziale. Prima di emettere `ELIGIBLE_FOR_EXECUTION_REVIEW` occorre un `PendingOrderExposureSnapshot` distinto, completo e fresco, con:
- identificativo ordine, simbolo, lato, volume residuo;
- tipo ordine e trigger/limit price;
- stop associato e condizioni di attivazione;
- stato, scadenza, timestamp e account scope;
- regole di aggregazione per ordini OCO/bracket e ordini parzialmente eseguiti.

Se il sistema non acquisisce gli ordini pendenti, il Gate deve restituire INSUFFICIENT_DATA. Non assumere che siano zero.

### 3.6 Margine incrementale

Per la proposta serve una stima del margine incrementale e del margine post-trade, derivata da una fonte/metodo verificato per broker, simbolo, lato, volume, prezzo e valuta conto:
- `projected_margin_required`;
- `projected_margin_after_trade` o `projected_margin_free_after_trade`;
- `projected_margin_level_percent`, se disponibile;
- source/API, observed_at, account/symbol/side/volume e versione del metodo.

Non calcolare il margine da leverage nominale o contract_size con una formula generica. Le regole possono variare per strumento, modalità di calcolo, valuta, hedging e broker. Se non è disponibile una stima verificata, il Gate è INSUFFICIENT_DATA. Un futuro adapter può valutare un'API broker read-only dedicata, ma nessuna chiamata viene autorizzata da questo documento.

### 3.7 Daily loss e drawdown

Richiedono un ledger point-in-time separato, non ricostruibile dal solo account snapshot:
- P&L realizzato della giornata nella timezone/calendario di policy;
- P&L non realizzato corrente;
- commissioni, swap e costi inclusi una sola volta;
- equity high-water mark e drawdown corrente;
- reset boundary e trading-day calendar versionati;
- operazioni/depositi/prelievi e loro trattamento esplicito.

Se il ledger non è completo, coerente e verificabile, il Gate è INSUFFICIENT_DATA. Non assumere reset a mezzanotte locale o UTC senza policy esplicita.

## 4. Policy esplicita e versionata

La policy deve essere approvata da un operatore e immutabile per ogni valutazione. Campi minimi:
- `max_risk_per_trade_fraction`;
- `max_total_open_stop_risk_fraction`;
- `max_total_risk_including_pending_fraction`;
- `max_symbol_risk_fraction`;
- `max_open_positions`;
- `max_pending_order_risk_fraction`;
- `minimum_margin_free_after_trade`;
- `minimum_margin_level_after_trade_percent`;
- `max_daily_loss_fraction`;
- `max_drawdown_fraction`;
- `max_snapshot_age_seconds` per classe snapshot;
- `max_snapshot_skew_seconds`;
- trading day calendar/timezone;
- netting/hedging aggregation rules;
- comportamento hard-block per stop assente, dati parziali e conflitti.

Nessun valore numerico viene scelto o preimpostato dall'AI. Se una soglia è assente o non versionata, il Gate restituisce INSUFFICIENT_DATA. Policy diverse per account o ambiente devono avere scope esplicito.

## 5. Calcoli minimi

### 5.1 Rischio residuo di una posizione esistente

Per una posizione con stop valido e specifica strumento riconciliata:

`stop_distance_i = |price_open_i - stop_loss_i|`

`loss_per_lot_i = (stop_distance_i / tick_size_i) × loss_tick_value_i`

`position_stop_risk_i = loss_per_lot_i × volume_i + residual_cost_i`

Il termine costi deve avere unità e semantica esplicite. Se già incluso in un campo P&L o nella stima, non sommarlo di nuovo. Se il costo residuo non è quantificabile e la policy lo richiede, INSUFFICIENT_DATA.

Questo è rischio condizionato all'esecuzione dello stop, non perdita massima garantita: gap, slippage, illiquidità, stop execution e market closure possono produrre perdite superiori. Il Gate deve dichiarare tale limite.

### 5.2 Rischio della proposta

Usare `estimated_loss_at_candidate` dal sizing, senza ricalcolare o modificare la size. La proposta deve mantenere lo stesso proposal ID, snapshot ID, policy version e calculation version. Un mismatch è BLOCKED o INSUFFICIENT_DATA secondo la natura del conflitto.

### 5.3 Aggregazione

- `open_stop_risk = sum(position_stop_risk_i)` per tutte le posizioni valutabili;
- `pending_order_risk` calcolato secondo scenari di attivazione e regole OCO/partial fill; non sommare in modo ingenuo ordini mutuamente esclusivi e non compensarli senza prova;
- `projected_total_risk = open_stop_risk + pending_order_risk + proposed_risk`, salvo policy di netting/hedging più restrittiva e formalizzata;
- `projected_symbol_risk` aggrega esposizioni sul simbolo esatto e le eventuali classi/cluster cross-symbol soltanto se definite nella policy;
- percentuali riferite a equity dello stesso account snapshot, con unità e valuta coerenti.

La correlazione tra strumenti non deve essere trattata come compensazione automatica. Prima versione: aggregazione conservativa, senza netting cross-symbol. Un future portfolio risk model dovrà essere versionato e validato separatamente.

### 5.4 Margine e limiti giornalieri

Il Gate confronta i valori post-trade forniti da un margin estimator verificato con le soglie policy. Il daily loss e il drawdown sono confrontati con ledger e high-water mark verificati. Non derivare questi valori da P&L corrente o margin_free corrente se il dato richiesto non è presente.

## 6. Controlli e priorità di esito

Ordine di valutazione deterministico:
1. identità, integrità e lineage di proposta, sizing, snapshot e policy;
2. freshness e skew di tutti gli snapshot;
3. completezza posizioni e ordini pendenti;
4. validità stop e valutabilità di tutte le esposizioni;
5. rischio per trade, simbolo, totale e pending;
6. margine post-trade;
7. daily loss e drawdown;
8. limiti di numero posizioni e restrizioni operative;
9. eventuali conflitti o eccezioni umane.

Regole:
- una hard-limit violation produce BLOCKED anche se esistono altri dati insufficienti;
- in assenza di violazioni note ma con dati richiesti mancanti, INSUFFICIENT_DATA;
- eccezioni non codificate o conflitti di semantica producono HUMAN_REVIEW_REQUIRED;
- solo se tutti i controlli richiesti sono completi e soddisfatti si produce ELIGIBLE_FOR_EXECUTION_REVIEW.

L'esito non è una garanzia di fill, prezzo o perdita massima.

## 7. Output auditabile

Output immutabile:
- gate decision ID e calculation version;
- status e reason codes;
- proposal ID, sizing result identity/version;
- risk policy ID/version;
- account, instrument, open-position, pending-order, margin e daily-ledger snapshot IDs;
- observed_at e freshness per ciascun input;
- rischio aperto, pending, proposto, aggregato e per simbolo;
- margine post-trade e soglie applicate;
- daily loss, drawdown e soglie;
- elenco controlli PASS/BLOCKED/UNKNOWN;
- timestamp valutazione.

Nessun output deve contenere credenziali o login account. La decisione storica deve essere ricostruibile dagli ID esatti e dalle versioni, non dallo stato più recente.

## 8. Test deterministici da scrivere dopo la chiusura del gate

- tutte le classi snapshot stale, partial, invalid e skew oltre soglia;
- positions query ERROR distinta da SUCCESS/zero;
- stop assente, stop errato, volume/prezzo mancanti;
- strumento mancante per un simbolo aperto;
- tick currency mismatch e conversion snapshot mancante/stale;
- rischio posizione, simbolo e portafoglio;
- pending orders singoli, OCO, partial fill e scenari mutuamente esclusivi;
- margine post-trade insufficiente, estimator assente/stale/mismatch;
- daily loss e drawdown oltre soglia, reset calendar e timezone;
- max positions e max symbol risk;
- hard block prioritario rispetto a missing data;
- idempotenza e riproducibilità della stessa valutazione;
- lineage mismatch tra sizing, proposta e snapshot;
- nessuna chiamata a execution/MT5 order APIs.

Test soltanto scritti e revisionati; esecuzione subordinata ad autorizzazione esplicita.

## 9. Gap runtime osservati

Alla data della specifica:
- esistono AccountSnapshot, InstrumentRiskSnapshot e OpenPositionExposureSnapshot normalizzati;
- `MT5Adapter.read_risk_snapshots()` acquisisce account, posizioni e strumenti in sola lettura, ma assegna freshness UNKNOWN;
- OpenPosition non contiene commission, costo residuo, margin impact o dati sufficienti per stimare ogni rischio completo;
- non esiste PendingOrderExposureSnapshot;
- non esiste un margin estimator versionato e verificato;
- non esiste daily P&L/high-water-mark ledger;
- non esiste una Risk Gate Policy persistita e approvata;
- la persistenza snapshot è soltanto specificata in docs/40 e A-015 non è validato;
- il candidate sizing è un sottocomponente separato e non è un Gate.

Conseguenza: oggi non è possibile emettere in modo legittimo `ELIGIBLE_FOR_EXECUTION_REVIEW`. In assenza dei nuovi input il comportamento corretto è INSUFFICIENT_DATA o BLOCKED secondo le condizioni osservate.

## 10. Sequenza di realizzazione

1. Review e approvazione documentale complessiva secondo docs/17 §32.4.
2. Specificare PendingOrderExposureSnapshot e acquisizione read-only.
3. Specificare margin estimator e verificare semantica broker/simbolo.
4. Specificare daily risk ledger e trading-day policy.
5. Formalizzare Risk Gate Policy, soglie e ownership umana.
6. Definire il Risk Gate decision record e lineage.
7. Scrivere test deterministici e failure cases.
8. Soltanto dopo chiusura formale del gate, implementare il Risk Gate puro.
9. Integrare read-only acquisition e persistenza solo dopo i rispettivi gate e test autorizzati.
10. Execution Engine rimane separato e non viene implementato da questo contratto.

**Stato finale:** Risk Gate runtime NON implementato; gate metodologico/documentale §32.4 NON CHIUSO; nessun test eseguito, nessun accesso MT5, nessun ordine o trading autorizzato.
