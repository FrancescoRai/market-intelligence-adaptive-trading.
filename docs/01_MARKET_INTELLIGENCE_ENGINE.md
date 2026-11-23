# 01 — MARKET INTELLIGENCE ENGINE (MIE)
Versione documentale: 0.4 — 23 novembre 2026
Fonte primaria: `Testo incollato (2).txt`, Specifica Tecnica — Market Intelligence Engine v0.1.
Stato: trascrizione strutturata e ampliata della specifica sorgente; contratti implementativi ancora da formalizzare.

## 1. Missione del motore

Il MIE osserva, ricostruisce e interpreta le condizioni del mercato. Non è un semplice generatore BUY/SELL.

Deve:
- comprendere la struttura del prezzo su più orizzonti;
- identificare condizioni di mercato differenti;
- individuare livelli e aree potenzialmente rilevanti;
- ricostruire gli eventi precedenti al movimento attuale;
- valutare possibili destinazioni del prezzo;
- formulare spiegazioni alternative;
- riconoscere applicabilità e limiti delle metodologie;
- aggiornare l'interpretazione quando arrivano nuove informazioni;
- dichiarare esplicitamente insufficienza dei dati.

Deve distinguere osservazione diretta e interpretazione.

## 2. Pipeline di elaborazione

La pipeline è ordinata e ogni livello deve avere responsabilità e output verificabili:

1. Raw Market Data
2. Data Validation & Normalization
3. Quantitative Features
4. Market Events Detection
5. Structural Interpretation
6. Contextual Analysis
7. Scenario Generation
8. Market State Publication

### 2.1 Raw Market Data

Dati MT5 previsti:
- OHLC;
- tick;
- tick volume;
- spread;
- timestamp;
- specifiche dello strumento;
- informazioni broker;
- eventuali dati aggiuntivi effettivamente disponibili.

Mercati iniziali: XAUUSD e Nasdaq. Il nome logico va associato al simbolo reale del broker e alle relative specifiche.

### 2.2 Data Validation & Normalization

Prima dell'interpretazione verificare:
- completezza delle candele;
- duplicazioni;
- timestamp incoerenti;
- buchi temporali;
- candele anomale;
- discontinuità di prezzo;
- cambiamenti nelle specifiche dello strumento;
- coerenza tra timeframe;
- freschezza dei dati.

Un problema di acquisizione non deve essere classificato come comportamento del mercato. Ogni dato normalizzato conserva il riferimento alla fonte originaria.

### 2.3 Quantitative Features

Feature iniziali:
- swing high e swing low;
- range;
- ATR e volatilità realizzata;
- ampiezza delle candele;
- velocità del movimento;
- compressione ed espansione;
- distanza dai livelli precedenti;
- frequenza dei test di una zona;
- estensione rispetto alla struttura precedente;
- distribuzione dei volumi, solo se i dati lo consentono.

Le feature sono deterministiche e riproducibili. Non sono conclusioni interpretative.

### 2.4 Market Events Detection

Eventi da rilevare:
- superamento di un massimo/minimo precedente;
- rottura di struttura;
- mancata continuazione dopo una rottura;
- sweep di un livello;
- ritorno all'interno di un range;
- espansione improvvisa della volatilità;
- compressione prolungata;
- test ripetuti di una zona;
- apertura/chiusura sessioni;
- gap e discontinuità.

Un evento non dimostra da solo l'intenzione del mercato. Il superamento di un massimo può essere breakout, sweep o rottura fallita: la classificazione dipende dagli eventi successivi e dal contesto.

## 3. Gerarchia delle informazioni

Il MIE mantiene sei categorie distinte:

| Categoria | Significato |
|---|---|
| Facts | Dati osservati direttamente |
| Measurements | Misure calcolate |
| Events | Eventi rilevati |
| Interpretations | Letture della struttura |
| Hypotheses | Spiegazioni possibili |
| Conditions | Condizioni necessarie per un'azione |

Esempio completo:
- Fact: il prezzo supera il massimo della sessione asiatica.
- Measurement: estensione di 18 punti rispetto al massimo.
- Event: superamento del massimo precedente.
- Interpretation: possibile sweep della liquidità superiore.
- Hypothesis A: possibile continuazione rialzista.
- Hypothesis B: possibile breakout fallito.
- Condition: ritorno sotto il livello seguito da conferma strutturale può rafforzare l'ipotesi ribassista.

Il modello non deve trasformare ipotesi in fatti.

## 4. Market State Representation

Il Market State è una rappresentazione strutturata e non una semplice etichetta bullish/bearish.

### 4.1 Identità e qualità dei dati

Campi:
- strumento;
- broker;
- simbolo effettivo;
- timeframe;
- timestamp di riferimento;
- ultimo aggiornamento;
- qualità dei dati;
- anomalie.

### 4.2 Condizioni del mercato

Descrittori:
- regime;
- direzionalità;
- volatilità;
- compressione/espansione;
- sessione;
- condizioni di liquidità osservabili.

Regimi iniziali:
- Trend;
- Range;
- Compression;
- Expansion;
- Transition;
- Unknown.

Le classificazioni non sono obbligatorie né mutuamente esclusive. Sono ammesse condizioni miste e non classificabili.

### 4.3 Struttura

Il Market State include:
- swing principali;
- massimi/minimi precedenti;
- struttura interna ed esterna;
- livelli rotti e recuperati;
- zone di interesse;
- eventi recenti.

### 4.4 Obiettivi potenziali

Livelli possibili:
- Previous Day High/Low;
- Previous Week High/Low;
- Previous Month High/Low;
- Session High/Low;
- POC, VAH e VAL quando disponibili e affidabili;
- swing rilevanti;
- zone di liquidità candidate;
- altri livelli individuati dal motore.

Ogni livello conserva origine, timeframe, timestamp, stato e motivazione della rilevanza.

## 5. Modello multi-timeframe

### 5.1 Strategic Layer — Weekly e Daily

Obiettivi:
- direzione e contesto generale;
- struttura di medio periodo;
- zone importanti;
- livelli precedenti;
- regimi;
- obiettivi su più sessioni.

### 5.2 Tactical Layer — H4, H1, M30 e M15

Obiettivi:
- struttura intraday;
- sviluppi e contraddizioni rispetto al contesto strategico;
- formazione di nuovi range;
- livelli e condizioni di attivazione degli scenari.

### 5.3 Operational Layer — M5, M1 e tick se necessari

Obiettivi:
- comportamento vicino a una zona;
- reazioni e rifiuti;
- accelerazioni o perdita di momentum;
- condizioni operative;
- supporto all'esecuzione.

I timeframe sono configurabili. Una scala superiore non ha sempre ragione su quella inferiore: un'opportunità intraday può essere valida anche contro il contesto settimanale se rischio e orizzonte sono coerenti.

## 6. Liquidity & Target Intelligence

Individua livelli/aree verso cui il prezzo potrebbe essere attratto o rispetto ai quali potrebbe reagire. Non dichiara che il prezzo sia obbligato a raggiungerli.

### 6.1 Identificazione

Registro dei livelli candidati:
- Equal Highs / Equal Lows;
- Previous Highs / Previous Lows;
- Swing Highs / Swing Lows;
- Session Highs / Session Lows;
- Daily, Weekly e Monthly High/Low;
- POC e Value Areas;
- altre zone strutturalmente rilevanti.

### 6.2 Valutazione della rilevanza

Fattori:
- distanza dal prezzo;
- timeframe di origine;
- freschezza;
- numero di test;
- reazioni precedenti;
- confluenze;
- posizione rispetto al range corrente;
- volatilità;
- contesto della sessione.

Un punteggio di rilevanza non è una probabilità di raggiungimento senza validazione statistica.

### 6.3 Registro dei livelli

Campi:
- identificativo;
- strumento;
- prezzo/intervallo;
- tipo;
- timeframe origine;
- data creazione;
- numero test;
- stato: active, tested, swept, broken, invalidated;
- evidenze;
- rilevanza corrente;
- data ultimo aggiornamento.

Lo storico delle evoluzioni non viene cancellato.

## 7. Methodology Intelligence

Le metodologie sono lenti interpretative indipendenti, non regole obbligatorie:
- Wyckoff;
- IPDA;
- AMD;
- CRT;
- MSNR;
- Market Structure;
- Liquidity Analysis;
- Volume Profile;
- Order Blocks;
- Fair Value Gaps;
- Breaker e Mitigation Blocks;
- supporto e resistenza.

### 7.1 Contratto di una metodologia

Ogni modulo restituisce:
- interpretazione proposta;
- evidenze;
- condizioni di applicabilità;
- contraddizioni;
- elementi mancanti;
- orizzonte;
- limiti conosciuti;
- stato: applicable, partially_applicable, not_applicable, insufficient_data.

### 7.2 Indicatori TradingView

AMD, TrendSurfer e Contrarian sono fonti da studiare per concetti, logiche e feature potenziali; non sono dipendenze operative obbligatorie.

Procedura:
1. esaminare la logica disponibile;
2. identificare le condizioni delle classificazioni;
3. separare concetti utili e semplificazioni;
4. verificare se le informazioni siano ricostruibili autonomamente;
5. misurare il valore aggiunto su dati storici;
6. integrare solo le parti validate.

Non è ammesso un voto di maggioranza tra indicatori/metodologie.

## 8. Scenario Engine

Produce scenari concorrenti: rialzista, ribassista, laterale e di transizione quando pertinenti. Non è obbligatorio produrli tutti.

Ogni scenario contiene:
- identificativo e versione;
- direzione/natura;
- orizzonte;
- evidenze favorevoli e contrarie;
- condizioni di attivazione;
- condizioni di invalidazione;
- obiettivi potenziali;
- informazioni mancanti;
- incertezza;
- timestamp di creazione e aggiornamento.

### 8.1 Esempio di scenari concorrenti

Prezzo vicino al massimo della sessione precedente:
- A: superamento, accettazione sopra il livello, continuazione verso area superiore;
- B: superamento temporaneo, rientro sotto il massimo, perdita struttura rialzista, possibile ritorno al centro del range;
- C: consolidamento attorno al livello senza direzione definita.

Gli scenari si aggiornano in base agli eventi successivi. La versione precedente resta consultabile con il suo timestamp e le motivazioni.

### 8.2 Probabilità

Inizialmente usare descrittori qualitativi di supporto e incertezza. Le probabilità numeriche richiedono:
- definizione precisa dell'evento;
- campione sufficiente;
- backtest temporale;
- validazione OOS;
- calibrazione;
- monitoraggio della deriva.

Il confidence score LLM non è una probabilità statistica.

## 9. Temporal Integrity

Ogni elemento deve includere:
- event_timestamp;
- observed_at;
- ingested_at;
- calculated_at;
- source_timestamp;
- data_version;
- analysis_version.

Il sistema deve ricostruire le informazioni disponibili in qualsiasi istante. È vietato usare informazioni future in replay, backtest o ricostruzioni storiche. Una struttura confermata successivamente non era nota prima della conferma. Particolare attenzione agli swing point che richiedono candele successive per essere confermati.

## 10. Output Contract

Il MIE produce dati strutturati, non soltanto testo libero.

Schema illustrativo (non contratto definitivo):

```json
{
  "instrument": "XAUUSD",
  "as_of": "2026-11-20T10:00:00Z",
  "data_quality": {
    "status": "valid",
    "missing_bars": 0,
    "warnings": []
  },
  "market_state": {
    "regime": "transition",
    "volatility": "elevated",
    "directional_bias": "uncertain"
  },
  "observations": [],
  "structural_events": [],
  "liquidity_levels": [],
  "interpretations": [],
  "scenarios": [],
  "uncertainties": [],
  "missing_information": []
}
```

Gli schemi reali devono essere versionati e validati. I campi, i tipi, gli enum e le regole di coerenza sono ancora da formalizzare.

## 11. Criteri di accettazione

Il MIE è sufficientemente maturo per la fase successiva quando:
1. acquisisce e normalizza correttamente i dati MT5;
2. produce feature deterministiche e riproducibili;
3. ricostruisce la struttura multi-timeframe senza look-ahead;
4. identifica livelli precedenti e ne conserva lo storico;
5. rileva gli eventi strutturali formalizzati;
6. distingue osservazioni e interpretazioni;
7. mantiene scenari alternativi;
8. registra trigger e invalidazioni;
9. può dichiarare unknown o insufficient_data;
10. riproduce gli stessi risultati a parità di dati e versione;
11. mantiene coerenza tra replay e funzionamento live;
12. conserva provenienza e timestamp.

## 12. Funzionalità escluse dalla prima versione

Non includere inizialmente:
- tutte le metodologie contemporaneamente;
- previsione esclusivamente LLM;
- probabilità senza calibrazione;
- modifica automatica delle strategie;
- esecuzione live;
- un insieme enorme di indicatori;
- agenti che discutono continuamente;
- dipendenza obbligatoria da servizi AI esterni;
- riconoscimento di intenzioni istituzionali non verificabili.

Valutazioni successive richiedono dati e criteri di validazione.

## 13. Piano di implementazione

### Fase 1 — Data Foundation
Connessione MT5, identificazione simboli e specifiche broker, normalizzazione OHLC/tick, verifica timeframe e qualità.

### Fase 2 — Structural Foundation
Swing High/Low, Previous Day/Week/Month High/Low, Session High/Low, range, struttura, rotture e recuperi.

### Fase 3 — Liquidity Intelligence
Registro livelli, Equal Highs/Lows, zone candidate, test/sweep e rilevanza contestuale.

### Fase 4 — Market Regime
Trend, Range, Compression, Expansion, Transition, Unknown.

### Fase 5 — Advanced Structures
FVG, Order Blocks, BPR, Volume Profile dopo verifica semantica dei volumi e ulteriori strutture selezionate.

### Fase 6 — Methodology Adapters
Wyckoff, AMD/IPDA, CRT, MSNR e altri moduli selezionati.

### Fase 7 — Scenario Intelligence
Ipotesi concorrenti, trigger, invalidazioni, aggiornamento e memorizzazione delle previsioni.

## 14. Principio conclusivo

Il MIE non deve essere programmato per trovare sempre una risposta. Deve cercare la spiegazione più coerente con le informazioni disponibili, mantenere aperte alternative plausibili e riconoscere quando non dispone di elementi sufficienti. Deve verificare in quali condizioni una metodologia è utile, quando non lo è e quando il mercato suggerisce una spiegazione differente.

La qualità dipende da osservazioni, integrità temporale, memoria degli eventi e verifica delle interpretazioni.

## 15. Punti ancora da specificare (TBD)

- Definizione matematica e parametri di ogni feature.
- Regole deterministiche per swing, BOS/CHoCH, sweep, FVG, OB e BPR.
- Calendari/timezone/sessioni per ciascun broker e simbolo.
- Contratto JSON definitivo e schema di validazione.
- Soglie di qualità/freschezza dati.
- Protocollo di test per riproducibilità e confronto replay/live.
- Criteri quantitativi per la rilevanza dei livelli.
- Dataset e criteri per validare ogni adapter metodologico.

Nessun valore o soglia non presente nella fonte viene inventato in questo documento.
