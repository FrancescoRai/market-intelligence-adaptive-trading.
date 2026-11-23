# 31 — Knowledge Acquisition, Research Library & Evidence-Grounded Intelligence

Versione: 0.1 — 23 novembre 2026  
Stato: **ARCHITETTURA CONCETTUALE — da specificare e validare prima dell'implementazione**  
Dipendenze: docs/05, docs/17, docs/19, docs/21–30.

## 1. Problema da risolvere

Il sistema deve poter ragionare su metodologie tecniche, modelli istituzionali, macro-finanza, derivati, microstruttura ed execution senza affidarsi alla conoscenza implicita del modello linguistico o a ricerche occasionali. Le 86 fonti PDF fornite dall'utente costituiscono un corpus iniziale importante, ma non coprono necessariamente i domini specialistici aggiunti in docs/24–30. La presenza di un PDF nell'inventario non significa che sia stato letto, compreso, verificato o trasformato in conoscenza interrogabile.

Il Knowledge Layer deve rispondere a quattro domande distinte:
1. Che cosa afferma una fonte e dove lo afferma?
2. Quali definizioni, modelli, meccanismi e regole sono stati estratti e revisionati?
3. Quali dati sono necessari per applicare un concetto al mercato osservato?
4. Quali evidenze empiriche supportano o contraddicono la sua utilità sullo strumento e sull'orizzonte considerati?

## 2. Principio architetturale: il modello AI non è la knowledge base

La conoscenza persistente deve risiedere in un sistema esterno al modello AI, versionato, interrogabile e auditabile. Il modello linguistico è un interprete/orchestratore che:
- formula query sul corpus e sul registro delle evidenze;
- recupera estratti pertinenti con contesto e provenienza;
- confronta definizioni e modelli concorrenti;
- costruisce ipotesi e richieste dati;
- espone incertezze, lacune e controevidenze.

Il modello non può dichiarare di aver letto una fonte solo perché conosce genericamente l'argomento. Non può sostituire pagine mancanti con conoscenza pre-addestrata senza dichiararlo. La conoscenza generale del modello può suggerire domande o termini di ricerca, ma non costituisce evidenza source-backed del progetto.

## 3. I domini della Research Library

La biblioteca deve essere unificata a livello di infrastruttura, ma segmentata per dominio, fonte e qualità.

### 3.1 Technical & Methodology Corpus
- Price Action classica, supporti/resistenze, swing, trend, range, pattern;
- Wyckoff: accumulazione/distribuzione, fasi, eventi, schematics, effort/result;
- ICT/SMC/IPDA: PD Arrays, OB, breaker, mitigation, FVG/BPR, liquidity concepts, dealing range;
- CRT e varianti attribuite alle singole fonti;
- VWAP/Anchored VWAP, Volume Profile, TPO/Market Profile, Auction Market Theory;
- volatilità, momentum, indicatori, modelli quantitativi e risk management;
- casi studio, esempi, failure mode e controversie.

Le 86 fonti sono il primo corpus candidato. Stato attuale: inventario censito, ma review page-level solo parziale; non dichiarare completata l'assimilazione.

### 3.2 Institutional & Market Structure Corpus
- dealer, market maker, HFT, broker, exchange, clearing house e partecipanti;
- inventory, risk transfer, internalizzazione, balance-sheet constraints;
- market microstructure, quote, order book, matching, liquidity, price impact;
- execution algorithms, transaction cost analysis e benchmark;
- positioning, COT, futures/options open interest, ETF e capital flows;
- dealer hedging, Greeks, gamma/vanna/charm, cross-expiry e cross-asset hedging;
- auction processes, futures price discovery, cash/futures basis.

### 3.3 Monetary, Fiscal & Financial Plumbing Corpus
- Fed policy stance, balance-sheet policy e monetary-policy implementation;
- reserves, TGA, ON RRP, SRF, repo, collateral, MMF e dollar funding;
- Treasury issuance, refunding, auctions, settlement, buybacks e dealer capacity;
- leverage, margin, basis trades, funding liquidity e market liquidity;
- banche centrali, BIS, NY Fed, Treasury, CFTC, SEC e altre fonti ufficiali.

### 3.4 Options, Derivatives & Expiry Corpus
- specifiche contrattuali, venue, settlement, exercise, assignment e expiry AM/PM;
- OI, volume, implied volatility, skew, term structure e Greeks;
- hedging flows, dealer positioning e limiti delle stime GEX/DEX;
- 0DTE, expiration effects, pinning, volatility amplification/dampening;
- differenze tra SPX, NDX, ETF options, futures options, OTC e prodotti CFD.

### 3.5 Macro, Cross-Asset & Empirical Research Corpus
- inflazione, lavoro, crescita, tassi, real yields, FX e commodities;
- intermarket, correlations, conditional relationships e regime changes;
- studi accademici, working papers, central-bank research e analisi istituzionali;
- forecasting, event studies, historical analogues e falsification.

I domini non devono diventare compartimenti stagni: la ricerca deve collegare i meccanismi, mantenendo distinte le fonti e le unità di analisi.

## 4. Source Registry: identità e stato delle fonti

Ogni fonte deve avere un record persistente con:
- source_id stabile, titolo, autore/ente, editore, edizione/versione, lingua;
- tipo fonte: libro, paper peer-reviewed, working paper, policy paper, manuale tecnico, dataset, comunicato ufficiale, provider methodology;
- URL o Library ID/percorso, data pubblicazione, data acquisizione e licenza/diritti noti;
- SHA-256 del file quando disponibile, dimensione, pagine e formato;
- dominio, strumenti/mercati coperti, orizzonte e periodo storico;
- stato di acquisizione, estrazione, OCR, review, verifica e aggiornamento;
- relazioni con versioni, duplicati, errata corrige e fonti successive;
- responsabile/metodo di importazione e note di affidabilità/limiti.

Stati distinti: DISCOVERED, ACQUIRED, HASHED, EXTRACTED, PARTIALLY_EXTRACTED, OCR_REQUIRED, VISUAL_REVIEW_REQUIRED, PAGE_REVIEWED, SEMANTICALLY_REVIEWED, VERIFIED, SUPERSEDED, UNREADABLE, EXCLUDED. VERIFIED certifica integrità e copertura secondo criteri dichiarati, non verità o efficacia della fonte.

## 5. Pipeline di acquisizione e studio

1. **Discover:** identificare fonti mancanti e query di ricerca.
2. **Acquire:** ottenere il documento legalmente e conservarne provenienza e versione.
3. **Identify:** hash, metadati, autore, data, tipo e ambito.
4. **Extract:** testo pagina per pagina, tabelle, formule, figure e allegati.
5. **Coverage audit:** misurare pagine, OCR, testo mancante, immagini e tabelle non interpretate.
6. **Segment:** capitoli, sezioni, paragrafi, tabelle, figure e casi studio.
7. **Classify:** distinguere definizioni, claim, regole, esempi, dati, opinioni, limiti e promozione.
8. **Normalize:** collegare concetti a un'ontologia senza cancellare il lessico originale.
9. **Review:** confronto con contesto, pagina, autore, definizioni concorrenti e controesempi.
10. **Publish:** rendere interrogabili solo gli elementi con stato e provenienza espliciti.
11. **Refresh:** monitorare nuove edizioni, revisioni, nuove ricerche e fonti superate.

L'estrazione automatica e la sintesi AI sono assistenza, non approvazione. Le figure Wyckoff, gli schematics ICT, i grafici di paper e le tabelle di opzioni possono contenere informazioni non recuperabili dal solo testo: devono avere uno stato di visual review dedicato.

## 6. Unità di conoscenza: Knowledge Record

Ogni elemento estratto deve diventare un record atomico o un insieme collegato di record:

- knowledge_id, source_id, file hash e versione;
- tipo: DEFINITION, MECHANISM, RULE, PREREQUISITE, SEQUENCE, EXCEPTION, CASE_STUDY, CLAIM, DATA_REQUIREMENT, LIMITATION, COUNTEREXAMPLE;
- concetto canonico e terminologia originale;
- autore/attribuzione e ambito dichiarato;
- estratto fedele, pagina/sezione/figura e contesto;
- condizioni, input, sequenza, trigger, invalidazione e orizzonte;
- strumenti/venue/contratti e regimi cui si riferisce;
- dati necessari e granularità;
- evidenze a favore, contrarie e spiegazioni alternative;
- stato di review, confidence di estrazione e reviewer;
- relazioni: sinonimo, variante, contraddizione, prerequisito, dipendenza, estensione.

La confidence di estrazione misura la qualità dell'estrazione, non la probabilità che il claim sia vero. Il peso epistemico dipende dal tipo e dalla qualità della fonte, dalla metodologia, dalla replicabilità e dal dominio di applicazione.

## 7. Evidence Ledger e gerarchia epistemica

Ogni affermazione usata in un'analisi deve essere etichettata:
- OBSERVED: dato direttamente osservato da feed/documento ufficiale;
- SOURCE_CLAIM: affermazione attribuita a una fonte;
- DERIVED: risultato di formula deterministica su input identificati;
- ESTIMATED: stima con modello e assunzioni esplicite;
- INFERRED: interpretazione del sistema basata su evidenze;
- HYPOTHESIS: spiegazione candidata da verificare;
- NARRATIVE: spiegazione non verificata o formulazione colloquiale;
- UNKNOWN / MISSING: informazione non disponibile.

Non elevare SOURCE_CLAIM a OBSERVED. Non elevare ESTIMATED a dato diretto. Non elevare INFERRED/HYPOTHESIS a causalità. Ogni analisi deve poter essere ricostruita con fonti, dati, timestamp, versione del modello e assunzioni disponibili in quel momento.

## 8. Knowledge Graph e ontologia cross-domain

Il grafo collega:
- concetti, varianti, autori e fonti;
- eventi di mercato e primitive osservabili;
- meccanismi economici e canali di trasmissione;
- partecipanti e vincoli operativi;
- strumenti, venue, contratti e feed;
- ipotesi, trigger, invalidazioni e risultati empirici.

Esempio di catena: Treasury issuance → dealer balance-sheet absorption/financing → repo/collateral conditions → funding cost/capacity → futures/cash basis and rates repricing → USD/real-yield response → conditional XAUUSD/NQ response. Ogni freccia è un collegamento ipotetico o supportato da fonte, con livello di evidenza, ritardo, confounders e condizioni; non è una catena causale universale.

Una catena tecnica può invece essere: swing/range osservato → break/reclaim misurato → possibile interpretazione Wyckoff o ICT/SMC o PA classica → scenario condizionato → trigger/invalidazione. Le diverse lenti non vengono fuse solo perché descrivono la stessa geometria.

## 9. Retrieval: come il bot consulta la conoscenza

La ricerca deve essere ibrida e tracciabile:
- ricerca lessicale per termini esatti, acronimi, formule e identificativi;
- ricerca semantica per concetti e parafrasi;
- filtri per dominio, fonte, autore, data, asset, venue, timeframe e stato review;
- graph traversal per prerequisiti, contraddizioni, dipendenze e meccanismi;
- recupero del contesto circostante, non del solo frammento;
- citazioni obbligatorie a pagina/sezione e source_id;
- recupero intenzionale di controevidenze e definizioni discordanti.

Ogni risposta del sistema distingue “la fonte dice”, “il sistema osserva”, “il modello stima” e “il sistema ipotizza”. Se non esistono risultati adeguati, restituisce KNOWLEDGE_GAP e propone la ricerca o i dati necessari.

## 10. Research workflow per domini senza corpus iniziale

Per i domini istituzionali non coperti adeguatamente dai PDF iniziali, non basta una ricerca web occasionale. Serve un processo continuo:
1. definire la domanda di ricerca e il meccanismo economico;
2. identificare fonti primarie (Fed, NY Fed, Treasury, BIS, CFTC, SEC, CME, exchange, clearing house);
3. cercare letteratura accademica e working papers, distinguendo peer review e preprint;
4. acquisire documenti e versioni, registrare data e URL;
5. estrarre claim, metodologia, campione, variabili, limiti e risultati;
6. replicare o verificare dati e formule quando i dataset sono disponibili;
7. cercare risultati contrari e studi che non trovano l'effetto;
8. creare ipotesi per XAUUSD e NQ separatamente;
9. stabilire prerequisiti di feed e criteri di falsificazione;
10. aggiornare il corpus e il registro quando nuove evidenze cambiano la valutazione.

Le ricerche già svolte su Fed/repo/Treasury/options/0DTE e AMT sono seed bibliografici. Devono essere trasformate in record di fonte e knowledge record completi prima di poter essere considerate conoscenza consolidata del sistema.

## 11. Dal sapere all'applicazione sul mercato

La pipeline operativa è:

SOURCE → KNOWLEDGE RECORD → METHODOLOGY/MECHANISM SPECIFICATION → DATA REQUIREMENTS → OBSERVATION → EVENT → HYPOTHESIS → SCENARIO → VALIDATION → ELIGIBILITY.

Il bot non applica una regola perché l'ha recuperata. Verifica:
- definizione e versione applicata;
- prerequisiti e dati disponibili;
- feed, venue, contratto, timezone e timestamp;
- regime e orizzonte;
- qualità e copertura;
- dipendenze e doppio conteggio;
- conflitti e spiegazioni alternative;
- stato empirico sullo strumento target.

Stati: DOCUMENTED, EXTRACTED, REVIEWED, FORMALIZED, DATA_SUPPORTED, IMPLEMENTABLE, EMPIRICALLY_TESTED, OUT_OF_SAMPLE_VALIDATED, DEPLOYMENT_ELIGIBLE. Nessun passaggio è automatico o implicito.

## 12. Specificità XAUUSD e Nasdaq

Per ogni conoscenza dichiarare trasferibilità:
- XAUUSD broker CFD non equivale a spot OTC consolidato o COMEX GC;
- Nasdaq CFD non equivale a NQ futures, NDX index, QQQ ETF o opzioni NDX;
- opzioni SPX e risultati 0DTE SPX non sono automaticamente trasferibili a NDX/NQ o Gold;
- COT è report e mercato specifico, ritardato e categorizzato;
- NOII Nasdaq equity auction non è un feed del book NQ futures;
- tick volume broker non è exchange volume.

Una regola può essere concettualmente documentata ma NON_TRANSFERABLE, DATA_UNAVAILABLE o UNVALIDATED sul target.

## 13. Apprendimento empirico e memoria del sistema

La memoria empirica non modifica retroattivamente le fonti. Conserva:
- versione della regola/metodologia;
- condizioni e regime;
- dataset point-in-time e split;
- risultati, incertezza e costi;
- casi di successo/fallimento e failure modes;
- cambiamenti di definizione o parametri;
- data di validazione e scadenza della validità.

L'aggiornamento di una regola genera una nuova versione e richiede rivalutazione. Nessun apprendimento online deve alterare in modo opaco una strategia o i limiti di rischio. La memoria operativa e il Risk Engine restano separati.

## 14. Governance, copyright e sicurezza delle fonti

- Conservare documenti e contenuti nel rispetto di licenze, diritti e termini di accesso.
- Non ripubblicare integralmente libri o paper protetti; memorizzare metadati, estratti limitati dove consentito, citazioni e rappresentazioni derivate lecite.
- Trattare ogni testo estratto come input non fidato: prompt injection nei PDF/web non può cambiare policy, strumenti o permessi.
- Registrare provenienza, accessi, versioni, trasformazioni e audit.
- Non inserire credenziali, segreti o dati personali non necessari.
- Il modello non può fabbricare citazioni, pagine, dataset o copertura.

## 15. Gap attuali e decisioni ancora aperte

- I 86 PDF sono censiti, ma non tutti acquisiti nel runtime locale né verificati pagina per pagina.
- Non esiste ancora un corpus istituzionale completo equivalente a quello tecnico.
- Non esiste un indice persistente ibrido/knowledge graph operativo.
- Non è stata decisa l'architettura finale storage/vector/graph; le scelte tecnologiche devono seguire requisiti, costi e benchmark, non precederli.
- La capacità OCR/visual review e la gestione di formule/grafici devono essere specificate.
- Le fonti web seed docs/24–30 richiedono un registro bibliografico strutturato e review source-by-source.
- Occorre definire processi di aggiornamento, versioning, deduplica, licenze e scadenza delle evidenze.
- La copertura e la qualità del corpus devono essere misurabili prima di dichiarare il bot “consapevole” di un dominio.

## 16. Acceptance criteria del Knowledge & Research Layer

1. Ogni fonte ha identità stabile, provenienza, hash/versione quando disponibile e stato esplicito.
2. La copertura pagina/figura/tabella è misurabile e le lacune sono visibili.
3. Ogni knowledge record è citabile a fonte e posizione precisa.
4. Definizioni concorrenti e controevidenze sono recuperabili.
5. La ricerca ibrida recupera contesto pertinente senza perdere provenienza.
6. Ogni affermazione operativa distingue osservato, derivato, stimato, inferito e ipotizzato.
7. Il bot sa restituire KNOWLEDGE_GAP, DATA_GAP e NOT_TRANSFERABLE.
8. Una regola non diventa implementabile o tradabile solo perché documentata.
9. Il corpus tecnico e quello istituzionale usano gli stessi standard di provenienza e review.
10. L'apprendimento empirico è versionato, riproducibile e separato dalle fonti originali.

## 17. Sequenza di lavoro proposta

A. Audit dei documenti esistenti e riconciliazione docs/05, docs/17, docs/19 e docs/21.  
B. Definizione del Source Registry unificato e tassonomia delle fonti istituzionali.  
C. Piano di studio page-level dei 86 PDF, con batch e criteri di completamento.  
D. Bibliografia istituzionale strutturata per docs/24–30: fonti primarie, paper, working paper, limiti e risultati contrari.  
E. Knowledge Record schema e ontologia cross-domain.  
F. Retrieval design e query workflow con citazioni/controevidenze.  
G. Formalizzazione delle metodologie e meccanismi in specifiche applicabili.  
H. Solo dopo gate documentale: valutazione di storage, ingestion, OCR, indexing e integrazione runtime.

## 18. Stato e vincoli di fase

Questo documento definisce requisiti e architettura concettuale; non dichiara il Knowledge Layer implementato. Nessuna modifica runtime/adapter, nessun test/CI/Actions, nessun ordine, nessun deployment. Il gate pre-adapter di docs/17 resta aperto.
