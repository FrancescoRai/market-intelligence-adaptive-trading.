# PROMPT DI RIPRESA — MARKET INTELLIGENCE COERENTE

Riprendi il progetto dal repository privato `FrancescoRai/market-intelligence-adaptive-trading.`, branch `main`.

## Prima lettura obbligatoria
1. `README.md`
2. `docs/11_BLUEPRINT_OPERATIVO_MARKET_INTELLIGENCE.md` — documento guida funzionale e architetturale: leggerlo integralmente.
3. `docs/03_REGISTRO_AVANZAMENTO.md`
4. `docs/04_HANDOFF_NUOVE_CHAT.md`
5. `docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md`
6. Codice MIE/KME già presente, in particolare `features.py`, `structure.py`, `regime.py`, `liquidity.py`, `market_state.py`, `multi_timeframe.py`, `sessions.py`, `fvg.py`, `ipda.py`, `methodology.py`, `pdf_registry.py`.

## Missione
Costruire una piattaforma di Market Intelligence & Adaptive Trading per XAUUSD e Nasdaq CFD che comprenda il mercato, non una collezione di indicatori BUY/SELL. Deve ricostruire struttura, regime, liquidità, fasi, contesto macro/intermarket e scenari, conservare evidenze e divergenze, imparare tramite ricerca quantitativa e proporre opportunità solo quando supportate. Non promettere redditività.

## Regola architetturale non negoziabile
I tre Pine Script inclusi nella fonte `Sistema Istituzionale di Trading Oro-Nasdaq.pdf` (67 pagine) sono sorgenti di logiche da decomporre e riutilizzare, non tre strategie da copiare:
- TrendSurfer Pro 8.6: contesto trend, qualità/persistenza, pullback vs reversal, continuation e prove per trade management; non deve produrre ingressi ripetuti mentre la condizione resta vera.
- AMD: sequenza stateful accumulazione → possibile manipolazione → possibile espansione/distribuzione; FVG è una possibile componente/retest, non l'intero detector AMD.
- Contrarian Level Strength PRO v20 FIX: qualità contestuale dei livelli, avvicinamento, sweep, rejection/response, accettazione/rottura e valutazione contrarian; nessuno score opaco o inversione automatica.

Prima di aggiungere adapter metodologici, scomporre i tre Pine Script funzione per funzione e input per input. Questo gate non blocca primitive comuni source-agnostic o infrastruttura indipendente (per esempio data provenance, macro release verification, consensus ledger, news ingestion, replay e Risk Gate contracts), purché restino causali, versionate e senza predicate proprietari; vedere docs/17 §32.4. Creare una matrice di tracciabilità: funzione, input, output, calcolo, significato, dipendenze, causalità/repaint/look-ahead, ruolo nella pipeline, primitive condivise, adapter, test richiesti, limiti. Conservare la distinzione tra logica sorgente e interpretazione progettuale. Consultare esattamente la fonte PDF prima di affermare dettagli non già visibili.

## Pipeline richiesta
Data Foundation → misure quantitative condivise → primitive detectors → methodology adapters → Market State/Context multi-timeframe → Scenario Intelligence → Opportunity Assessment → Risk/Trade Management → Research/Validation.

Ogni detector deve avere contratto evento con ID/versione, source, instrument/timeframe, event_time/available_at, prezzi/zone, stato/lifecycle, prerequisiti, evidenze pro/contro, conferme, invalidazioni, dipendenze, missing data e qualità. No look-ahead, nessun repaint retroattivo, nessun doppio conteggio di evidenze correlate. Nessun majority vote tra indicatori.

TrendSurfer deve rappresentare uno stato persistente del trend: stato valido non equivale a nuovo ingresso. Nuova continuation solo dopo un nuovo ciclo identificabile e con limiti rischio/frequenza. Uscite e trailing devono essere valutati separatamente dagli ingressi e validati.

AMD deve essere una macchina a stati point-in-time; non retro-etichettare un range come accumulazione perché successivamente il prezzo è salito.

Contrarian Level Strength deve valutare livello + approccio + reazione + contesto + lifecycle; il livello non è forte solo perché riceve un punteggio.

La pipeline deve scoprire anche concetti e casi studio presenti negli 86 PDF pertinenti, non soltanto gli esempi nominati dall'utente o il catalogo seed.

## Prossimo lavoro concreto — aggiornamento 24 novembre 2026
1. Completare la lettura e il crosswalk dei Markdown del repository, verificando coerenza tra README, Registro, Handoff, contratti e codice; non usare riepiloghi precedenti al posto dei file correnti.
2. Review statica del nuovo envelope Macro Release Verification v0.2: verificare il wiring BLS con versioni calendario locali e mantenere BEA esplicitamente non verificato fino al relativo adapter. I test aggiunti restano non eseguiti.
3. Review statica e integrazione del Consensus Observation Ledger v0.1 e del Macro Evidence Graph v0.3; verificare che BLS sia collegato alla versione esatta e che gli altri riferimenti restino unverified. Test aggiunti ma NON ESEGUITI.
4. Review statica dell'Official Macro Actual Observation Ledger v0.1: test aggiunti ma NON ESEGUITI; CLI attuale solo manual verified transcription, non automatic extraction. Verificare release link, raw evidence hash, event/version, reference period e catena revisioni.
5. Implementare parser publisher-specific per estrazione automatica dei valori dai comunicati/tabelle ufficiali, con selezione esplicita tabella/riga/colonna/unità/periodo e prova di posizione; nessuna estrazione da headline o matching fuzzy non revisionato.
6. Definire crosswalk semantico actual↔consensus (metric definition, unit, reference period, SA, rate basis, release stage, exact event version). Solo dopo, implementare Decimal Surprise e prior revision delta come calcoli separati, senza conversioni implicite o direzione automatica.
6. Progettare e poi implementare News & Geopolitical Intelligence come dominio distinto: fonti primarie, deduplica, fact/claim classification, timestamp, correzioni, entità e market relevance point-in-time. Valutare provider/costi/licenze prima degli adapter.
7. Portare avanti il Risk Gate solo dopo pending-order exposure, margin estimation e daily risk ledger; candidate sizing non equivale a Risk Gate.
8. Proseguire la formalizzazione delle metodologie e il gate cross-source; nessun adapter TrendSurfer/AMD/Contrarian finché docs/17 §32.4 non è chiuso e approvato. Aggiungere test deterministici ma NON eseguirli; aggiornare Registro/Handoff a ogni milestone.

## Vincoli di lavoro
- Italiano, pratico e diretto; anticipa requisiti senza chiedere all'utente quali concetti implementare.
- Repository come fonte di verità; commit diretti su `main`.
- Niente PR, branch, merge, GitHub Actions o CI.
- Non eseguire test ora (aggiungerli sì); non dichiarare test o runtime come verificati.
- Zero-cost-first, Windows 11, Python locale, MT5 read-only primo connettore.
- Nessuna funzione di invio ordini in questa fase.
- Risk Engine deterministico, indipendente e non aggirabile.
- Nessun live trading senza ricerca, replay, out-of-sample, shadow, demo e autorizzazione umana.
- Nessuna probabilità numerica definita calibrata senza validazione.
- LLM locale/event-driven, mai a ogni tick e nessuna API AI a pagamento obbligatoria.
- Non bloccare lo sviluppo con audit generali dei Markdown; documentazione come bussola e handoff.
- Non confondere tick volume CFD con volume centralizzato del mercato sottostante.

Non ripartire da zero e non aggiungere un detector casuale. Prima usa il Blueprint come bussola, poi procedi con il prossimo blocco coerente.


## Requisito prodotto non negoziabile — sorveglianza e analisi macro proattiva

Il progetto deve diventare una Market Intelligence autonoma e multi-dominio, non soltanto un sistema che integra tre indicatori. Leggere integralmente anche `docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md`.

Deve monitorare prezzi/struttura/liquidità, macroeconomia, banche centrali, Fed, inflazione, lavoro, tassi, Treasury nominali e reali, USD, intermarket, geopolitica, politica economica, news e calendario. Deve produrre briefing mattutini e settimanali, aggiornamenti intraday significativi, dossier pre/post CPI/PCE/NFP/FOMC e scenari condizionati multi-orizzonte.

Per ogni evento: acquisire consenso e snapshot disponibili prima della pubblicazione, dati precedenti/revisioni, indicatori anticipatori e nowcast con fonte, scenari sopra/in linea/sotto le attese, possibili canali di trasmissione e reazione per strumento; dopo la pubblicazione confrontare actual/consensus e misurare reazione iniziale/follow-through/reversal. Niente direzioni meccaniche e niente probabilità non calibrate.

Ogni scenario deve includere evidenze pro/contro, fonti e timestamp, trigger, invalidazione, orizzonte, incertezza e dati mancanti. Conservare un Forecast Ledger immutabile point-in-time, compresi no-trade e previsioni non attivate. L'AI sintetizza e critica; calcoli e Risk Engine restano deterministici. Nessun ordine reale. Non promettere accuratezza al 100%; validare con benchmark e dati fuori campione.

La priorità tecnica immediata resta completare la matrice Pine funzione per funzione prima degli adapter, mentre la specifica macro-surveillance definisce il dominio prodotto da implementare in seguito con ordine e contratti coerenti.


### Requisito vincolante: analisi temporale ricorsiva e critica

Ogni ciclo di intelligence collega analisi giornaliera (sessione precedente/overnight), settimanale (intera settimana appena conclusa; il lunedì include il venerdì) e mensile (intero mese), oltre al regime storico di mesi/trimestri. Dichiarare sempre cutoff, timezone, periodo, sessioni, fonti e dati mancanti. Confrontare ogni aggiornamento con briefing e forecast precedenti, senza ripartire da zero né riscrivere snapshot storici.

Prima di CPI/PCE/NFP/FOMC elaborare scenari swing condizionati per oro/Nasdaq distinguendo previsione del dato, pricing, reazione iniziale, follow-through e reversal. Valutare l'ipotesi di posizionamento istituzionale solo con evidenze indipendenti e datate (COT e ritardo, futures OI/volumi, opzioni, flussi/ETF, price-volume); mai dedurre identità o intenzioni dal solo grafico. Produrre un Opportunity Assessment con trigger, invalidazione, rischio evento e possibilità esplicita di no-trade; non inviare ordini.

Comportamento non compiacente obbligatorio: contestare ipotesi deboli, cercare evidenze contrarie, segnalare contraddizioni e dati mancanti, distinguere fatti/proxy/inferenze e spiegare cosa invaliderebbe la tesi. L'obiettivo è migliorare il processo, non confermare l'utente.


### Requisito vincolante: ricerca esterna, crowd intelligence e routing adattivo

Il sistema deve confrontare le proprie analisi con ricerca accademica/istituzionale, economisti, strategist, trader e community pubbliche, per cercare conferme, contraddizioni e spiegazioni alternative. Citare fonte, autore, timestamp, strumento/orizzonte e distinguere fatti, interpretazioni e previsioni. Non seguire automaticamente il consenso.

Progettare un modulo separato di retail/social sentiment: Reddit e altre piattaforme sono candidate; Finnhub è candidato per news, calendario e dati finanziari/sentiment secondo endpoint effettivamente disponibili. Verificare API, copertura, termini/licenze, rate limit, latenza, storico, retention e costi prima di integrare; zero-cost-first senza presumere accesso gratuito. Segmentare piattaforma/strumento/finestra, misurare attenzione, direzione, intensità e dispersione, filtrare bot/spam/duplicati/sarcasmo e mostrare copertura e limiti. Non confondere sentiment retail con COT, OI, opzioni, flussi istituzionali o consenso sell-side. L'uso contrarian va testato out-of-sample e non è un segnale automatico.

Il Router deve selezionare contestualmente framework applicabili: macro/swing, Wyckoff, CRT, MSNR, IPDA/AMD, trend e contrarian possono coesistere su timeframe distinti. Separare trigger, invalidazioni e orizzonti; deduplicare evidenze e risolvere conflitti. Un solo Risk/Position Manager deterministico governa rischio ed eventuale operatività. Escludere placeholder storici (es. retail LONG 82%, valori macro/news statici) come dati non reali.


## Requisito centrale da non perdere — integrazione operativa end-to-end

Leggere docs/17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md. La Market Intelligence non è un combinatore BUY/SELL dei tre indicatori. I Pine sono sorgenti specializzate di evidenze: TrendSurfer (trend, momentum, sweep, BPR, OB, sessioni e reazioni), AMD (range/manipolazione/espansione con sequenza temporale) e Contrarian (livelli, avvicinamento, reazioni e proxy pressione). Gli adapter futuri devono conservare formule, provenance, timestamp available_at, filter mask e dipendenze, senza doppio conteggio. Nessun adapter prima dell'audit completo.

Il sistema finale deve sorvegliare prezzo/struttura/liquidità e timeframe insieme a macro/Fed/CPI/PCE/NFP/FOMC, rendimenti nominali/reali, USD/intermarket, geopolitica, news e calendario. Deve ricercare sul web fonti primarie, studi, economisti, strategist, trader e community per confermare e soprattutto confutare le proprie ipotesi. Deve avere social listening separato (Reddit e altre piattaforme candidate), con attenzione/volume, direzione, intensità, dispersione, variazione, qualità campione, bot/spam/duplicati e copertura. Finnhub/Reddit API sono candidati da verificare per endpoint, licenze, rate limit, latenza, storico e costo; non assumere accesso gratuito. Non confondere retail sentiment con COT, OI, opzioni, flussi istituzionali o sell-side consensus; l'ipotesi contrarian va validata out-of-sample.

Adaptive Methodology Router: confrontare macro/swing, TrendSurfer, AMD/IPDA, Contrarian, Wyckoff, CRT, MSNR e framework scoperti nei PDF in base a regime/timeframe/catalizzatori. Più metodologie possono coesistere su orizzonti diversi; mantenere trigger e invalidazioni separati, rilevare conflitti e deduplicare dipendenze. AI per ricerca/sintesi/critica; misure, eventi e Risk Engine deterministici. Scenari con prove pro/contro, fonti, timestamp, trigger, invalidazione, incertezza, no-trade; Forecast Ledger immutabile point-in-time.

La specifica definisce il target, non ciò che è già implementato. Proseguire l'audit Pine e non saltare direttamente agli adapter. Nessun runtime live, nessun ordine, niente Actions/CI e test non eseguiti.


### Checkpoint A-060 — 24 novembre 2026

Il primo envelope Macro Release Verification è stato portato a v0.2: identità versione evento, stato del linkage e classificazione della dichiarazione publisher. BLS richiede la corrispondenza esatta con l'archivio calendario locale; BEA resta esplicitamente non verificato in assenza del proprio calendario runtime. I record v0.1 restano leggibili come legacy. Nessun test è stato eseguito.

Prossima tranche: Consensus Observation Ledger provider-neutral, poi Decimal Surprise/prior revision delta; News & Geopolitical Intelligence come dominio separato. Continuare a sviluppare primitive source-agnostic secondo docs/17 §32.4; nessun adapter metodologico prima della chiusura del gate cross-source.


### Checkpoint A-061 — 24 novembre 2026

Il Consensus Observation Ledger provider-neutral è ora presente e collegato ad `analyze-macro` e Macro Evidence Graph v0.3. Non è un provider live e non produce ancora surprise o bias. Il prossimo blocco è l'Official Macro Actual Observation Ledger/extraction adapter, con first print/revision semantics. Decimal surprise attende la comparabilità actual/consensus. Test aggiunti ma NON ESEGUITI.


### Nota operativa A-061

Il ledger consensus richiede source_reference e distingue hash dei campi normalizzati da hash di raw provider response. Il CLI attuale usa solo `NORMALIZED_INPUT_FIELDS`; non dichiara integrità del body HTTP provider. `provider_updated_at` è source-declared; first_seen_at locale determina la disponibilità. Nessun provider è stato attivato.


### Checkpoint A-062 — 24 novembre 2026

Official Macro Actual Observation Ledger v0.1 implementato e collegato al graph. Il CLI è manual verified transcription, non parser automatico. Revisioni possono arrivare da un successivo release event ma mantengono metrica/reference period; ogni actual punta al proprio release verification ID/hash. Prossimo: parser publisher-specific, poi crosswalk actual↔consensus, poi Decimal surprise/prior revision delta. Test NON ESEGUITI.


**Actual period semantics:** every actual preserves both the measured `reference_period` and the publisher page's `publisher_release_reference_period`; they may differ when a later report revises an earlier period. The publishing period is derived from the verified release record.


### Checkpoint A-063 — 24 novembre 2026

Aggiunti inspector e exact-cell parser per tabelle HTML ufficiali, con fingerprint, coordinate, label/header esatti, raw cell text e validazione Decimal. CLI: `inspect-macro-release-tables`, `extract-macro-actual`. Questo è un primitivo deterministico; non c'è ancora auto-discovery né catalogo selettori metrici CPI/PCE/Employment. La pagina primaria verificata è l'unica sorgente; BLS Employment Summary Table B separata necessita supplementary evidence. Test sintetici NON ESEGUITI e nessuna pagina reale processata.


### Priorità aggiornata dopo A-063

Il parser exact-cell generico è stato creato. Non ripartire da un altro contratto generale: proseguire con supplementary release evidence per le pagine tabellari separate, poi creare selector pack source-specific solo dopo aver ispezionato veri snapshot HTML locali. Prima validare CPI e BEA PIO sul primary page; Employment Situation richiede il collegamento della Summary Table B come supplementary evidence. Dopo i parser e le fixture reali, costruire crosswalk actual↔consensus; Decimal surprise e prior revision delta restano bloccati fino alla comparabilità.



### Checkpoint A-064 — Supplementary Official Release Evidence (24 novembre 2026)

La tranche A-064 introduce l'archivio di pagine ufficiali supplementari collegate a una release parent già verificata. `record-macro-supplementary-evidence` archivia HTML locale con review esplicita; `inspect-macro-release-tables` può ispezionare la pagina supplementare; `analyze-macro` la espone nel Macro Evidence Graph con edge verso il parent esatto. Non è una seconda release verification. Nessun fetch live e nessun actual extraction da pagina secondaria.

Prossimo blocco: estendere `extract-macro-actual` e il ledger per conservare la doppia provenienza parent release + supplementary page, poi costruire selector pack source-specific soltanto da HTML reali acquisiti localmente. Non calcolare surprise prima della strict actual↔consensus comparability.
Commit A-064: `be79cdd7681a9c1ecad101d4e10c4a49c19bff51` su `main`. Test authored ma non eseguiti; nessun fetch live.



### Checkpoint A-065 — Supplementary exact-cell extraction (24 novembre 2026)

`extract-macro-actual` ora può estrarre da primary release HTML o da una pagina supplementary identificata nel JSON da `supplementary_evidence_id`. Il record actual conserva il parent `release_verification_id` e l'event version, ma `source_reference`/`source_evidence_sha256` identificano la pagina effettivamente letta. Macro Actual Ledger v0.2.0 mantiene la lettura dei record v0.1.0; Macro Evidence Graph v0.5.0 collega l'actual sia al parent release sia al supplementary node.

Test aggiunti ma NON ESEGUITI. Nessun HTML ufficiale reale processato. Prossimo: static review, poi acquisizione locale di BLS CPI e BEA PIO e selector pack basati su fingerprint e coordinate reali. Employment Summary Table B tramite supplementary archive. Crosswalk e surprise restano bloccati.
Commit A-065: `721557cee16caf62c2071054bc50252ac081c81d` su `main`. Test authored ma non eseguiti; nessun HTML reale processato.
