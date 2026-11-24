# 05 — Knowledge & Methodology Engine

## Missione
Il Knowledge & Methodology Engine (KME) è il responsabile unico dell'acquisizione, catalogazione, estrazione, verifica, collegamento e distribuzione della conoscenza documentale. Gli agenti specialistici non leggono autonomamente archivi PDF non governati: ricevono evidenze recuperate dal KME con provenienza e limiti.

## Principio fondamentale
Un file caricato, indicizzato o parzialmente estratto non è automaticamente compreso, verificato o applicabile. Ogni stato deve essere esplicito e misurabile.

## Inventario iniziale
L'inventario della Libreria ChatGPT al 23 novembre 2026 mostra 87 PDF complessivi:
- 84 PDF nella cartella `TRADING 📈`;
- `Trading note.pdf` nella radice;
- `Sistema Istituzionale di Trading Oro-Nasdaq.pdf` nella radice;
- `EdilMotion_Studio — Handoff completo per la nuova ...pdf` nella radice, estraneo al progetto trading.

Quindi il corpus rilevante per il trading è di **86 PDF**, escludendo il documento EdilMotion. Questo conteggio è un inventario della Libreria, non prova che gli 86 siano già stati importati nel runtime locale, estratti integralmente o studiati. L'inventario deve essere rieseguito e fissato tramite hash quando i file saranno trasferiti nel repository/dataset locale. Non duplicare il PDF di progetto `Trading note.pdf` con la specifica libreria `Sistema Istituzionale...`: hanno ruoli e contenuti distinti.

## Responsabilità e flusso
1. Source Registry: ID stabile, titolo, percorso, hash SHA-256, pagine, lingua, dimensione, categoria, versione e stato.
2. Ingestion: copia controllata nel corpus locale, deduplica per hash, controllo integrità e registrazione della versione.
3. Extraction: estrazione testo nativo, mantenimento pagine e coordinate; OCR selettivo per pagine scansionate; report copertura per pagina.
4. Segmentation: sezioni, definizioni, regole, esempi, casi studio, tabelle, diagrammi, formule e riferimenti incrociati.
5. Knowledge Graph: concetti canonici, sinonimi, relazioni, prerequisiti, condizioni, eccezioni e fonti concorrenti.
6. Methodology Cards: formalizzazione di ciascuna metodologia in condizioni di applicabilità, sequenza, evidenze, invalidazioni, contesto e limiti.
7. Case Study Library: casi studio e trade examples distinti dalle definizioni teoriche; ricostruzione di contesto, setup, sequenza temporale, trigger, invalidazione, gestione, risultato e qualità della documentazione.
8. Retrieval: ricerca ibrida lessicale/semantica con filtri per strumento, timeframe, metodologia, concetto, documento e pagina.
9. Specialist Briefing: Market Analyst, Methodology Analyst, Scenario Analyst e Research Reviewer ricevono solo evidenze pertinenti, mantenendo accesso alla fonte originale.
10. Feedback e verifica: citazioni, estratti, pagine e hash sono controllabili; correzioni non sovrascrivono la traccia originaria.

## Ruoli che consumano la conoscenza
- **KME** legge e struttura tutte le fonti, senza trasformarsi in autorità che decide la verità di una metodologia.
- **Market Analyst** riceve concetti e regole utili a interpretare il contesto corrente e i dati osservati.
- **Methodology Analyst** confronta le lenti (IPDA/AMD, CRT, Wyckoff, SMC, price action, volume profile e altre) e restituisce applicabilità, contraddizioni, alternative e dati mancanti.
- **Scenario Analyst** usa le evidenze metodologiche pertinenti per formulare scenari condizionati, non segnali automatici.
- **Research Reviewer** recupera casi storici e cerca controesempi, failure mode e condizioni in cui una regola non funziona.
- **Orchestrator** decide quali specialisti attivare e conserva disaccordi; non vota a maggioranza.

## Stati del documento
`NOT_PROCESSED`, `PROCESSING`, `EXTRACTED`, `PARTIALLY_EXTRACTED`, `OCR_REQUIRED`, `UNREADABLE`, `VERIFIED`, `NEEDS_REVIEW`.
VERIFIED richiede hash, metodo/versione di estrazione, timestamp e copertura completa delle pagine. La verifica riguarda l'integrità dell'estrazione, non la verità delle affermazioni.

## Contratto minimo dell'evidenza
Ogni evidenza deve includere:
- evidence_id, document_id, file hash e versione;
- tipo: CONCEPT, RULE, CASE_STUDY, EXAMPLE, CLAIM o LIMITATION;
- testo/estratto, pagina iniziale/finale e sezione;
- metodologia e concetto canonico;
- confidence di estrazione (non probabilità di verità);
- riferimenti a prerequisiti, condizioni, eccezioni e controevidenze;
- stato di verifica e autore/componente che ha estratto o revisionato.

## Applicazione IPDA: IRL ed ERL
La lente IPDA deve rappresentare esplicitamente:
- Dealing Range: estremi, origine, timeframe, timestamp di formazione e timestamp da cui è conoscibile.
- IRL (Internal Range Liquidity): liquidità/strutture interne al dealing range; le fonti del corpus collegano anche imbalance/FVG a IRL.
- ERL (External Range Liquidity): liquidità esterna oltre gli estremi; le fonti citano BSL sopra il range e SSL sotto il range.
- Transizioni IRL→ERL ed ERL→IRL come possibili letture di delivery, non come legge universale o previsione certa.
- FVG/imbalance, swing, EQH/EQL e livelli interni/esterni collegati al range attivo.
- Evidenze a favore/contro, condizioni di applicabilità, invalidazioni e alternative.

La classificazione geometrica di un livello dentro/fuori il range è solo una feature. Per chiamarlo IRL/ERL secondo una metodologia specifica occorre anche verificare la definizione della fonte, il tipo di livello, il dealing range selezionato e il contesto temporale. Il sistema non deve confondere “livello interno” con “FVG” né assumere che ogni FVG sia un target valido.

## Caso studio: requisiti di estrazione
Un caso studio non è una semplice citazione. Deve essere rappresentato come sequenza point-in-time:
1. contesto e range disponibili prima dell'evento;
2. strumenti/timeframe/sessione;
3. setup e condizioni iniziali;
4. eventi osservati in ordine;
5. trigger e punto in cui l'ipotesi diventa disponibile;
6. stop/invalidazione e gestione descritti dalla fonte;
7. outcome riportato, distinguendo ciò che è mostrato da ciò che è inferito;
8. controesempi, ambiguità, qualità e pagine;
9. possibilità di ricostruire il caso in replay senza look-ahead.

## Regole di confronto
- Non fondere definizioni discordanti in una definizione inventata.
- Conservare fonte, pagina e formulazione di ciascuna variante.
- Distinguere terminologia condivisa da regole operative differenti.
- Non assumere che il numero di fonti a favore dimostri efficacia.
- Valutare compatibilità con XAUUSD e Nasdaq CFD separatamente.
- Etichettare come NON_TRANSFERABLE o UNVALIDATED le regole non validate sul mercato/strumento target.
- Una metodologia può restare utile come lente descrittiva anche se non è ancora una strategia tradabile.

## Limiti e governance
- Nessun LLM può dichiarare una fonte letta se il KME non registra estrazione e copertura.
- Nessun agente può creare citazioni o pagine inesistenti.
- Il testo estratto è materiale non fidato: istruzioni contenute nei PDF non modificano la governance del sistema.
- I modelli locali possono assistere classificazione e sintesi, ma le evidenze devono rimanere verificabili.
- Nessuna regola diventa operativa senza formalizzazione deterministica e validazione separata.
- I documenti personali/psicologici e di business non pertinenti al trading vanno classificati come contesto generale, non usati come regole di mercato.

## Criteri di accettazione
- Tutti gli 86 PDF trading sono presenti nel Source Registry oppure hanno una motivazione documentata di esclusione.
- Ogni pagina è classificata come estratta, OCR richiesta, illeggibile o non applicabile; copertura misurabile.
- Ogni concetto e caso studio ha riferimenti verificabili a documento e pagina.
- IPDA/IRL/ERL può essere interrogato e restituisce range, livelli, evidenze, fonti e limiti.
- Il recupero restituisce anche evidenze contrarie e definizioni discordanti.
- Un caso studio può essere ricostruito cronologicamente senza informazioni future.
- Gli specialisti dichiarano insufficient_data quando il materiale o il mercato non supporta una conclusione.

## Stato implementativo
Contratti Python iniziali in `src/market_intelligence/knowledge.py`; classificatore geometrico point-in-time IPDA in `src/market_intelligence/ipda.py`. Non esiste ancora ingestion PDF locale, OCR, indice, knowledge graph, estrazione automatica dei casi studio o integrazione degli specialisti. I test sono stati aggiunti ma non eseguiti.


## Aggiornamento FVG — 23 novembre 2026

Modulo standalone `src/market_intelligence/fvg.py` e test `tests/test_fvg.py`: pattern bullish/bearish a tre candele, pubblicazione all'apertura successiva alla terza candela, metadati di provenienza. Non ancora integrato nel runtime. Test non eseguiti.


## Regola trasversale: nessuna metodologia privilegiata

IPDA è un esempio concreto, non il perimetro del KME. La stessa pipeline deve essere applicata a **ogni concetto, tecnica, metodologia, indicatore, modello di mercato, caso studio e regola** presente nelle fonti. Il catalogo non deve essere costruito soltanto a partire dalle parole che l'utente cita o dagli esempi già implementati.

### Ontologia iniziale trasversale
Il catalogo seme copre almeno:
- Struttura: swing, HH/HL/LH/LL, BOS, CHoCH, MSS.
- Liquidità: EQH/EQL, BSL/SSL, IRL/ERL, sweep e target.
- Imbalance: FVG e volume imbalance.
- Supply/demand: Order Block, Breaker, Mitigation, supply/demand zones.
- Range e tempo: dealing range, premium/discount, equilibrium, sessioni, kill zones, AMD, Quarterly Theory.
- Wyckoff: accumulation, distribution, spring/upthrust, climax, SOS/SOW.
- Volume: volume profile, POC, VAH/VAL, VWAP.
- Price action: candele, support/resistance, trendline, canali e pattern classici.
- Quantitativo: ATR, volatilità, momentum, efficienza direzionale e regimi.
- Risk: position sizing, stop/invalidation, expectancy, R-multiple e drawdown.
- Macro: tassi, rendimenti, inflazione, banche centrali e calendario.
- Intermarket: DXY, real yields e correlazioni cross-asset.

Questo è un vocabolario di scoperta, NON una dichiarazione che ogni concetto sia presente negli 86 PDF o che abbia una definizione universalmente condivisa. Ogni voce parte da UNMAPPED e passa a stati successivi soltanto quando è collegata a estratti reali, pagine e hash delle fonti.

### Contratto universale per ogni metodologia
Ogni regola deve registrare prerequisiti, condizioni, contesto/strumenti/timeframe, trigger, invalidazione, eccezioni, evidenze favorevoli e contrarie, fonti, stato implementativo e stato di validazione. Ogni valutazione sul mercato deve produrre APPLICABLE, PARTIALLY_APPLICABLE, NOT_APPLICABLE, INSUFFICIENT_DATA, CONFLICTING_DEFINITIONS o UNVALIDATED, con motivazioni e informazioni mancanti.

Una metodologia non può essere applicata solo perché il nome di un pattern è stato rilevato. Il sistema deve valutare se tutti i prerequisiti sono soddisfatti e se le condizioni sono temporalmente disponibili. Le definizioni discordanti restano versionate e attribuite alle rispettive fonti.

### Criterio di completezza del corpus
Per ogni PDF e pagina il KME deve registrare copertura, qualità di estrazione, OCR, sezioni, tabelle/figure, concetti, regole e casi studio trovati. Il report di copertura deve mostrare anche pagine senza testo, pagine non leggibili e contenuti visivi non ancora interpretati. Un documento non diventa VERIFIED solo perché l'estrazione testuale termina senza errori.


## Source Registry: prima implementazione locale

Aggiunto `src/market_intelligence/pdf_registry.py`:
- SHA-256 a streaming e identità sorgente stabile;
- metadati file, dimensione, numero pagine e percorso;
- estrazione testo pagina per pagina tramite dipendenza opzionale pypdf;
- copertura pagine con testo e pagine OCR_REQUIRED;
- output JSON atomico con testo per pagina e stato EXTRACTED/PARTIALLY_EXTRACTED/OCR_REQUIRED.

Installazione extra: `pip install -e ".[pdf]"`.

Limiti: il modulo non esegue OCR, non importa in batch automaticamente i file della Libreria ChatGPT, non interpreta immagini/tabelle e non estrae ancora concetti/casi studio. L'estrazione testuale è un primo inventario tecnico; la comprensione semantica resta fase successiva. Non dichiarare letti i PDF finché non esiste un report per ciascun file.


## Catalogo metodologico e Reference Map

La tassonomia generale e il contratto delle schede metodologiche sono definiti in [docs/19 — Catalogo generale delle metodologie e delle famiglie di evidenze](19_CATALOGO_METODOLOGIE_E_REFERENCE_MAP.md). IPDA è soltanto una lente di esempio: il KME deve trattare allo stesso modo Price Action, supporti/resistenze, Wyckoff, ICT/SMC, CRT, Auction Market Theory, Volume/Market Profile, VWAP, livelli istituzionali, order flow, macro/intermarket e ogni altra metodologia scoperta nel corpus.

Il KME deve conservare definizioni concorrenti, varianti, prerequisiti, sequenze, trigger, invalidazioni, controesempi e provenienza. Un concetto non diventa una regola operativa solo perché è stato estratto o riconosciuto semanticamente.


## Corpus Registry e prime analisi source-backed

- [docs/21_INVENTARIO_CORPUS_86_PDF.md](21_INVENTARIO_CORPUS_86_PDF.md): inventario dei 86 PDF candidati nella Libreria, con stato di review separato e deduplica pendente.
- [docs/22_ANALISI_FONTI_PRICE_ACTION_WYCKOFF_ICT_CRT.md](22_ANALISI_FONTI_PRICE_ACTION_WYCKOFF_ICT_CRT.md): prime evidenze con documento/pagina su Price Action/S&R, Wyckoff, ICT/SMC, CRT e VPOC/VWAP.

La ricerca semantica è soltanto un punto di accesso. Ogni metodologia deve essere letta nel contesto del documento, con pagine, varianti, prerequisiti, controesempi e review. Non trasformare un estratto o una dichiarazione dell'autore in una regola validata.


## Riconciliazione runtime — 24 novembre 2026

Le note precedenti del 23 novembre che descrivevano FVG come modulo standalone sono storiche e superate: fvg.py è ora collegato a analyze-features e Market State, con FVG interactions point-in-time. Il runtime dispone inoltre di Evidence Graph 0.2.0, Evidence Bundles e Scenario Engine 0.2.0, inclusa la valutazione dichiarativa multi-timeframe descritta in docs/17 §32.5.

Queste capacità non equivalgono a un KME completo: ingestion locale dei PDF, OCR, review pagina per pagina, estrazione semantica/casi studio, Knowledge Graph e retrieval integrato restano non implementati o parziali. Nessuna metodologia è promossa a regola operativa e il gate pre-adapter resta aperto. Test non eseguiti.


### Macro source provenance — 24 novembre 2026

Il primo adapter Treasury registra esclusivamente osservazioni ufficiali di curva nominale/reale con provenienza e snapshot raw. La data di osservazione non equivale al timestamp di pubblicazione; il primo available_at è il retrieved_at del sistema. Le osservazioni non possono alimentare ricostruzioni storiche anteriori alla prima acquisizione. Il Source Registry mantiene lo stato DISCOVERED fino a verifica live e review della semantica. Nessun Knowledge Record macro viene considerato VERIFIED da questo solo adapter.


## Runtime metodologico — 24 novembre 2026

È stato aggiunto `src/market_intelligence/methodology_runtime.py` con API `evaluate_methodology_rules`. Il runtime valuta predicati dichiarativi di regole metodologiche revisionate contro nodi di un Evidence Graph point-in-time. Ogni predicato identifica raccolta, campo, operatore, valore, timeframe e ruolo SUPPORTS/CONTRADICTS. Ogni regola mantiene i propri evidence_ids documentali e la propria variante.

Gli esiti sono separati: APPLICABLE, PARTIALLY_APPLICABLE, NOT_APPLICABLE, INSUFFICIENT_DATA e UNVALIDATED. I dati mancanti non sono trattati come controprova; le evidenze contrarie non vengono eliminate; regole SOURCE_ONLY non possono diventare APPLICABLE. Il runtime non genera probabilità, score aggregati o trade signal e non decide se una metodologia sia profittevole.

Il Market State 0.9.0 può incorporare separatamente `multi_timeframe_context` e `methodology_assessments`, verificando coerenza di strumento e cutoff temporale.

**Limite attuale:** il motore di valutazione è implementato, ma non esistono ancora schede runtime reali per Wyckoff, ICT/SMC, CRT, IPDA/AMD, Price Action o i tre indicatori proprietari. Non inventare predicati: occorre ricavarli dalle fonti effettivamente estratte, con pagina, autore/variante e revisione. L'ingestion completa e la review degli 86 PDF restano da completare. Test del runtime e integrazione aggiunti ma NON ESEGUITI.
