# 01 — Market Intelligence Engine

> Trasferimento integrale dal PDF sorgente **Trading note.pdf** (pagine 56–73 su 177). Testo estratto e strutturato in Markdown; non è un riassunto. Le eventuali lacune presenti nella fonte sono mantenute.

DOCUMENTO 01 — MARKET
INTELLIGENCE ENGINE

1. Missione
Il Market Intelligence Engine (MIE) osserva,
ricostruisce e interpreta le condizioni del
mercato.
Non deve limitarsi a produrre segnali BUY o
SELL.
Deve comprendere la struttura del prezzo,
individuare livelli, ricostruire eventi, riconoscere
regimi e formulare spiegazioni alternative.
Deve distinguere sempre ciò che è osservato da
ciò che è interpretato.


2. Pipeline di elaborazione
La pipeline è composta da:

1. Raw Market Data.
2. Data Validation & Normalization.
3. Quantitative Features.
4. Market Events Detection.
5. Structural Interpretation.
6. Contextual Analysis.
7. Scenario Generation.
8. Market State Publication.

Ogni fase deve avere input, output e
responsabilità definiti.


3. Acquisizione dei dati
Fonte iniziale: MetaTrader 5.
Dati:

    OHLC.
    Tick.
    Tick volume.
    Spread.

    Timestamp.
    Specifiche dello strumento.
    Informazioni sul broker.
    Altri dati disponibili.

Il sistema deve identificare correttamente i
simboli effettivi utilizzati dal broker.


4. Controllo e normalizzazione
Prima dell'analisi devono essere verificati:

    Completezza delle candele.
    Duplicazioni.
    Timestamp.
    Buchi temporali.
    Candele anomale.
    Discontinuità.
    Cambiamenti nelle specifiche.
    Coerenza tra timeframe.
    Freschezza dei dati.

Un errore di acquisizione non deve essere
interpretato come un evento di mercato.
Ogni dato normalizzato deve mantenere il
riferimento alla fonte originale.


5. Quantitative Features
Il motore calcola misure deterministiche:

    Swing high e swing low.
    Range.
    ATR.
    Volatilità realizzata.
    Ampiezza delle candele.
    Velocità del movimento.
    Compressione ed espansione.
    Distanza dai livelli.
    Frequenza dei test.
    Estensione rispetto alla struttura.
    Distribuzione dei volumi, quando i dati lo
    consentono.

Le feature non rappresentano automaticamente
una spiegazione del mercato.


6. Market Events Detection
Eventi da rilevare:

    Superamento di massimi e minimi
    precedenti.
    Rottura strutturale.
    Mancata continuazione.
    Sweep.
    Rientro in un range.
    Espansione improvvisa della volatilità.
    Compressione prolungata.
    Test ripetuti.
    Apertura e chiusura delle sessioni.
    Gap e discontinuità.

Il superamento di un massimo può essere
breakout, sweep o breakout fallito. La

classificazione dipende dagli sviluppi successivi.


7. Gerarchia informativa

 Categoria                Significato

 Facts                    Dati osservati

 Measurements             Misure calcolate

 Events                   Eventi rilevati

 Interpretations          Letture della struttura

 Hypotheses               Possibili spiegazioni

 Conditions               Condizioni
                          necessarie per
                          un'azione


Esempio:

    Fact: prezzo sopra il massimo asiatico.

    Measurement: estensione di 18 punti.
    Event: superamento del massimo.
    Interpretation: possibile sweep.
    Hypothesis A: prosecuzione rialzista.
    Hypothesis B: breakout fallito.
    Condition: rientro sotto il livello e conferma
    strutturale.


8. Market State Representation
Ogni snapshot deve contenere:


Identità e qualità

    Strumento.
    Broker.
    Simbolo.
    Timeframe.
    Timestamp.
    Ultimo aggiornamento.
    Qualità dei dati.

    Anomalie.


Condizioni

    Regime.
    Direzionalità.
    Volatilità.
    Compressione o espansione.
    Sessione.
    Condizioni di liquidità osservabili.

Regimi iniziali:

    Trend.
    Range.
    Compression.
    Expansion.
    Transition.
    Unknown.


Struttura

    Swing principali.
    Massimi e minimi.
    Struttura interna ed esterna.
    Livelli rotti e recuperati.
    Zone di interesse.
    Eventi recenti.


Obiettivi potenziali

    Previous Day High/Low.
    Previous Week High/Low.
    Previous Month High/Low.
    Session High/Low.
    POC, VAH e VAL quando affidabili.
    Swing rilevanti.
    Zone di liquidità candidate.

Ogni livello deve avere origine, timeframe,
timestamp, stato e motivazione.

9. Analisi multi-timeframe

Strategic Layer
Weekly e Daily:

   Contesto generale.
   Struttura di medio periodo.
   Zone importanti.
   Regimi.
   Obiettivi su più sessioni.


Tactical Layer
H4, H1, M30, M15:

   Struttura intraday.
   Nuovi range.
   Contraddizioni con il contesto superiore.
   Livelli e condizioni degli scenari.

Operational Layer
M5, M1 e tick:

    Reazioni vicino alle zone.
    Rifiuti.
    Accelerazioni.
    Perdita di momentum.
    Condizioni operative.

Un timeframe superiore non ha
automaticamente ragione su quello inferiore.
Una situazione intraday può essere valida anche
contro il contesto settimanale se orizzonte e
rischio sono coerenti.


10. Liquidity & Target Intelligence
Livelli da individuare:

    Equal Highs e Equal Lows.
    Previous Highs e Previous Lows.

    Swing Highs e Swing Lows.
    Session Highs e Session Lows.
    Daily, Weekly e Monthly High/Low.
    POC e Value Areas.
    Altre zone strutturali.

La rilevanza può considerare distanza,
timeframe, freschezza, numero di test, reazioni,
confluenze, volatilità e sessione.
Un punteggio di rilevanza non è una probabilità
di raggiungimento.
Ogni livello mantiene un registro storico con
stati active, tested, swept, broken o invalidated.


11. Methodology Intelligence
Metodologie candidabili:

    Wyckoff.
    IPDA.
    AMD.

   CRT.
   MSNR.
   Market Structure.
   Liquidity Analysis.
   Volume Profile.
   Order Blocks.
   Fair Value Gaps.
   Breaker e Mitigation Blocks.
   Supporto e resistenza.

Ogni metodologia è un modulo indipendente.
Output obbligatori:

   Interpretazione.
   Evidenze.
   Applicabilità.
   Contraddizioni.
   Elementi mancanti.
   Orizzonte.
   Limiti.
   Stato: applicable, partially_applicable,

   not_applicable o insufficient_data.

AMD, TrendSurfer e Contrarian saranno studiati
come fonti di concetti e logiche, non come
dipendenze operative.


12. Scenario Engine
Il motore mantiene scenari concorrenti:

   Rialzista.
   Ribassista.
   Laterale.
   Transizione, se pertinente.

Ogni scenario contiene:

   Identificativo e versione.
   Direzione.
   Orizzonte.
   Evidenze favorevoli.
   Evidenze contrarie.

   Condizioni di attivazione.
   Condizioni di invalidazione.
   Obiettivi.
   Informazioni mancanti.
   Incertezza.
   Timestamp.

Le versioni precedenti non vengono cancellate.


13. Probabilità
Le probabilità numeriche saranno consentite
solo con:

   Evento definito.
   Campione sufficiente.
   Backtest temporale.
   Validazione fuori campione.
   Calibrazione.
   Monitoraggio della deriva.

Un confidence score di un LLM non equivale a

una probabilità statistica.


14. Temporal Integrity
Ogni elemento deve conservare:

    event_timestamp.
    observed_at.
    ingested_at.
    calculated_at.
    source_timestamp.
    data_version.
    analysis_version.

Il replay deve utilizzare soltanto informazioni
disponibili in quel momento.
Gli swing che richiedono candele successive
non possono essere considerati già confermati
prima della loro conferma effettiva.


15. Output Contract

Il Market State deve includere almeno:

    instrument.
    as_of.
    data_quality.
    market_state.
    observations.
    structural_events.
    liquidity_levels.
    interpretations.
    scenarios.
    uncertainties.
    missing_information.

Gli schemi definitivi saranno versionati e validati
automaticamente.


16. Criteri di accettazione
Il MIE dovrà:

1. Acquisire e normalizzare correttamente i dati.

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
