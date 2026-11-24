# 42 — Pending Order Exposure Snapshot Contract

**Stato:** contratto dati; NON implementato.  
**Dipendenze:** docs/39, docs/40, docs/41.  
**Vincoli:** docs/17 §32.4 NON CHIUSO; nessuna modifica runtime/adapter. Nessuna chiamata MT5, test eseguiti o operatività.

## 1. Obiettivo

Definire uno snapshot point-in-time degli ordini pendenti necessario al Risk Gate. Le posizioni aperte descrivono esposizioni già attive; gli ordini pendenti descrivono esposizioni potenziali che possono attivarsi senza una nuova decisione dell'utente. Il Risk Gate non può assumere che l'assenza di posizioni equivalga all'assenza di rischio potenziale.

Lo snapshot deve distinguere:
- query riuscita con zero ordini;
- query fallita o non disponibile;
- copertura parziale;
- ordine pendente noto ma non valutabile;
- ordine con esecuzione parziale e volume residuo;
- ordini collegati da relazioni OCO/bracket, senza presumere che il broker le applichi atomicamente.

Non è un motore di esecuzione né invia, cancella o modifica ordini.

## 2. Envelope e query status

Ogni snapshot deve includere:
- schema_name/version e snapshot_id;
- source/source_api, adapter_version e normalizer_version;
- broker/server/account_scope pseudonimo;
- observed_at e received_at timezone-aware UTC;
- freshness_status e quality_status;
- query_status: SUCCESS, ERROR, UNKNOWN;
- coverage: COMPLETE, PARTIAL;
- orders_count (nullable se query fallita);
- missing_fields, warnings, raw_payload_hash;
- normalizer/canonicalization version.

Semantica:
- SUCCESS + COMPLETE + orders_count=0 + lista vuota significa nessun pending order restituito dalla query completa.
- ERROR/UNKNOWN non equivale a zero ordini.
- PARTIAL non soddisfa il requisito di completezza del Risk Gate.
- Un ordine sconosciuto o non interpretabile non viene scartato per consentire al resto del portafoglio di passare.

## 3. PendingOrder record

Campi minimi:
- order_ticket: identificativo broker, conservato in archivio ristretto;
- symbol esatto;
- side: BUY/SELL normalizzato;
- order_type: BUY_LIMIT, SELL_LIMIT, BUY_STOP, SELL_STOP, BUY_STOP_LIMIT, SELL_STOP_LIMIT o UNKNOWN;
- volume_initial, volume_current/residual e volume_filled, se forniti;
- price_open/requested_price e stoplimit_price quando applicabili;
- stop_loss e take_profit, con status SET/NOT_SET/UNKNOWN;
- state/status broker originale e stato normalizzato;
- time_setup, time_expiration e last_update_time;
- filling/time policy quando disponibili;
- magic/comment soltanto se necessari, sanitizzati e non usati come prova di provenienza;
- relation_group_id e relation_type soltanto se la relazione è documentata e verificata;
- missing_fields e warnings per singolo ordine.

I valori monetari/prezzo/volume sono Decimal nel modello normalizzato. Il payload raw broker non è conservato integralmente per default; login, credenziali e dati non necessari sono esclusi.

## 4. Volume e stati di esecuzione parziale

Il volume di rischio è il volume residuo ancora eseguibile, non il volume iniziale e non il volume già riempito. Se il broker non consente di determinare il volume residuo in modo affidabile, l'ordine è NOT_EVALUABLE e la capture è PARTIAL.

Quando un ordine è parzialmente eseguito:
- il volume già eseguito deve essere riconciliato con le posizioni aperte;
- il residuo pendente viene modellato come esposizione potenziale separata;
- non contare due volte la quota già trasformata in posizione;
- mismatch tra filled volume e posizioni osservate produce INSUFFICIENT_DATA o HUMAN_REVIEW_REQUIRED;
- gli snapshot di posizioni e ordini devono mantenere observed_at distinti; la policy Risk Gate applica max skew.

Non dedurre un fill dalla sola riduzione del volume se il broker non fornisce stato/identità verificabili.

## 5. Tipi di ordine e scenario di attivazione

Ogni ordine deve mantenere il tipo broker originale. Il Risk Gate deve valutare lo scenario avverso plausibile:
- BUY_LIMIT/SELL_LIMIT: prezzo limite e regole di attivazione del broker;
- BUY_STOP/SELL_STOP: trigger e prezzo di attivazione, con slippage non nullo se il modello costi lo richiede;
- STOP_LIMIT: trigger e limit price sono distinti; il fill non è garantito;
- UNKNOWN: non valutabile, non ignorabile.

La classificazione non deve assumere che un ordine stop venga eseguito al trigger price. Gap e slippage sono rischi separati; lo snapshot non fornisce una garanzia di prezzo.

## 6. OCO, bracket e relazioni tra ordini

Le relazioni tra ordini sono dati di prima classe:
- OCO: un ordine cancella l'altro soltanto se il broker conferma la relazione e la sua semantica;
- bracket: entry, stop-loss e take-profit devono essere collegati da identificativi/relazioni verificabili;
- parent/child: la cancellazione o attivazione del parent può cambiare lo stato dei child;
- gruppi non verificati: nessuna compensazione o esclusione reciproca.

Il Risk Gate non deve sommare due ordini OCO come simultaneamente eseguibili se il broker garantisce atomicamente l'OCO e la relazione è verificata; non deve però assumere tale garanzia da commenti, magic number o convenzioni locali. Se la relazione è dichiarata ma non verificabile, restituire HUMAN_REVIEW_REQUIRED o usare l'aggregazione conservativa più restrittiva prevista dalla policy.

La semantica OCO è specifica per broker/account e deve avere fonte/versione. Le relazioni possono rompersi durante disconnessioni, reject, partial fill o race conditions: il modello deve conservare tali incertezze.

## 7. Rischio potenziale dell'ordine

Per un ordine valutabile, il rischio potenziale richiede:
- instrument snapshot valido/fresco;
- volume residuo;
- scenario di fill e prezzo d'ingresso conservativo;
- stop loss valido e sul lato corretto rispetto allo scenario;
- tick loss-side nella valuta conto o conversion snapshot verificato;
- cost model che non duplichi commissioni/slippage già incluse.

Se l'ordine non ha stop, non assegnare rischio zero. La policy può bloccare nuove esposizioni o richiedere revisione umana. Se stop, volume, trigger, prezzo o specifica strumento mancano, l'ordine è NOT_EVALUABLE e il Risk Gate non può emettere ELIGIBLE_FOR_EXECUTION_REVIEW.

Un ordine non ancora attivato può diventare marketable in condizioni di gap; la stima stop-based è condizionata all'esecuzione dello stop e non rappresenta perdita massima garantita.

## 8. Completezza e riconciliazione

Una capture è COMPLETE soltanto quando:
- la query broker è riuscita;
- l'insieme restituito è completo per l'account e il tipo di ordini incluso;
- tutti gli ordini hanno identità e stato interpretabili;
- gli ordini parzialmente eseguiti sono riconciliabili con le posizioni;
- relazioni OCO/bracket dichiarate hanno semantica verificata o sono esplicitamente marcate non verificate;
- i simboli sono mappabili a InstrumentRiskSnapshot.

Un ordine UNKNOWN o non valutabile rende la coverage PARTIAL per il Risk Gate anche se la query broker è SUCCESS.

La copertura deve dichiarare esattamente quali categorie sono incluse: pending entry orders, stop/limit, stop-limit, ordini di protezione, ordini in modifica/cancellazione e ordini in stato transitorio. Non assumere che una singola API restituisca tutte le categorie con la stessa semantica.

## 9. Freshness e skew

La policy versionata definisce:
- max age per PendingOrderExposureSnapshot;
- max skew rispetto ad AccountSnapshot, OpenPositionExposureSnapshot e InstrumentRiskSnapshot;
- comportamento per ordine aggiornato durante l'acquisizione;
- invalidazione quando cambia lo stato tra snapshot e successiva decisione.

Non esiste TTL universale. Se l'ordine cambia dopo lo snapshot, la valutazione precedente è scaduta. Prima di un futuro invio ordine l'Execution Engine dovrà eseguire un controllo operativo aggiornato e riconciliare nuovamente lo stato.

## 10. Test deterministici da scrivere dopo la chiusura del gate

- SUCCESS + zero ordini vs ERROR/None;
- copertura parziale e ordine UNKNOWN;
- ogni tipo di ordine e lato;
- stop mancante, stop errato, trigger/limit price mancanti;
- volume residuo, filled volume e partial fill;
- riconciliazione pending residuo ↔ posizione creata;
- OCO verificato, OCO non verificato, relazione rotta;
- bracket parent/child e cancellazione/attivazione;
- ordini in modifica/cancellazione e stati transitori;
- instrument snapshot mancante/stale/currency mismatch;
- skew oltre soglia;
- duplicazione ordine/posizione e no double counting;
- serializzazione canonica, hash e riproducibilità;
- nessuna chiamata a order_send, modify, remove o close.

Test da scrivere e revisionare, non eseguire senza autorizzazione esplicita.

## 11. Stato e sequenza

Stato attuale:
- nessun PendingOrderExposureSnapshot runtime;
- nessuna query pending orders implementata in questo progetto;
- nessuna persistenza append-only runtime;
- nessuna semantica OCO verificata per account/broker;
- Risk Gate non implementato e docs/17 §32.4 NON CHIUSO.

Sequenza:
1. chiudere formalmente il gate documentale docs/17 §32.4;
2. verificare API e copertura ordini per il package MT5/broker target con evidenza documentale e, quando autorizzato, verifica read-only;
3. implementare il normalizer puro e i test;
4. implementare acquisizione read-only, senza modifica/cancellazione ordini;
5. integrare persistenza snapshot solo dopo A-015 e relativo gate;
6. collegare al Risk Gate soltanto quando margin estimator e daily risk ledger sono definiti.

Questo contratto non autorizza connessione MT5, chiamate broker, ordini, cancellazioni, modifiche, paper/live trading o test eseguiti.
