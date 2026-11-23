# 02 MACRO HISTORICAL INTELLIGENCE ENGINE

Fonte integrale: `Trading note.pdf`, pagine 73–90. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

<!-- PAGINA PDF 73 -->

2. Produrre feature riproducibili.
3. Ricostruire la struttura senza look-ahead.
4. Identificare e storicizzare i livelli.
5. Rilevare gli eventi definiti.
6. Separare osservazioni e interpretazioni.
7. Mantenere scenari alternativi.
8. Registrare attivazioni e invalidazioni.
9. Supportare Unknown e Insufficient Data.
10. Produrre risultati ripetibili a parità di input e
    versione.



───



DOCUMENTO 02 — MACRO &
HISTORICAL INTELLIGENCE
ENGINE

1. Missione


<!-- PAGINA PDF 74 -->

Il Macro & Historical Intelligence Engine (MHIE)
analizza le condizioni macroeconomiche,
monetarie, finanziarie e geopolitiche che
possono influenzare XAUUSD e Nasdaq.
Non deve limitarsi a raccogliere notizie.
Deve costruire una rappresentazione strutturata
del contesto, individuando relazioni,
cambiamenti, eventi e possibili conseguenze.


2. Principio fondamentale
Il contesto macro non è una regola automatica
di trading.
Non si deve assumere:

    DXY in salita = oro in discesa.
    Rendimenti in salita = Nasdaq in discesa.
    Taglio dei tassi = oro in salita.
    Inflazione alta = dollaro forte.

Le relazioni dipendono da aspettative, regime


<!-- PAGINA PDF 75 -->

economico, posizionamento e condizioni
finanziarie.
Per ogni dato economico il motore distingue:

1. Valore pubblicato.
2. Valore atteso.
3. Valore precedente.
4. Revisione.
5. Sorpresa rispetto alle aspettative.
6. Reazione immediata.
7. Reazione successiva.
8. Interpretazione contestuale.


3. Moduli
1. Macro Data Acquisition.
2. Economic Calendar Intelligence.
3. Central Bank Intelligence.
4. Intermarket Intelligence.
5. Geopolitical Intelligence.


<!-- PAGINA PDF 76 -->

6. Historical Cycle Analysis.
7. Macro Context Engine.
8. Macro Research & Evaluation.


4. Macro Data Acquisition
Categorie iniziali:


Inflazione

    CPI.
    Core CPI.
    PCE.
    Core PCE.
    PPI.
    Aspettative d'inflazione.


Occupazione

    Nonfarm Payrolls.
    Unemployment Rate.


<!-- PAGINA PDF 77 -->

   Average Hourly Earnings.
   Jobless Claims.
   JOLTS.
   Partecipazione.


Crescita

   GDP.
   PMI.
   ISM Manufacturing.
   ISM Services.
   Retail Sales.
   Industrial Production.
   Consumer Confidence.


Politica monetaria

   Federal Funds Rate.
   Decisioni FOMC.
   Verbali.
   Comunicazioni.


<!-- PAGINA PDF 78 -->

    Proiezioni economiche.
    Aspettative sui tassi.


Condizioni finanziarie

    Treasury Yields.
    Real Yields.
    Credit Spreads.
    Dollar Index.
    Volatilità implicita.
    Liquidità finanziaria.

Fonti potenziali:

    Federal Reserve.
    BLS.
    BEA.
    U.S. Treasury.
    FRED.
    ECB.
    Bank of England.


<!-- PAGINA PDF 79 -->

    Bank of Japan.
    World Bank.
    IMF.
    OECD.
    Fonti ufficiali.

Le fonti primarie saranno privilegiate.
Ogni fonte avrà affidabilità, provenienza e limiti
dichiarati.


5. Economic Calendar Intelligence
Ogni evento deve conservare:

    event_id.
    nome.
    paese.
    istituzione.
    categoria.
    scheduled_timestamp.
    actual_value.


<!-- PAGINA PDF 80 -->

    forecast_value.
    previous_value.
    revised_previous_value.
    publication_timestamp.
    source.
    importance.
    affected_markets.

Il motore distingue orario programmato e
pubblicazione effettiva.
La sorpresa economica deve essere calcolata
considerando unità, significato economico,
direzione interpretativa e revisioni.
Dopo una pubblicazione deve osservare la
reazione di rendimenti, dollaro, oro, Nasdaq,
volatilità e spread.
La prima reazione non è necessariamente quella
definitiva.


6. Central Bank Intelligence


<!-- PAGINA PDF 81 -->

La Federal Reserve sarà il primo riferimento.
Elementi:

    Federal Funds Rate.
    FOMC statements.
    Meeting minutes.
    Dot Plot.
    SEP.
    Conferenze stampa.
    Dichiarazioni dei membri.
    Aspettative sui tassi.
    Bilancio Fed.
    QT e liquidità.

Il sistema potrà estendersi a ECB, BoE, BoJ, SNB
e PBoC.
Deve distinguere politica attuale, politica attesa,
cambiamento delle aspettative e divergenza tra
comunicazioni ufficiali e pricing.
Regimi iniziali:


<!-- PAGINA PDF 82 -->

      Restrictive.
      Accommodative.
      Neutral.
      Easing cycle.
      Tightening cycle.
      Transition.
      Unclear.

Le etichette non rappresentano segnali
direzionali automatici.


7. Intermarket Intelligence

Oro
Variabili:

      DXY.
      Treasury Yields.
      Real Yields.
      Aspettative d'inflazione.


<!-- PAGINA PDF 83 -->

    Politica monetaria.
    Rischio geopolitico.
    Domanda rifugio.
    Liquidità.
    Posizionamento, se disponibile.
    Domanda delle banche centrali, se
    documentata.


Nasdaq
Variabili:

    Treasury Yields.
    Real Yields.
    Aspettative sui tassi.
    Condizioni finanziarie.
    Liquidità.
    Risultati societari.
    Valutazioni.
    Crescita.
    Inflazione.


<!-- PAGINA PDF 84 -->

    Sentiment e volatilità.
    Concentrazione dei componenti.

Relazioni da studiare:

    Correlazioni rolling.
    Correlazioni condizionali.
    Relazioni ritardate.
    Cambiamenti di regime.
    Divergenze.
    Reazioni agli eventi.
    Relazioni non lineari verificabili.

Correlazione non significa causalità.


8. Geopolitical Intelligence
Eventi:

    Conflitti.
    Sanzioni.
    Tensioni commerciali.


<!-- PAGINA PDF 85 -->

    Restrizioni.
    Crisi energetiche.
    Elezioni.
    Decisioni politiche.
    Interruzioni delle catene di
    approvvigionamento.

Classificazione:

    Data.
    Area.
    Attori.
    Tipologia.
    Fonte.
    Affidabilità.
    Stato di conferma.
    Durata potenziale.
    Mercati interessati.
    Canali di trasmissione.

Distinguere informazioni ufficiali, dichiarazioni


<!-- PAGINA PDF 86 -->

verificate, notizie affidabili, indiscrezioni,
opinioni e informazioni non confermate.
Notizie che riprendono la stessa fonte originaria
non sono conferme indipendenti.


9. Historical Cycle Analysis
Confronti storici:

    Restrizione monetaria.
    Riduzione dei tassi.
    Inflazione elevata.
    Crisi finanziarie.
    Cambiamenti delle aspettative.
    Espansione.
    Recessione.
    Cambiamenti della liquidità globale.

Ogni analogia considera condizioni macro,
politica monetaria, rendimenti, inflazione,
crescita, condizioni finanziarie, geopolitica e


<!-- PAGINA PDF 87 -->

comportamento dei mercati.
Le analogie generano ipotesi, non previsioni
certe.


10. Macro Context Engine
Produce una rappresentazione contenente:

    Crescita.
    Inflazione.
    Politica monetaria.
    Aspettative.
    Rendimenti nominali e reali.
    Dollaro.
    Condizioni finanziarie.
    Rischio geopolitico.
    Eventi imminenti.
    Regime.
    Incertezze.

Regimi possibili:


<!-- PAGINA PDF 88 -->

    Growth Expansion.
    Growth Slowdown.
    Inflationary Pressure.
    Disinflation.
    Stagflation Risk.
    Recession Risk.
    Monetary Tightening.
    Monetary Easing.
    Transition.
    Unknown.

Le categorie possono coesistere.
Il motore produce interpretazioni distinte per
XAUUSD e Nasdaq.
Non possiede potere di veto automatico sul
Market Intelligence Engine. Il contesto macro e
quello intraday devono essere confrontati
considerando i rispettivi orizzonti.


11. Temporal Integrity


<!-- PAGINA PDF 89 -->

Per ogni dato macro:

    Valore iniziale.
    Valore revisionato.
    Data della revisione.
    Fonte.
    Data di pubblicazione.
    Data di acquisizione.
    Periodo di riferimento.

Le analisi storiche devono usare il dato
disponibile nel momento storico esaminato.
Lo stesso principio vale per le aspettative di
mercato.


12. Macro Research
Domande di ricerca:

    Quanto è stabile la relazione tra real yields e
    oro?
    Come cambia il Nasdaq nei diversi regimi


<!-- PAGINA PDF 90 -->

    monetari?
    Quali variabili anticipano i movimenti in
    determinati contesti?
    Le reazioni ai dati inflazionistici dipendono
    dalle aspettative?
    Le sorprese occupazionali producono effetti
    differenti nei diversi cicli?

Ogni relazione deve essere testata per stabilità,
orizzonte, robustezza, spiegazioni alternative e
risultati fuori campione.


13. Criteri di accettazione
Il motore deve:

1. Raccogliere dati da fonti documentate.
2. Conservare pubblicazioni e revisioni.
3. Distinguere effettivo e atteso.
4. Ricostruire il contesto point-in-time.
5. Analizzare le politiche monetarie.
