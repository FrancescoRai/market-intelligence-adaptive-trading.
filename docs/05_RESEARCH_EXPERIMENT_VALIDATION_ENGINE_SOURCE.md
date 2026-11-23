# 05 RESEARCH EXPERIMENT VALIDATION ENGINE

Fonte integrale: `Trading note.pdf`, pagine 113–127. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

<!-- PAGINA PDF 113 -->

DOCUMENTO 05 — RESEARCH,
EXPERIMENT & VALIDATION
ENGINE

1. Missione
Il REVE è responsabile della ricerca quantitativa
e della validazione delle ipotesi.
Non deve cercare la strategia più profittevole nel
passato a qualsiasi costo.
Deve verificare se una relazione, metodologia o
osservazione possiede valore ripetibile e
robusto.
Può concludere che un'ipotesi non è supportata.


2. Research Questions
Le domande possono provenire da:

    MIE.


<!-- PAGINA PDF 114 -->

   HIME.
   KME.
   Agenti.
   Risultati delle operazioni.
   Revisione umana.
   Analogie storiche.

Esempi:

   Il rientro dopo lo sweep del massimo
   asiatico presenta caratteristiche statistiche?
   Le reazioni ai massimi giornalieri cambiano
   con la volatilità?
   La compressione prima dell'apertura
   americana modifica la distribuzione dei
   movimenti?
   Alcuni FVG sono più rilevanti in determinati
   regimi?
   Una struttura H1 modifica il comportamento
   di un evento M5?
   Le relazioni oro, dollaro e rendimenti reali


<!-- PAGINA PDF 115 -->

    cambiano nei diversi regimi?

Domande simili devono essere raggruppate per
evitare esperimenti duplicati.


3. Hypothesis Engine
Ogni ipotesi deve specificare:

    Variabile osservata.
    Condizione iniziale.
    Evento da verificare.
    Orizzonte.
    Risultato misurabile.
    Condizioni di esclusione.
    Variabili di controllo.
    Spiegazioni alternative.
    Evidenze che potrebbero smentirla.

Un'ipotesi vaga non è accettabile.


4. Experiment Contract


<!-- PAGINA PDF 116 -->

Campi:

   experiment_id.
   hypothesis_id.
   research_question.
   instrument.
   timeframe.
   market_period.
   event_definition.
   outcome_definition.
   observation_window.
   evaluation_horizon.
   inclusion_criteria.
   exclusion_criteria.
   variables.
   control_variables.
   cost_model.
   data_version.
   feature_version.
   experiment_version.


<!-- PAGINA PDF 117 -->

    evaluation_method.

Il contratto viene definito prima della valutazione
finale.


5. Historical Replay
Modalità:


Candle Replay
Ricostruzione sequenziale OHLC per struttura,
livelli, regimi e scenari.


Tick Replay
Quando i tick sono disponibili e affidabili, per
sequenza intrabar, spread, esecuzioni e
ambiguità.


Event Replay
Ricostruzione delle osservazioni, interpretazioni,


<!-- PAGINA PDF 118 -->

scenari e revisioni registrate.
Il replay non deve conoscere le candele future.


6. Ambiguità intrabar
Se una candela contiene sia stop loss sia take
profit, OHLC non permette di conoscere l'ordine
degli eventi.
Il sistema deve:

1. Utilizzare tick sufficienti, quando disponibili.
2. In alternativa applicare una regola
   conservativa.
3. Segnalare l'ambiguità.
4. Non scegliere arbitrariamente il risultato
   migliore.


7. Statistical Evaluation
Metriche per eventi e previsioni:

    Frequenza degli eventi.


<!-- PAGINA PDF 119 -->

    Frequenza degli esiti.
    Precision.
    Recall.
    False Positive Rate.
    False Negative Rate.
    Distribuzione temporale degli esiti.
    Brier Score.
    Calibration Error.
    Intervalli di confidenza.

Metriche di trading:

    Expectancy.
    Profit Factor.
    Win Rate.
    Average Win.
    Average Loss.
    Drawdown.
    MFE.
    MAE.
    Rendimento netto.


<!-- PAGINA PDF 120 -->

    Costi medi.
    Risultati in R.
    Durata delle posizioni.

Metriche di stabilità:

    Sessione.
    Regime.
    Volatilità.
    Timeframe.
    Periodo.
    Strumento.
    Sensibilità ai parametri.
    Sensibilità ai costi.

Ogni metrica deve riportare campione, periodo,
metodo e limiti.


8. Cost Model
Deve comprendere:


<!-- PAGINA PDF 121 -->

    Spread.
    Commissioni.
    Slippage.
    Swap.
    Specifiche contrattuali.
    Volume minimo e step.
    Margine.
    Orari.
    Condizioni del broker.

Risultati lordi e netti devono essere separati.


9. Overfitting & Robustness
Il motore deve identificare:

    Parametri eccessivamente ottimizzati.
    Risultati concentrati in pochi periodi.
    Dipendenza da pochi trade.
    Sensibilità estrema.
    Instabilità tra sessioni.


<!-- PAGINA PDF 122 -->

    Instabilità tra regimi.
    Differenze tra training e test.
    Molteplici ipotesi provate.
    Selezione retrospettiva dei migliori risultati.

Deve registrare il numero totale degli
esperimenti e delle varianti.
Una metodologia robusta non deve dipendere da
un unico parametro esatto.


10. Out-of-Sample Validation
Approccio iniziale:

1. Sviluppo.
2. Validazione.
3. Test fuori campione.
4. Avanzamento della finestra.
5. Nuovo ciclo.

Quando gli orizzonti si sovrappongono,
dovranno essere considerate tecniche di purging


<!-- PAGINA PDF 123 -->

ed embargo.
Ogni esperimento deve avere una baseline:

    Nessuna operazione.
    Regola semplice.
    Strategia di riferimento.
    Versione precedente.
    Benchmark indipendente.

Conclusioni ammesse:

    Supported.
    Partially Supported.
    Not Supported.
    Inconclusive.
    Rejected Due to Data Quality.


11. Methodology Research
Confronti possibili:
A. Market Structure Analysis.


<!-- PAGINA PDF 124 -->

B. Market Structure + Wyckoff.
C. Market Structure + Wyckoff + Contextual
Features.
L'esperimento deve verificare il valore aggiunto,
non il numero di segnali prodotti.
Lo stesso principio vale per CRT, AMD/IPDA,
MSNR, Volume Profile, FVG e Order Blocks.


12. Improvement Proposal Manager
Ogni proposta contiene:

    Problema.
    Evidenze.
    Ipotesi.
    Componente interessato.
    Modifica.
    Versione attuale.
    Versione candidata.
    Esperimenti.
    Risultati.


<!-- PAGINA PDF 125 -->

    Rischi.
    Limiti.
    Decisione richiesta.

Stati:

    Draft.
    Under Review.
    Testing.
    Validated.
    Rejected.
    Approved.
    Deployed.
    Rolled Back.

Il REVE non modifica autonomamente il sistema
operativo.


13. Experiment Registry
Entità:


<!-- PAGINA PDF 126 -->

   research_questions.
   hypotheses.
   experiments.
   experiment_versions.
   experiment_datasets.
   experiment_runs.
   experiment_metrics.
   validation_windows.
   baseline_comparisons.
   robustness_reports.
   improvement_proposals.
   approval_records.

Ogni esecuzione deve essere riproducibile.


14. Separazione operativa
Il REVE non può:

   Inviare ordini.
   Modificare il rischio.


<!-- PAGINA PDF 127 -->

   Cambiare gli stop live.
   Modificare il capitale.
   Aggiornare autonomamente le regole
   operative.


15. Criteri di accettazione
   Ipotesi formalizzate.
   Esperimenti versionati.
   Replay senza look-ahead.
   Costi modellati.
   Ambiguità gestite.
   Baseline confrontate.
   Test fuori campione.
   Overfitting analizzato.
   Risultati riproducibili.
   Proposte tracciate.
   Nessuna modifica operativa senza
   autorizzazione.
