# 06 RISK TRADE MANAGEMENT EXECUTION ENGINE

Fonte integrale: `Trading note.pdf`, pagine 128–137. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

<!-- PAGINA PDF 128 -->

───



DOCUMENTO 06 — RISK, TRADE
MANAGEMENT & EXECUTION
ENGINE

1. Missione
Il RTMEE protegge il capitale, gestisce le
posizioni e interagisce con il broker.
È indipendente dai modelli AI.
La protezione del capitale ha priorità sulla
continuità operativa.


2. Architettura
Tre motori:

1. Risk Engine.


<!-- PAGINA PDF 129 -->

2. Trade Management Engine.
3. Execution Engine.

Comunicazione attraverso contratti strutturati.
Nessun componente può bypassare il Risk
Engine.


3. Risk Engine
Prima di ogni ordine deve conoscere:

    Equity.
    Balance.
    Margine disponibile.
    Esposizione corrente.
    Rischio delle posizioni aperte.
    Rischio della nuova operazione.
    Costi stimati.
    Stop loss.
    Caratteristiche contrattuali.

Il volume non è deciso dall'AI: viene calcolato


<!-- PAGINA PDF 130 -->

deterministicamente.


Risk Budget
Il sistema deve prevedere:

    Rischio massimo per operazione.
    Rischio massimo complessivo.
    Limite di perdita giornaliera.
    Limite di drawdown.
    Limiti di esposizione.
    Limiti per strumento.
    Limiti per posizioni correlate.

I valori numerici non vengono fissati
arbitrariamente in questa specifica: saranno
parametri espliciti, configurabili e approvati
dall'operatore.


Position Sizing
Il calcolo deve considerare:


<!-- PAGINA PDF 131 -->

    Distanza dello stop.
    Tick value.
    Tick size.
    Dimensione del contratto.
    Valuta del conto.
    Costi.
    Volume minimo.
    Volume massimo.
    Step del volume.

Se il volume minimo comporta un rischio
superiore al budget, l'operazione viene bloccata.


Controlli
Il Risk Engine verifica:

    Stop loss valido.
    Margine sufficiente.
    Spread accettabile.
    Costi stimati.


<!-- PAGINA PDF 132 -->

    Esposizione.
    Limiti giornalieri.
    Drawdown.
    Stato del conto.
    Qualità dei dati.
    Coerenza della proposta.

Può restituire:

    Approved.
    Rejected.
    Requires Human Approval.
    Insufficient Data.


4. Trade Management Engine
Gestisce:

    Stop loss.
    Take profit.
    Trailing stop.


<!-- PAGINA PDF 133 -->

    Break-even.
    Parzializzazioni.
    Uscite condizionali.
    Invalidazione dello scenario.

Ogni modifica deve essere registrata.
Una modifica allo stop non deve aumentare il
rischio oltre i limiti autorizzati.
Le regole di gestione devono essere versionate e
verificabili.


5. Execution Engine
Responsabilità:

    Connessione MT5.
    Verifica del conto.
    Invio ordini autorizzati.
    Modifica ordini.
    Chiusura posizioni.
    Verifica esecuzioni.


<!-- PAGINA PDF 134 -->

    Gestione errori.
    Riconnessione.
    Riconciliazione.
    Audit.

L'Execution Engine non consulta documenti o
avvia discussioni tra agenti durante l'invio.


6. Order Lifecycle
Stati minimi:

    Proposed.
    Risk Pending.
    Approved.
    Rejected.
    Submitted.
    Accepted by Broker.
    Partially Filled.
    Filled.
    Cancelled.


<!-- PAGINA PDF 135 -->

    Rejected by Broker.
    Unknown Execution State.
    Reconciled.

Uno stato incerto non deve essere trattato come
ordine certamente non eseguito.
In caso di timeout, il sistema deve prima
riconciliare con il broker per evitare ordini
duplicati.


7. Reconciliation
Lo stato interno deve essere confrontato con
quello effettivo del broker.
Verifiche:

    Posizioni aperte.
    Ordini pendenti.
    Prezzi di esecuzione.
    Volume.
    Stop e target.


<!-- PAGINA PDF 136 -->

    Commissioni.
    Swap.
    P&L.
    Identificativi broker.

Le discrepanze devono generare un evento di
audit e, se necessario, un blocco operativo.


8. Kill Switch
Il sistema deve poter interrompere l'invio di
nuovi ordini in presenza di:

    Errori persistenti.
    Dati incoerenti.
    Disconnessione.
    Stato del conto non verificabile.
    Limiti di rischio superati.
    Mancata riconciliazione.
    Comportamento anomalo dell'esecutore.

La gestione delle posizioni già aperte deve


<!-- PAGINA PDF 137 -->

seguire una procedura separata e sicura.


9. Audit
Ogni operazione deve conservare:

   Proposta originale.
   Valutazione del rischio.
   Autorizzazione.
   Richiesta inviata.
   Risposta del broker.
   Esecuzione.
   Modifiche.
   Chiusura.
   Risultato.
   Costi.
   Errori.


10. Criteri di accettazione
   Calcolo del volume deterministico.
