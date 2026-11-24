# 44 — Daily Risk Ledger & Equity High-Water Mark Contract

**Stato:** contratto architetturale; NON implementato e NON riconciliato con un broker target.  
**Dipendenze:** docs/39, docs/40, docs/41, docs/42, docs/43.  
**Gate:** docs/17 §32.4 NON CHIUSO. Nessun runtime/adapter, test eseguiti, accesso MT5 o operatività autorizzati.

## 1. Obiettivo

Definire una fonte deterministica, point-in-time e auditabile per:
- P&L realizzato e non realizzato;
- commissioni, swap, fee e altri costi;
- equity e balance osservati;
- daily loss e limiti giornalieri;
- equity high-water mark (HWM) e drawdown;
- depositi, prelievi, credit, bonus e rettifiche non-trading;
- trading day, sessione, timezone e reset dei limiti.

Il ledger è un input del Risk Gate. Non è un sistema di contabilità generale, non sostituisce l'estratto conto broker e non autorizza trade o ordini.

## 2. Principi contabili e temporali

1. **Event sourcing:** ogni deal, costo, cash flow, correzione e snapshot è un evento append-only con identità e provenienza.
2. **Point-in-time:** una decisione può usare soltanto eventi disponibili al cutoff della decisione. Le correzioni successive non riscrivono la vista storica originaria.
3. **Separazione economica:** P&L da trading, costi e cash flow non-trading sono categorie distinte.
4. **Valuta:** ogni importo ha valuta e unità esplicite; conversioni sono eventi/snapshot separati.
5. **Nessun reset implicito:** il cambio di data civile non determina automaticamente il reset del trading day.
6. **Riconciliazione:** balance/equity broker sono osservazioni autoritative per il conto al timestamp, ma non spiegano da sole la composizione del P&L.
7. **Fail-closed:** lacune, duplicati, revisioni non riconciliate o timestamp ambigui impediscono di dichiarare il limite rispettato.

## 3. Identità e calendario del trading day

Ogni ledger è scoped per broker, server, account_scope pseudonimo e account currency.

La `TradingCalendarPolicy` versionata deve definire:
- timezone IANA del broker o del conto;
- trading-day boundary e ora di reset;
- calendario settimanale e festività/chiusure rilevanti;
- trattamento di weekend, sessioni overnight e cambio anno;
- regole DST per passaggi ora legale/solare;
- cutoff per snapshot e tolleranza di acquisizione;
- comportamento in caso di timezone o calendario sconosciuti.

Conservare sempre timestamp UTC e timezone/offset originale quando disponibile. Il trading_day_id deriva dalla policy versionata, non dalla data locale del dispositivo.

Se il broker cambia timezone/reset o il dato non è documentato, non inferire il confine: il daily loss status è UNKNOWN/INSUFFICIENT_DATA.

## 4. Eventi del ledger

Ogni `RiskLedgerEvent` include:
- event_id e broker_event_id/idempotency key;
- broker/server/account_scope;
- event_type e subtype;
- currency, amount Decimal e segno economico;
- event_time, available_at, observed_at, received_at;
- source API/report, source version e provenance;
- trade/deal/order/position identifiers pseudonimizzati quando necessari;
- correction/reversal reference per eventi rettificati;
- raw payload hash, normalized payload hash e normalizer version;
- quality, completeness, warnings e missing_fields.

Tipologie minime:
- DEAL_REALIZED_PNL;
- COMMISSION, SWAP, FEE e TAX quando applicabili;
- DEPOSIT, WITHDRAWAL, CREDIT, BONUS;
- BROKER_ADJUSTMENT e CORRECTION/REVERSAL;
- DIVIDEND/FINANCING o corporate action per strumenti che li prevedono;
- SNAPSHOT_BALANCE_EQUITY;
- SNAPSHOT_OPEN_PNL;
- RECONCILIATION_ADJUSTMENT, soltanto con causa e approvazione esplicite.

Non dedurre un deposito da un salto di balance. Un evento non classificato non va assorbito nel P&L trading: resta UNKNOWN e richiede riconciliazione.

## 5. P&L e costi

Mantenere componenti separate:
- realized trading P&L;
- unrealized/open P&L;
- commissioni;
- swap/financing;
- fee/tax;
- altre rettifiche broker;
- cash flows esterni.

Non sommare due volte commissioni o swap già inclusi nel profit field broker. Ogni adapter deve dichiarare la semantica dei campi e la regola di inclusione.

Il ledger deve conservare sia valori raw broker sia componenti normalizzate. Il totale è calcolabile soltanto quando la copertura delle componenti è nota e coerente.

Per valute diverse dall'account currency, utilizzare conversion snapshot point-in-time con coppia, direzione, rate, provider, timestamp e policy. Non sommare valute differenti né usare tassi correnti per riscrivere periodi storici.

## 6. Daily P&L e daily loss

La policy definisce una formula esplicita per il limite giornaliero. Non esiste una formula universale.

Il ledger deve poter calcolare separatamente:
- realized P&L del trading day;
- unrealized P&L delle posizioni aperte al cutoff;
- costi maturati/addebitati nel periodo;
- net trading P&L;
- equity variation;
- cash flows non-trading;
- daily loss budget e utilizzo.

Una forma possibile, da approvare per account, è:

`NetTradingPnL = RealizedPnL + UnrealizedPnL - TradingCosts`

`CashFlowAdjustedEquityChange = EquityNow - EquityAtDayStart - NetExternalCashFlows`

Queste grandezze non sono intercambiabili: il broker può includere financing, credit, commissioni o rettifiche in campi diversi. La policy deve specificare se il daily loss si basa su P&L trading, equity variation rettificata o altra definizione.

Il valore iniziale del giorno deve essere uno snapshot osservato o una ricostruzione documentata e riconciliata. Se manca, non sostituirlo con il balance attuale o con zero.

## 7. Equity high-water mark e drawdown

Il ledger mantiene HWM per account e per eventuale periodo/policy:
- HWM iniziale con fonte e timestamp;
- equity osservata usata per aggiornare il massimo;
- cash flow esterni trattati secondo policy;
- HWM precedente e nuovo HWM come eventi append-only;
- drawdown assoluto e percentuale;
- massimo drawdown intraday e closing drawdown, se richiesti;
- policy/versione e frequenza di campionamento.

Depositi e prelievi non devono creare falsi nuovi massimi o drawdown artificiali. Il metodo di aggiustamento cash-flow deve essere esplicito (ad esempio unitized/flow-adjusted equity o metodo broker-accounting verificato).

Non ricostruire HWM storico da soli snapshot sparsi senza dichiarare intervalli non osservati. Un HWM basato su dati incompleti non può autorizzare il Risk Gate.

## 8. Snapshot e ricostruzione point-in-time

Ogni `DailyRiskSnapshot` deve includere:
- snapshot_id e schema/version;
- account_scope e account currency;
- trading_day_id e TradingCalendarPolicy version;
- cutoff_at e generated_at;
- latest included event available_at;
- coverage e completeness per categoria;
- realized/unrealized P&L e cost breakdown;
- external cash flows e adjustments;
- balance/equity/used margin/free margin osservati;
- daily loss, budget, utilizzo e drawdown;
- HWM value, timestamp, metodo e cash-flow adjustment;
- ledger watermark/cursor e set di event IDs;
- freshness, max skew, warnings, missing_fields e provenance.

Una ricostruzione storica deve poter rispondere: “quali eventi erano disponibili al cutoff T e quale stato del rischio ne risultava?”. Eventi arrivati tardi sono registrati con event_time e available_at distinti; non entrano retroattivamente in snapshot già emessi.

## 9. Riconciliazione broker

Riconciliare periodicamente:
- deals/transactions e identificativi univoci;
- balance iniziale + eventi economici + cash flow = balance atteso;
- realized P&L e costi con statement/deal history;
- equity broker con balance + open P&L e componenti broker-specifiche;
- HWM e daily boundary con snapshot account.

Le tolleranze devono essere esplicite per valuta e precisione. Differenze non spiegate producono RECONCILIATION_REQUIRED, non un aggiustamento silenzioso.

Query fallita o storico incompleto non equivale a zero attività. Duplicati sono idempotenti; stesso broker_event_id con payload economicamente differente genera conflitto e richiede review.

## 10. Stati e fail-closed

Stati possibili:
- COMPLETE: eventi e snapshot richiesti coperti e riconciliati;
- PARTIAL: copertura incompleta o componenti mancanti;
- RECONCILIATION_REQUIRED: differenze non spiegate;
- STALE: dati oltre freshness policy;
- UNKNOWN: calendario, valuta o semantica non determinabili.

Il Risk Gate non può emettere ELIGIBLE_FOR_EXECUTION_REVIEW se daily loss o drawdown sono PARTIAL, STALE, UNKNOWN o RECONCILIATION_REQUIRED.

Il superamento di un limite approvato produce BLOCKED. Un evento di cash flow o rettifica non classificato produce almeno HUMAN_REVIEW_REQUIRED fino alla risoluzione.

## 11. Privacy, retention e immutabilità

- Account identifiers e ticket sono pseudonimizzati nei report general-purpose.
- Credenziali, login completi e payload non necessari sono esclusi.
- Eventi e snapshot sono append-only; correzioni tramite reversal/correction events.
- Retention e cancellazione devono rispettare obblighi legali e policy del provider.
- Hash, versioni di normalizzazione e policy permettono audit e riproducibilità.

## 12. Test deterministici da scrivere dopo la chiusura del gate

- trading day boundary, overnight e DST forward/backward;
- weekend, festività e cambio timezone policy;
- realized/unrealized P&L, commission, swap e fee senza double counting;
- depositi/prelievi/credit/bonus e cash-flow-adjusted equity;
- HWM con depositi/prelievi e drawdown assoluto/percentuale;
- eventi duplicati, tardivi, corretti e reversals;
- query fallita vs zero eventi;
- storico parziale, deal mancante e statement mismatch;
- conversioni FX storiche e valute non supportate;
- balance/equity reconciliation;
- cutoff point-in-time e available_at;
- reset daily loss e cambio policy version;
- Decimal precision, rounding e idempotenza;
- fail-closed su freshness, skew e reconciliation status.

I test sono specificati, non implementati o eseguiti in questa tranche.

## 13. Dipendenze e sequenza

1. Chiudere docs/17 §32.4 e approvare il gate documentale complessivo.
2. Identificare broker, server, account mode, timezone e trading-day reset.
3. Documentare API/storico deals, balance operations, statement e semantica dei campi.
4. Definire formula daily loss e metodo HWM con approvazione esplicita.
5. Creare fixture point-in-time e casi di riconciliazione.
6. Implementare ledger append-only dopo gate storage/A-015 e autorizzazione.
7. Collegare al Risk Gate con margin estimator e pending-order exposure completi.

## 14. Stato corrente

- Daily Risk Ledger runtime: ASSENTE.
- Daily P&L e HWM riconciliati: NO.
- Trading calendar/timezone broker target: NON VERIFICATI.
- Daily loss formula/policy approvata: ASSENTE.
- Persistenza append-only: solo contratto docs/40; non implementata.
- Risk Gate: NON IMPLEMENTATO.
- Docs/17 §32.4: NON CHIUSO.
- Nessun test, import, lint, CI, accesso MT5 o ordine eseguito.

Questo documento definisce i requisiti; non dichiara disponibile alcuna capacità runtime.
