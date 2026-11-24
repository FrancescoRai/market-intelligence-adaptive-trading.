# 43 — Margin Estimation Contract

**Stato:** contratto architetturale; NON implementato e NON validato sul broker target.  
**Dipendenze:** docs/39, docs/40, docs/41, docs/42.  
**Gate:** docs/17 §32.4 NON CHIUSO. Nessuna modifica runtime/adapter, chiamata MT5, test eseguiti o operatività autorizzati.

## 1. Obiettivo e confini

Definire una stima riproducibile del margine incrementale e del margine risultante dopo l'eventuale attivazione di una proposta e degli ordini pendenti rilevanti. Il contratto è un input necessario al Risk Gate, non un'autorizzazione a inviare ordini.

La stima deve rispondere separatamente a:
- quale margine il broker richiederebbe per la specifica esposizione candidata;
- quale margine risulta già impegnato nell'account;
- quale variazione incrementale è plausibile dopo il trade;
- quale free margin e margin level risultano nello scenario;
- quali assunzioni, conversioni, regole di hedging e limiti rendono la stima valida o non valutabile.

**Non** è ammesso un calcolo generico del tipo notional/leverage o contract_size/leverage come sostituto delle regole effettive del broker. Le modalità di calcolo variano per asset class, simbolo, account, lato, volume, prezzo, valuta, leva e configurazione broker.

Il contratto non implementa un estimator, non chiama `order_calc_margin`, `account_info` o altre API MT5 e non invia, modifica o cancella ordini.

## 2. Distinzioni obbligatorie

Non confondere:
- **Initial / order margin:** requisito iniziale per aprire una nuova esposizione o un ordine.
- **Maintenance margin:** requisito minimo per mantenere una posizione; può avere regole diverse dall'initial margin.
- **Used margin:** margine attualmente impegnato nell'account secondo il broker.
- **Free margin:** disponibilità calcolata dal broker; non è sinonimo di equity.
- **Margin level:** rapporto broker-defined tra equity e margine utilizzato, con unità percentuale quando applicabile.
- **Incremental margin:** differenza tra scenario post-trade e baseline, non necessariamente uguale al margine lordo della nuova posizione.
- **Hedged margin:** requisito applicato a esposizioni opposte sullo stesso strumento o gruppo; dipende dalle regole broker e dal tipo di account.
- **Pending-order margin:** margine riservato o richiesto per ordini non ancora eseguiti; la contabilizzazione dipende dal broker e dallo stato ordine.

Ogni campo deve dichiarare definizione, valuta, unità, fonte e timestamp. Se il broker restituisce un valore aggregato senza semantica sufficiente, conservarlo come dato raw e non reinterpretarlo.

## 3. Input e provenienza

Ogni valutazione deve essere associata a un immutable `MarginEstimateRequest` contenente almeno:

### 3.1 Identità e contesto account
- broker, server, account_scope pseudonimo e account currency;
- account mode: netting, hedging o UNKNOWN;
- leverage/account leverage quando disponibile, senza usarla come formula universale;
- account snapshot ID, observed_at, received_at, freshness e quality;
- balance, equity, used margin, free margin e margin level raw broker, con semantica verificata.

### 3.2 Specifica strumento
- symbol esatto e broker;
- trade calculation mode e margin calculation mode, se esposti;
- contract size, tick size, valute base/profit/margin;
- margin initial/maintenance rates o parametri broker pertinenti;
- regole long/short, hedged margin, tiered margin e volume bands;
- prezzo di riferimento, fonte, observed_at e tipo prezzo;
- InstrumentRiskSnapshot ID e qualità/freshness.

I campi non disponibili non vanno ricostruiti da assunzioni implicite. Un campo non applicabile deve essere esplicitamente marcato NOT_APPLICABLE, distinto da UNKNOWN.

### 3.3 Proposta e portafoglio
- side, volume esatto, tipo di esposizione e prezzo previsto;
- candidate sizing result ID e TradeProposal ID;
- posizioni aperte e pending-order snapshot IDs;
- scenario di fill per pending orders e partial fills;
- eventuale relazione netting/hedging verificata;
- snapshot set e capture group IDs, con observed_at distinti.

### 3.4 Motore e metodo
- estimator name/version e adapter/broker specification version;
- metodo: broker API estimate, broker-published formula o altro metodo formalmente verificato;
- API name/version e parametri esatti, se applicabile;
- conversion-rate snapshot e conversion path per valute diverse;
- rounding policy e precisione numerica;
- policy ID/version e soglie di ammissione.

## 4. Metodi di stima e gerarchia delle evidenze

La gerarchia preferita è:
1. stima broker/API documentata e riferita esattamente ad account, simbolo, lato, volume e prezzo;
2. formula ufficiale broker-specifica, completa di modalità di calcolo, tier, valute e regole hedge, implementata e verificata contro esempi ufficiali;
3. modello derivato validato su casi osservati e riconciliato con valori broker in condizioni controllate.

Un valore ottenuto da API generica non è automaticamente una garanzia del margine effettivamente applicato al momento dell'esecuzione. Un valore osservato sul conto non prova da solo la formula generale.

Il modello deve dichiarare il proprio livello di evidenza. Non usare un fallback basato soltanto su leverage, contract size o notional. Se la modalità di calcolo non è riconosciuta, il risultato è INSUFFICIENT_DATA.

## 5. Valute e conversioni

Il margine può essere espresso in una valuta diversa da quella del conto. In tal caso:
- identificare esplicitamente margin currency e account currency;
- acquisire un conversion snapshot point-in-time con coppia, direzione, bid/ask o rate applicabile, timestamp, provider e qualità;
- documentare il percorso di conversione se sono coinvolte più valute;
- applicare lato conservativo e costi/spread secondo policy;
- non assumere parità o conversione 1:1;
- non riutilizzare un tasso stale o non allineato al prezzo/margin snapshot.

Se valuta, direzione, rate o timestamp sono sconosciuti, non convertire e restituire INSUFFICIENT_DATA. Non sommare importi in valute diverse.

## 6. Hedging, netting e aggregazione

La stima deve modellare il delta sul portafoglio, non sommare ciecamente margini lordi:
- in account netting, verificare come il nuovo volume modifica o inverte la posizione netta;
- in account hedging, applicare soltanto regole broker documentate per posizioni opposte;
- distinguere hedge totale/parziale, stessa scadenza/simbolo e gruppi correlati soltanto se il broker definisce tali regole;
- pending orders possono riservare margine prima del fill e la loro cancellazione/attivazione può cambiare il requisito;
- OCO e bracket non riducono il margine potenziale se la semantica atomica broker non è verificata;
- tier e soglie volume devono essere applicati all'esposizione aggregata secondo le regole broker, non soltanto al singolo ordine.

Se non è possibile ricostruire il trattamento di posizioni e pending orders, il risultato non è valutabile. Non assumere compensazioni tra simboli o asset class.

## 7. Scenari e output

Il contratto prevede almeno:
- BASELINE: stato account e portafoglio nello snapshot;
- PROPOSED_FILL: attivazione della proposta;
- PENDING_ORDERS_FILLED: scenario conservativo degli ordini pendenti che possono attivarsi;
- PARTIAL_FILL: quando il broker può eseguire solo una parte;
- STRESS_PRICE: variazione prezzo/FX prevista dalla policy, se il metodo broker lo consente.

Output immutabile `MarginEstimateResult`:
- result_id, request_id, method/version, source evidence IDs;
- status: ESTIMATED, INSUFFICIENT_DATA, REJECTED o STALE;
- baseline used margin/free margin/equity/margin level;
- gross margin estimate, incremental margin, projected used margin;
- projected free margin e projected margin level, soltanto se calcolabili con semantica verificata;
- valuta e unità per ogni importo;
- breakdown per simbolo/posizione/ordine e conversione;
- assumptions, missing_fields, warnings e reason codes;
- input snapshot IDs, observed_at, freshness, max skew e policy version.

ESTIMATED non significa garantito, APPROVED o safe. Non esiste stato APPROVED in questo contratto.

## 8. Controlli e fail-closed

Restituire INSUFFICIENT_DATA quando manca un input obbligatorio, la modalità broker è ignota, la valuta non è convertibile, la copertura pending/open positions è parziale, i dati sono stale o lo skew supera la policy.

Restituire STALE quando la stima era valida al momento del calcolo ma uno o più input hanno superato TTL o sono cambiati prima della decisione.

Restituire REJECTED quando un vincolo esplicito della policy è violato, ad esempio margine post-trade insufficiente o margin level sotto soglia. Le soglie sono versionate e specifiche per account/strategia; non inventare soglie universali.

Il Risk Gate deve valutare il margine post-trade insieme a rischio stop-based, daily loss, drawdown, esposizione aggregata, costi, spread e qualità dei dati. Un margine sufficiente non rende il trade accettabile sotto gli altri limiti.

## 9. Freshness, skew e race conditions

La policy definisce max age separati per account, prezzi, specifica strumento, FX conversion, posizioni e pending orders, oltre al max cross-snapshot skew.

Una stima è invalida se:
- il prezzo o il tasso FX è cambiato oltre la tolleranza;
- account, leva, margine usato o equity sono cambiati;
- posizioni o pending orders sono cambiati;
- broker modifica margin rates, leverage, tier o trading conditions;
- la proposta differisce per simbolo, lato, volume o prezzo;
- il broker rifiuta o ricalcola il margine al momento dell'ordine.

Prima di qualsiasi futura operazione, un Execution Engine separato dovrà rivalutare lo stato corrente e trattare la stima come indicativa. Questo contratto non autorizza tale Engine.

## 10. Test deterministici da scrivere dopo la chiusura del gate

- mapping margin currency/account currency e conversione FX;
- conversione mancante, stale, direzione errata e triangolazione;
- modalità di calcolo per classi di strumento supportate;
- long/short, volume minimo, massimo e tier boundaries;
- netting, hedging, hedge totale/parziale e account mode UNKNOWN;
- baseline vs incremental vs gross margin;
- pending order reserve, fill, partial fill e cancellazione;
- OCO verificato/non verificato e bracket;
- cambio di prezzo, leverage, margin rate e specifica simbolo;
- mismatch broker/server/account_scope;
- stale snapshot e skew oltre soglia;
- precisione, rounding e riproducibilità Decimal;
- riconciliazione con esempi ufficiali/broker osservati;
- nessuna chiamata a order_send/modify/remove/close;
- nessuna promozione da ESTIMATED a APPROVED.

I test sono requisiti futuri: non sono implementati né eseguiti in questa tranche.

## 11. Dipendenze e sequenza di implementazione

1. Chiudere formalmente docs/17 §32.4 e approvare il gate documentale complessivo.
2. Identificare broker/server/account mode e specifiche margin per ogni simbolo supportato.
3. Verificare documentazione API e campi reali del package MT5 target; nessuna assunzione dal nome dei campi.
4. Definire fixture ufficiali e casi di riconciliazione broker.
5. Implementare normalizzazione pura e test deterministici.
6. Solo dopo autorizzazione, acquisizione read-only e confronto con stato broker.
7. Collegare il risultato al Risk Gate insieme a PendingOrderExposureSnapshot e Daily Risk Ledger.

A-015 e la persistenza snapshot restano gate separati: questo contratto non autorizza migrazioni SQLite o persistenza runtime.

## 12. Stato corrente

- Margin estimator runtime: ASSENTE.
- Margin semantics broker-specifiche: NON VERIFICATE.
- Stima post-trade: NON DISPONIBILE.
- Chiamate MT5/order_calc_margin: NON ESEGUITE e non autorizzate da questo documento.
- Risk Gate: NON IMPLEMENTATO.
- docs/17 §32.4: NON CHIUSO.
- Test: solo casi specificati, nessun test creato o eseguito in questa tranche.

Questo documento definisce requisiti e limiti; non dichiara alcuna capacità runtime disponibile.
