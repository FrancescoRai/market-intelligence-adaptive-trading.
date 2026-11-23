# 03 KNOWLEDGE METHODOLOGY ENGINE

Fonte integrale: `Trading note.pdf`, pagine 91–102. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

<!-- PAGINA PDF 91 -->

6. Studiare relazioni intermarket.
7. Distinguere correlazione e causalità.
8. Classificare gli eventi geopolitici.
9. Produrre analogie con limiti espliciti.
10. Generare interpretazioni per strumento.
11. Mantenere separati gli orizzonti macro e
    intraday.
12. Conservare fonti e incertezze.



───



DOCUMENTO 03 — KNOWLEDGE
& METHODOLOGY ENGINE

1. Missione
Il Knowledge & Methodology Engine (KME) è
responsabile dell'acquisizione, organizzazione,
comprensione e confronto della conoscenza


<!-- PAGINA PDF 92 -->

teorica e tecnica utilizzata dal sistema.
Deve trasformare documenti e materiali in
conoscenza consultabile, verificabile e collegata
alle fonti.
Non deve limitarsi a indicizzare PDF.


2. Tipologie di materiale
    PDF.
    Libri e manuali.
    Documentazione tecnica.
    Studi e ricerche.
    Articoli.
    Indicatori.
    Script.
    Specifiche.
    Materiali formativi.
    Descrizioni di metodologie.
    Documentazione dei mercati e degli
    strumenti.


<!-- PAGINA PDF 93 -->

3. Document Ingestion
Pipeline:

1. Registrazione del documento.
2. Identificazione del formato.
3. Estrazione del testo.
4. OCR, quando necessario.
5. Suddivisione in sezioni.
6. Estrazione dei concetti.
7. Identificazione delle definizioni.
8. Collegamento delle fonti.
9. Verifica dell'estrazione.
10. Indicizzazione.
11. Pubblicazione nella Knowledge Base.

Ogni documento mantiene:

    document_id.
    titolo.
    autore.


<!-- PAGINA PDF 94 -->

    fonte.
    data.
    versione.
    formato.
    hash.
    lingua.
    stato di elaborazione.
    qualità dell'estrazione.
    riferimenti alle pagine.

Stati:

    Not Processed.
    Processing.
    Extracted.
    Partially Extracted.
    OCR Required.
    Unreadable.
    Verified.
    Needs Review.


<!-- PAGINA PDF 95 -->

L'inserimento nell'indice non equivale alla
verifica del contenuto.


4. Knowledge Model
Il sistema dovrà organizzare le conoscenze in
entità:

    Concetto.
    Definizione.
    Metodologia.
    Regola.
    Condizione.
    Pattern.
    Indicatore.
    Ipotesi.
    Evidenza.
    Fonte.
    Controversia.
    Limitazione.
    Relazione.


<!-- PAGINA PDF 96 -->

Ogni concetto deve poter essere collegato a più
fonti.
Definizioni differenti dello stesso termine
devono poter coesistere, senza essere fuse
arbitrariamente.


5. Methodology Registry
Ogni metodologia avrà una scheda autonoma:

    methodology_id.
    nome.
    versione.
    descrizione.
    origine.
    fonti.
    concetti principali.
    condizioni di applicabilità.
    regole dichiarate.
    elementi soggettivi.
    limiti.


<!-- PAGINA PDF 97 -->

    controversie.
    ipotesi verificabili.
    stato di ricerca.
    stato di validazione.

Metodologie iniziali:

    Wyckoff.
    SMC.
    ICT.
    IPDA.
    AMD/PO3.
    CRT.
    Turtle Soup.
    MSNR.
    Supply & Demand.
    Volume Profile.
    Market Structure.
    Supporto e resistenza.

Non devono essere considerate equivalenti solo


<!-- PAGINA PDF 98 -->

perché condividono termini.


6. Formalizzazione
Ogni concetto destinato all'analisi quantitativa
deve essere formalizzato.
Esempio: Fair Value Gap.
La formalizzazione dovrà indicare:

    Pattern di candele.
    Condizioni geometriche.
    Timeframe.
    Timestamp di conferma.
    Dimensione minima, se prevista.
    Regole di invalidazione.
    Eventuale trattamento delle zone
    parzialmente riempite.

Le definizioni alternative saranno versionate.
Lo stesso principio vale per Order Block, Breaker,
BOS, CHoCH, Sweep e altri concetti.


<!-- PAGINA PDF 99 -->

Non si deve assumere che un Order Block
dimostri l'esistenza di ordini istituzionali.


7. Methodology Comparison
Il motore deve confrontare:

    Definizioni.
    Presupposti.
    Condizioni.
    Elementi osservabili.
    Elementi soggettivi.
    Orizzonti.
    Limitazioni.
    Contraddizioni.
    Evidenze disponibili.

Deve distinguere:

    Fatti documentati.
    Affermazioni dell'autore.
    Interpretazioni.


<!-- PAGINA PDF 100 -->

    Ipotesi.
    Evidenze empiriche.
    Affermazioni non verificate.


8. Knowledge Retrieval
Il recupero deve considerare:

    Query semantica.
    Parole chiave.
    Concetti collegati.
    Metodologia.
    Strumento.
    Timeframe.
    Contesto.
    Fonte.
    Versione.

Ogni risposta deve poter riportare la provenienza
dei concetti utilizzati.
Il sistema deve segnalare quando una fonte non


<!-- PAGINA PDF 101 -->

è disponibile o quando il recupero è incompleto.


9. Collegamento con Research Engine
Il KME può generare domande di ricerca.
Esempio:
Una metodologia sostiene che un particolare
tipo di sweep sia più significativo durante una
determinata sessione.
Il KME registra l'affermazione e la sua fonte.
Il REVE trasforma l'affermazione in ipotesi e la
verifica quantitativamente.
Il KME non dichiara autonomamente valida la
metodologia.


10. Apprendimento della conoscenza
Il sistema può proporre:

    Nuovi collegamenti tra concetti.
    Definizioni alternative.


<!-- PAGINA PDF 102 -->

    Contraddizioni tra fonti.
    Ipotesi non esplorate.
    Aggiornamenti della Knowledge Base.

Ogni modifica deve mantenere la versione
precedente, la fonte e la motivazione.


11. Criteri di accettazione
Il KME deve:

1. Importare i formati previsti.
2. Rilevare estrazioni incomplete.
3. Conservare riferimenti alle pagine.
4. Organizzare i concetti.
5. Gestire definizioni alternative.
6. Versionare metodologie.
7. Recuperare fonti e passaggi.
8. Distinguere affermazioni e fatti.
9. Generare ipotesi verificabili.
10. Collegarsi al REVE senza sostituirlo.
