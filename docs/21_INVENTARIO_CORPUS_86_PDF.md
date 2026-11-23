# 21 — Inventario e Source Registry del corpus PDF trading

Data inventario Library: 23 novembre 2026  
Stato: **INVENTARIO FILE — non equivale a studio/estrazione/validazione**  
Fonte di inventario: Libreria personale, percorso `/TRADING 📈` e PDF trading nella root.

## 1. Conteggio e perimetro

La scansione della Libreria ha restituito **87 PDF**:
- 84 file in `/TRADING 📈/`;
- 3 file nella root.

Il documento EdilMotion è escluso dal corpus trading. Restano **86 PDF candidati al corpus**:
- 84 nella cartella `/TRADING 📈/`;
- 2 nella root: `Trading note.pdf` e `Sistema Istituzionale di Trading Oro-Nasdaq.pdf`.

Il conteggio replica il perimetro operativo già concordato. La pertinenza dei singoli titoli deve comunque essere confermata leggendo il contenuto: non escludere né includere definitivamente un documento sulla sola base del nome.

## 2. Stato di conoscenza

Per ciascun file distinguere:
- INVENTORIED: nome e percorso censiti;
- HASHED: SHA-256 calcolato sul file originale;
- METADATA_EXTRACTED: pagine, dimensione, autore/titolo quando disponibili;
- TEXT_EXTRACTED: estrazione per pagina;
- OCR_REQUIRED / VISUAL_REVIEW_REQUIRED: pagine scansionate, grafici, tabelle o testo non leggibile;
- DOMAIN_CLASSIFIED: contenuti e famiglie metodologiche classificati;
- CONCEPTS_MAPPED: concetti collegati a pagina/sezione;
- RULES_FORMALIZED: definizioni operative, varianti, prerequisiti e invalidazioni;
- CASES_EXTRACTED: esempi/casi studio ricostruiti temporalmente;
- REVIEWED: revisione completata con limiti e controesempi.

Un file può avere stati diversi per testo, figure e contenuti semantici. Non esiste un singolo badge "letto" sufficiente a dichiarare il documento completato.

## 3. Regole di deduplicazione

Non cancellare o unire file sulla base del nome:
- le due versioni `Schematiche-Di-Wyckoff` sono possibili duplicati/edizioni;
- `TRADING IN THE ZONE.pdf` e `TRADING IN THE ZONE.pdf.pdf` sono possibili duplicati;
- le due parti `The_Wyckoff_Methodology_in_Dept...001_049` e `...050_122` possono essere parti consecutive;
- la versione completa `the_wyckoff_methodology_in_depth...` può sovrapporsi alle parti.

La deduplica richiede hash, page count e confronto contenuto. Versioni diverse possono contenere traduzioni, aggiornamenti o annotazioni utili e vanno conservate come fonti distinte.

## 4. Inventario iniziale

La famiglia è una **candidatura basata sul titolo**, non una classificazione del contenuto. Tutte le righe partono da UNREVIEWED.

| Source ID | Nome file | Percorso Library | Famiglia candidata | Stato | Nota |
|---|---|---|---|---|---|
| SRC-001 | 101 storie zen Nyogen Senzaki Paul Reps.pdf | `/TRADING 📈/101 storie zen Nyogen Senzaki Paul Reps.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-002 | 2_5411607188927974755.pdf | `/TRADING 📈/2_5411607188927974755.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-003 | 40 Pips al Giorno Forex Trading System Strani, Giorgio.pdf | `/TRADING 📈/40 Pips al Giorno Forex Trading System Strani, Giorgio.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-004 | 96a94ecd2ac6d6f7df112f20a10eadce-1.pdf | `/TRADING 📈/96a94ecd2ac6d6f7df112f20a10eadce-1.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-005 | Advanced_Techniques_in_Day_Trading_A_Practical_Guide_to_High_Probability.pdf | `/TRADING 📈/Advanced_Techniques_in_Day_Trading_A_Practical_Guide_to_High_Probability.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-006 | ALCHEMIST 2.00 AbayFX (1)_unlocked.pdf | `/TRADING 📈/ALCHEMIST 2.00 AbayFX (1)_unlocked.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-007 | Alchemist.WHite-Srp (1)-unlocked en-US (1).pdf | `/TRADING 📈/Alchemist.WHite-Srp (1)-unlocked en-US (1).pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-008 | Analisi_tecnica_dei_mercati_finanziari_Metodologie,_John_J_Murphy.pdf | `/TRADING 📈/Analisi_tecnica_dei_mercati_finanziari_Metodologie,_John_J_Murphy.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-009 | Antifragile by Taleb Nassim Nicholas.pdf | `/TRADING 📈/Antifragile by Taleb Nassim Nicholas.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-010 | Astro+FX+Training+Book 1 1_250912_004924.pdf | `/TRADING 📈/Astro+FX+Training+Book 1 1_250912_004924.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-011 | Business_Plan_Il_Manuale_più_Completo_per_Redigere_un_Piano_Aziendale.pdf | `/TRADING 📈/Business_Plan_Il_Manuale_più_Completo_per_Redigere_un_Piano_Aziendale.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-012 | Candlesticks,_Fibonacci,_and_Chart_Pattern_Trading_Tools_A_Synergistic.pdf | `/TRADING 📈/Candlesticks,_Fibonacci,_and_Chart_Pattern_Trading_Tools_A_Synergistic.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-013 | Capire l’economia for dummies by Roberto Fini.pdf | `/TRADING 📈/Capire l’economia for dummies by Roberto Fini.pdf` | MACRO_FINANCE_RISK_PSYCHOLOGY_CANDIDATE | UNREVIEWED |  |
| SRC-014 | Come trattare gli altri e farseli amici by Dale Carnegie.pdf | `/TRADING 📈/Come trattare gli altri e farseli amici by Dale Carnegie.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-015 | Da zero a uno by Peter Thiel.pdf | `/TRADING 📈/Da zero a uno by Peter Thiel.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-016 | Diventa chi sei - Emilie Wapnick.pdf | `/TRADING 📈/Diventa chi sei - Emilie Wapnick.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-017 | Domanda & Offerta.pdf | `/TRADING 📈/Domanda & Offerta.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-018 | f38141be-caf9-4680-8132-4009ef40cb1d_Schematiche-Di-Wyckoff-(1).pdf | `/TRADING 📈/f38141be-caf9-4680-8132-4009ef40cb1d_Schematiche-Di-Wyckoff-(1).pdf` | WYCKOFF_CANDIDATE | UNREVIEWED | Possibile duplicato/edizione |
| SRC-019 | f38141be-caf9-4680-8132-4009ef40cb1d_Schematiche-Di-Wyckoff-.pdf | `/TRADING 📈/f38141be-caf9-4680-8132-4009ef40cb1d_Schematiche-Di-Wyckoff-.pdf` | WYCKOFF_CANDIDATE | UNREVIEWED | Possibile duplicato/edizione |
| SRC-020 | Finalmente_Ho_Capito_Come_leggere_un_bilancio_by_Maurizio_De_Pra.pdf | `/TRADING 📈/Finalmente_Ho_Capito_Come_leggere_un_bilancio_by_Maurizio_De_Pra.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-021 | FOREX_ONLINE_Trading_su_Internet_nel_Mercato_delle_Valute_TRADING.pdf | `/TRADING 📈/FOREX_ONLINE_Trading_su_Internet_nel_Mercato_delle_Valute_TRADING.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-022 | G. Defendi - L'analisi tecnica e i mercati finanziari.pdf | `/TRADING 📈/G. Defendi - L'analisi tecnica e i mercati finanziari.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-023 | How to Day Trade for a Living by Andrew Aziz.pdf | `/TRADING 📈/How to Day Trade for a Living by Andrew Aziz.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-024 | How To Trade Price Action.pdf | `/TRADING 📈/How To Trade Price Action.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-025 | I_consigli_dei_grandi_trader_Le_strategie_operative_degli_investitori.pdf | `/TRADING 📈/I_consigli_dei_grandi_trader_Le_strategie_operative_degli_investitori.pdf` | MACRO_FINANCE_RISK_PSYCHOLOGY_CANDIDATE | UNREVIEWED |  |
| SRC-026 | I_quadranti_del_cashflow_Guida_per_la_libertà_finanziaria_by_Robert.pdf | `/TRADING 📈/I_quadranti_del_cashflow_Guida_per_la_libertà_finanziaria_by_Robert.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-027 | Ict .pdf | `/TRADING 📈/Ict .pdf` | ICT_SMC_CANDIDATE | UNREVIEWED |  |
| SRC-028 | Il Cigno nero by Taleb, Nassim Nicholas.pdf | `/TRADING 📈/Il Cigno nero by Taleb, Nassim Nicholas.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-029 | IL METODO DI RICHARD WYCKOFF (1873-1934).pdf | `/TRADING 📈/IL METODO DI RICHARD WYCKOFF (1873-1934).pdf` | WYCKOFF_CANDIDATE | UNREVIEWED |  |
| SRC-030 | Il Potere Del Cervello Quantico.pdf | `/TRADING 📈/Il Potere Del Cervello Quantico.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-031 | Il Trading d_Azzardo (Italian Edition) by Stefano Fanton.pdf | `/TRADING 📈/Il Trading d_Azzardo (Italian Edition) by Stefano Fanton.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-032 | Il_metodo_Warren_Buffett_I_segreti_del_piu_grande_investitore_del.pdf | `/TRADING 📈/Il_metodo_Warren_Buffett_I_segreti_del_piu_grande_investitore_del.pdf` | MACRO_FINANCE_RISK_PSYCHOLOGY_CANDIDATE | UNREVIEWED |  |
| SRC-033 | ilide.info-basic-of-crt-pr_5e58289c87c5c836b6e5d5267637faa7.pdf | `/TRADING 📈/ilide.info-basic-of-crt-pr_5e58289c87c5c836b6e5d5267637faa7.pdf` | CRT_CANDIDATE | UNREVIEWED |  |
| SRC-034 | ilide.info-crt-tbs-ebook-pr_6c8f94c8b8b8f8722642e265ac9ff1e8.pdf | `/TRADING 📈/ilide.info-crt-tbs-ebook-pr_6c8f94c8b8b8f8722642e265ac9ff1e8.pdf` | CRT_CANDIDATE | UNREVIEWED |  |
| SRC-035 | ilide_info_9_smart_money_concepts_that_every_trader_must_know_pr.pdf | `/TRADING 📈/ilide_info_9_smart_money_concepts_that_every_trader_must_know_pr.pdf` | ICT_SMC_CANDIDATE | UNREVIEWED |  |
| SRC-036 | ilide_info_crt_entry_with_tbs_and_model_1_1_pr_46994df8cba5ee73.pdf | `/TRADING 📈/ilide_info_crt_entry_with_tbs_and_model_1_1_pr_46994df8cba5ee73.pdf` | CRT_CANDIDATE | UNREVIEWED |  |
| SRC-037 | ilide_info_mastering_crt_by_maher_only_pr_7b0d09cf74759a521824946f40f6eb72.pdf | `/TRADING 📈/ilide_info_mastering_crt_by_maher_only_pr_7b0d09cf74759a521824946f40f6eb72.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-038 | ilide_info_price_action_breakdown_exclusive_price_action_trading.pdf | `/TRADING 📈/ilide_info_price_action_breakdown_exclusive_price_action_trading.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-039 | ilide_info_the_candle_range_theory_trek_v2_pr_d15cb4fc6df79a4c57a8352a8dbad8be.pdf | `/TRADING 📈/ilide_info_the_candle_range_theory_trek_v2_pr_d15cb4fc6df79a4c57a8352a8dbad8be.pdf` | CRT_CANDIDATE | UNREVIEWED |  |
| SRC-040 | Indicatori_e_oscillatori_per_il_trading_di_precisione_by_Gabriele.pdf | `/TRADING 📈/Indicatori_e_oscillatori_per_il_trading_di_precisione_by_Gabriele.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-041 | Intelligenza_Emotiva_Che_cosè_e_perché_può_renderci_felici_by_Daniel.pdf | `/TRADING 📈/Intelligenza_Emotiva_Che_cosè_e_perché_può_renderci_felici_by_Daniel.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-042 | J.J. MURPHY-ANALISI TECNICA DEI MERCATI FINANZIARI.pdf | `/TRADING 📈/J.J. MURPHY-ANALISI TECNICA DEI MERCATI FINANZIARI.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-043 | Japanese Candlestick Charting Techniques by Steve Nison.pdf | `/TRADING 📈/Japanese Candlestick Charting Techniques by Steve Nison.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-044 | L_uomo_più_ricco_di_Babilonia_by_George_S_Clason_Diana_Zerilli.pdf | `/TRADING 📈/L_uomo_più_ricco_di_Babilonia_by_George_S_Clason_Diana_Zerilli.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-045 | La dittatura delle abitudini by Charles Duhigg.pdf | `/TRADING 📈/La dittatura delle abitudini by Charles Duhigg.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-046 | La Scienza Del Diventare Ricchi.pdf | `/TRADING 📈/La Scienza Del Diventare Ricchi.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-047 | La sottile arte di fare quello - Mark Manson.pdf | `/TRADING 📈/La sottile arte di fare quello - Mark Manson.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-048 | La-gestione-del-denaro.pdf | `/TRADING 📈/La-gestione-del-denaro.pdf` | MACRO_FINANCE_RISK_PSYCHOLOGY_CANDIDATE | UNREVIEWED |  |
| SRC-049 | La_buona_logica_Imparare_a_pensare_by_Paolo_Legrenzi,_Armando_Massarenti.pdf | `/TRADING 📈/La_buona_logica_Imparare_a_pensare_by_Paolo_Legrenzi,_Armando_Massarenti.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-050 | Le 48 leggi del potere Robert Greene.pdf | `/TRADING 📈/Le 48 leggi del potere Robert Greene.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-051 | Market_Maker_Secrets_e_Book_compressed.pdf | `/TRADING 📈/Market_Maker_Secrets_e_Book_compressed.pdf` | MARKET_MODEL_CANDIDATE | UNREVIEWED |  |
| SRC-052 | Mastering_The_Smart_Money_Concept_Breakdown_Of_Forex_Market_E_Morrison.pdf | `/TRADING 📈/Mastering_The_Smart_Money_Concept_Breakdown_Of_Forex_Market_E_Morrison.pdf` | ICT_SMC_CANDIDATE | UNREVIEWED |  |
| SRC-053 | OverPerform_Impara_ad_investire_in_Borsa_Applica_le_strategie_di.pdf | `/TRADING 📈/OverPerform_Impara_ad_investire_in_Borsa_Applica_le_strategie_di.pdf` | MACRO_FINANCE_RISK_PSYCHOLOGY_CANDIDATE | UNREVIEWED |  |
| SRC-054 | PDC Academy - Manuale Completo.pdf | `/TRADING 📈/PDC Academy - Manuale Completo.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-055 | Pensa e arricchisci te stesso.pdf | `/TRADING 📈/Pensa e arricchisci te stesso.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-056 | Problem_solving_nelle_organizzazioni_idee,_metodi_e_strumenti_da.pdf | `/TRADING 📈/Problem_solving_nelle_organizzazioni_idee,_metodi_e_strumenti_da.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-057 | Quarterly Theory.pdf | `/TRADING 📈/Quarterly Theory.pdf` | MARKET_MODEL_CANDIDATE | UNREVIEWED |  |
| SRC-058 | Ross Hook.pdf | `/TRADING 📈/Ross Hook.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-059 | Scegliere,_comprare_Dinamiche_di_acquisto_in_psicologia_e_neuroscienze.pdf | `/TRADING 📈/Scegliere,_comprare_Dinamiche_di_acquisto_in_psicologia_e_neuroscienze.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-060 | simple trading book1 (1).pdf | `/TRADING 📈/simple trading book1 (1).pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-061 | Sistema Istituzionale di Trading Oro-Nasdaq.pdf | `/Sistema Istituzionale di Trading Oro-Nasdaq.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-062 | Smart Investing - Alessandro Moretti.pdf | `/TRADING 📈/Smart Investing - Alessandro Moretti.pdf` | MACRO_FINANCE_RISK_PSYCHOLOGY_CANDIDATE | UNREVIEWED |  |
| SRC-063 | Smart Money Concept, 4.0 Pro_ T - Luis Risueno Gomez.pdf | `/TRADING 📈/Smart Money Concept, 4.0 Pro_ T - Luis Risueno Gomez.pdf` | ICT_SMC_CANDIDATE | UNREVIEWED |  |
| SRC-064 | Smart_Money_Concept_SMC_Trading_Forex_market_BOS,_CHoCH,_Vekariya.pdf | `/TRADING 📈/Smart_Money_Concept_SMC_Trading_Forex_market_BOS,_CHoCH,_Vekariya.pdf` | ICT_SMC_CANDIDATE | UNREVIEWED |  |
| SRC-065 | stock market🩸.pdf | `/TRADING 📈/stock market🩸.pdf` | MACRO_FINANCE_RISK_PSYCHOLOGY_CANDIDATE | UNREVIEWED |  |
| SRC-066 | Supply & Demand.pdf | `/TRADING 📈/Supply & Demand.pdf` | SUPPLY_DEMAND_OB_CANDIDATE | UNREVIEWED |  |
| SRC-067 | Tecniche_proibite_di_persuasione,_manipolazione_e_influenza_utilizzando.pdf | `/TRADING 📈/Tecniche_proibite_di_persuasione,_manipolazione_e_influenza_utilizzando.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-068 | The_Wyckoff_Methodology_in_Dept_Ruben_Villahermosa001_049_en_it.pdf | `/TRADING 📈/The_Wyckoff_Methodology_in_Dept_Ruben_Villahermosa001_049_en_it.pdf` | WYCKOFF_CANDIDATE | UNREVIEWED | Parti 001–049 e 050–122: verificare relazione/completezza |
| SRC-069 | The_Wyckoff_Methodology_in_Dept_Ruben_Villahermosa050_122_en_it.pdf | `/TRADING 📈/The_Wyckoff_Methodology_in_Dept_Ruben_Villahermosa050_122_en_it.pdf` | WYCKOFF_CANDIDATE | UNREVIEWED | Parti 001–049 e 050–122: verificare relazione/completezza |
| SRC-070 | the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.pdf | `/TRADING 📈/the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.pdf` | WYCKOFF_CANDIDATE | UNREVIEWED | Parti 001–049 e 050–122: verificare relazione/completezza |
| SRC-071 | TPS_Strategy_240312_225335.pdf | `/TRADING 📈/TPS_Strategy_240312_225335.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-072 | Tradable Order Blocks.pdf | `/TRADING 📈/Tradable Order Blocks.pdf` | SUPPLY_DEMAND_OB_CANDIDATE | UNREVIEWED |  |
| SRC-073 | Trading dassalto TNT I by Joe Ross, Mark Cherlin.pdf | `/TRADING 📈/Trading dassalto TNT I by Joe Ross, Mark Cherlin.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-074 | TRADING IN THE ZONE.pdf | `/TRADING 📈/TRADING IN THE ZONE.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED | Possibile duplicato |
| SRC-075 | TRADING IN THE ZONE.pdf.pdf | `/TRADING 📈/TRADING IN THE ZONE.pdf.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED | Possibile duplicato |
| SRC-076 | Trading note.pdf | `/Trading note.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-077 | Trading online For Dummies - Andrea Fiorini.pdf | `/TRADING 📈/Trading online For Dummies - Andrea Fiorini.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-078 | Trading operativo sul Forex - Altri Tempi.pdf | `/TRADING 📈/Trading operativo sul Forex - Altri Tempi.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-079 | Trading operativo sul Forex by Giacomo Probo.pdf | `/TRADING 📈/Trading operativo sul Forex by Giacomo Probo.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-080 | Trading_Controllato_Le_10_leggi_per_controllare_il_mercato_Silvio.pdf | `/TRADING 📈/Trading_Controllato_Le_10_leggi_per_controllare_il_mercato_Silvio.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-081 | Trading_Forex_&_Crypto_Smart_Money_Concept_Hushpit,_Dmytro_WeLib.pdf | `/TRADING 📈/Trading_Forex_&_Crypto_Smart_Money_Concept_Hushpit,_Dmytro_WeLib.pdf` | ICT_SMC_CANDIDATE | UNREVIEWED |  |
| SRC-082 | Trading_nel_Forex,_Strategie_di_Investimento_e_Gestione_del_Capitale.pdf | `/TRADING 📈/Trading_nel_Forex,_Strategie_di_Investimento_e_Gestione_del_Capitale.pdf` | GENERAL_TRADING_CANDIDATE | UNREVIEWED |  |
| SRC-083 | Tutto su bitcoin.pdf | `/TRADING 📈/Tutto su bitcoin.pdf` | MACRO_FINANCE_RISK_PSYCHOLOGY_CANDIDATE | UNREVIEWED |  |
| SRC-084 | ultimatecandlestickbible.pdf | `/TRADING 📈/ultimatecandlestickbible.pdf` | PRICE_ACTION_TECHNICAL_CANDIDATE | UNREVIEWED |  |
| SRC-085 | Zen e la Via del Trader Samurai.pdf | `/TRADING 📈/Zen e la Via del Trader Samurai.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |
| SRC-086 | 𝚂𝚃𝚁𝙰𝙽𝙶𝙴𝚁_𝙴_𝙱𝙾𝙾𝙺🐊_1.pdf | `/TRADING 📈/𝚂𝚃𝚁𝙰𝙽𝙶𝙴𝚁_𝙴_𝙱𝙾𝙾𝙺🐊_1.pdf` | REVIEW_RELEVANCE | UNREVIEWED |  |

## 5. Prima ricerca contenuti — risultati preliminari, non review completa

La ricerca semantica nella Libreria ha già individuato fonti con contenuti rilevanti per i domini prioritari:

| Documento | Evidenza preliminare recuperata | Stato |
|---|---|---|
| `How To Trade Price Action.pdf` | Fonte candidata per price action | Da leggere per sezioni/pagine |
| `Analisi_tecnica_dei_mercati_finanziari_Metodologie,_John_J_Murphy.pdf` | Fonte candidata per analisi tecnica, trend e support/resistance | Da leggere per sezioni/pagine |
| `IL METODO DI RICHARD WYCKOFF (1873-1934).pdf` | Fonte candidata Wyckoff | Da leggere e confrontare |
| `The_Wyckoff_Methodology_in_Dept_Ruben_Villahermosa001_049_en_it.pdf` e `...050_122_en_it.pdf` | Fonti candidate su fasi, eventi e schematics Wyckoff | Da verificare continuità e duplicati |
| `the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.pdf` | Estratti preliminari su SC, AR, ST, Spring, SOS, LPS, VPOC e VWAP | Review pagina per pagina ancora necessaria |
| `Ict .pdf` | Glossario ICT: MSS, FVG, BISI/SIBI, OB, BB, MB, VI, BSL/SSL, EQH/EQL, PDH/PDL/PWH/PWL, POI, PO3, AMD e altri acronimi | Glossario iniziale, definizioni da formalizzare |
| `ilide.info-basic-of-crt-pr_5e58289c87c5c836b6e5d5267637faa7.pdf` | CRT descritto come modello reversal a struttura di tre candele, legato a PO3/Turtle Soup/HTF POI e tempo | Variante attribuita alla fonte, non definizione universale |
| `ilide_info_crt_entry_with_tbs_and_model_1_1_pr_46994df8cba5ee73.pdf`, `ilide_info_mastering_crt_by_maher_only_pr_7b0d09cf74759a521824946f40f6eb72.pdf`, `ilide_info_the_candle_range_theory_trek_v2_pr_d15cb4fc6df79a4c57a8352a8dbad8be.pdf` | Altre fonti CRT/TBS candidate | Da confrontare tra loro |
| `Smart Money Concept, 4.0 Pro_ T - Luis Risueno Gomez.pdf` e `Smart_Money_Concept_SMC_Trading_Forex_market_BOS,_CHoCH,_Vekariya.pdf` | SMC, OB, imbalance, POI, BOS/CHoCH e Volume Profile | Definizioni da confrontare, non assumere vere |
| `ilide_info_9_smart_money_concepts_that_every_trader_must_know_pr.pdf` | Order Block e zone SMC | Da verificare con le altre fonti |
| `Market_Maker_Secrets_e_Book_compressed.pdf` | Fonte candidata su market maker, delivery e modelli ICT/price delivery | Da esaminare |
| `Supply & Demand.pdf` e `Tradable Order Blocks.pdf` | Fonti candidate per zone supply/demand e OB | Da confrontare con definizioni ICT/SMC e classiche |

Gli estratti sopra sono risultati di ricerca semantica, non una lettura completa né una convalida delle affermazioni degli autori. In particolare, affermazioni come "gli ordini istituzionali restano nel blocco" o "il prezzo deve tornare a colmare il gap" sono ipotesi attribuite alla fonte, non fatti osservati dal sistema.

## 6. Priorità di studio del corpus

### Batch A — Price Action e supporti/resistenze
- Murphy, testi di analisi tecnica e Price Action;
- candlestick/chart pattern;
- support/resistance, swing, trendline, range, role reversal;
- esempi e controesempi con pagina.

### Batch B — Wyckoff
- metodo classico e schematics;
- accumulazione/distribuzione e re-accumulation/re-distribution;
- fasi A–E, PS/SC/AR/ST, Spring/Test, SOS/LPS/BU, PSY/BC/AR/ST, UT/UTAD/SOW/LPSY;
- volume spread/effort vs result dove documentati;
- sequenze incomplete, varianti e riconoscimento point-in-time.

### Batch C — ICT/SMC/IPDA
- glossario e sinonimi;
- liquidity pools, dealing range, PD arrays, FVG/imbalance, OB/breaker/mitigation;
- BOS/CHoCH/MSS, displacement, PO3/AMD, session/time models;
- definizioni discordanti e dipendenze tra concetti.

### Batch D — CRT
- confronto delle fonti CRT/TBS;
- range candle, timeframe, sweep, re-entry, time confirmation, target e invalidation;
- varianti multi-candle/multi-timeframe;
- condizioni in cui le definizioni non coincidono.

### Batch E — Volume/Auction/Reference Map
- VWAP, VPOC/POC, VAH/VAL, HVN/LVN, TPO/Market Profile;
- session/weekly/monthly/anchored references;
- dati necessari, feed, granularità, volume basis e limiti CFD.

### Batch F — resto del corpus
Tutti i restanti PDF, inclusi statistica, macroeconomia, intermarket, risk, psicologia, gestione e casi studio. Il catalogo resta aperto a metodologie non ancora nominate.

## 7. Regole di estrazione per ogni documento

1. Calcolare SHA-256, dimensione e numero pagine.
2. Estrarre testo pagina per pagina e misurare copertura.
3. Identificare capitoli, indice, autori, edizioni e lingua.
4. Segnalare figure, schematics, tabelle e pagine che richiedono OCR/visual review.
5. Creare mappa concetti con pagina/sezione e breve evidenza.
6. Separare definizioni, regole operative, esempi, casi studio, opinioni e affermazioni promozionali.
7. Per ogni regola: prerequisiti, contesto, sequenza, trigger, invalidazione, eccezioni, failure mode e dati richiesti.
8. Collegare concetti sinonimi senza fondere definizioni discordanti.
9. Collegare esempi a timestamp/strumento/timeframe quando disponibili.
10. Registrare controesempi e contenuti che contraddicono altre fonti.
11. Valutare la qualità della fonte e la verificabilità delle affermazioni, non la popolarità.
12. Conservare citazioni/pagine per audit umano.

## 8. Limiti attuali

- Questo inventario conferma la presenza di 86 PDF candidati nella Libreria, non il loro trasferimento integrale nel repository.
- Non sono ancora stati calcolati SHA-256 e page count per tutti i file.
- La ricerca semantica ha recuperato soltanto estratti pertinenti, non la totalità delle pagine.
- Alcuni file possono essere duplicati, versioni parziali o contenuti solo marginalmente pertinenti.
- Le famiglie candidate derivano dal titolo e devono essere confermate dal contenuto.
- Nessuna metodologia è dichiarata validata o profittevole.
- Non sono state apportate modifiche al runtime e non sono stati eseguiti test.

## 9. Prossima attività

Completare il Batch A (Price Action e support/resistance) con lettura delle fonti specifiche e matrice fonte→definizione→variante→prerequisiti→invalidazione. In parallelo avviare Batch B (Wyckoff) e Batch C/D (ICT/SMC/CRT) usando gli specifici PDF identificati. Aggiornare questo registro con hash, pagine e stati reali; non trasformare estratti semantici in schede formalizzate senza review.


## 10. Aggiornamento page-level — fonti Price Action

Questa sezione aggiorna lo stato di conoscenza delle fonti effettivamente consultate. La tabella inventario iniziale conserva la fotografia originaria del censimento; lo stato corrente è quello qui riportato e nei documenti source-backed docs/22 e docs/23.

| Source ID | File / Library ID | Pagine effettivamente lette in questa fase | Stato aggiornato | Limite |
|---|---|---|---|---|
| SRC-PA-01 | How To Trade Price Action.pdf — libfile_0fb99a745d808191926f5d5dbdc62af4, version 1 | PDF pp.114–134 | TEXT_EXTRACTED; DOMAIN_CLASSIFIED parzialmente; PAGE_REVIEW parziale | Non è review completa dell'intero libro né dei contenuti grafici |
| SRC-PA-02 | G. Defendi - L'analisi tecnica e i mercati finanziari.pdf — libfile_604036d8ff1081919103de6398a79ed5, version 1 | PDF pp.101–129 | TEXT_EXTRACTED; DOMAIN_CLASSIFIED parzialmente; PAGE_REVIEW parziale | Non è review completa del volume; le inferenze dell'autore su flussi/posizioni non sono dati diretti |

### Regole di stato

- Le due fonti non sono dichiarate REVIEWED o VERIFIED.
- Gli estratti e le pagine lette sono registrati in docs/22; il confronto metodologico è in docs/23.
- Gli hash SHA-256 dei PDF originali non sono stati calcolati in questa fase; non assegnare hash inventati.
- Le pagine PDF e la numerazione stampata del libro devono restare distinte.
- Le pagine con grafici/figure non sono considerate semanticamente comprese solo perché il testo circostante è stato estratto.
- Prossimo controllo: confronto con Murphy, Defendi nelle sezioni restanti, Nison, Ross e gli altri testi Price Action/S&R candidati.


## 11. Nuova estrazione parziale Price Action — SRC-PA-03

| Source ID | File / Library ID | Evidenza recuperata | Stato | Limite |
|---|---|---|---|---|
| SRC-PA-03 | ultimatecandlestickbible.pdf — libfile_80534675c3f88191bc91b758f0a46a8d | Steve Nison, Japanese Candlestick Charting Techniques (1991), pagine stampate 185–193 e 201–207 | TEXT_EXTRACTED; DOMAIN_CLASSIFIED parzialmente | PDF page mapping e review figure non completati; non dichiarare REVIEWED/VERIFIED |

La ricerca del testo ha identificato il titolo/autore e i passaggi su trendline, support/resistance, test, volume/open interest e change of polarity. Esiste anche un altro file Library intitolato Japanese Candlestick Charting Techniques by Steve Nison.pdf: non dichiararlo duplicato senza confronto di hash e contenuto.

## 12. Estrazione istituzionale preliminare — COT, OI e intermarket

| Source ID | File / Library ID | Pagine effettivamente lette | Evidenza | Stato |
|---|---|---:|---|---|
| SRC-MKT-01 | G. Defendi, L'analisi tecnica e i mercati finanziari — libfile_604036d8ff1081919103de6398a79ed5 | PDF pp.293–299 e 332–337 | Volume/OI, COT, categorie partecipanti, risk-on/off e intermarket | TEXT_EXTRACTED; PAGE_REVIEW parziale |
| SRC-MKT-02 | I consigli dei grandi trader — Le strategie operative degli investitori — libfile_d421bcc6bc28819186c4b224d94eca4a | PDF pp.263–266 | Commercial, Swap Dealer, Large Speculator, Nonreportable, spread e limiti COT sui futures finanziari | TEXT_EXTRACTED; PAGE_REVIEW parziale |
| SRC-EXEC-01 | Advanced Techniques in Day Trading: A Practical Guide to High Probability — libfile_e14bc7b1880c81919d10e94502718539 | Pagine da fissare | VWAP come execution benchmark | SEMANTIC_EXTRACTED; pagina e review da completare |

Limiti: non è una review completa delle fonti né una validazione delle interpretazioni. La tassonomia COT deve essere confrontata con le categorie ufficiali e il report type per ciascun mercato; le descrizioni dei testi non vanno generalizzate a ogni future finanziario. La fonte VWAP è orientata all'equity intraday e non autorizza trasferimenti automatici a CFD, spot OTC o futures.


## 13. Riconciliazione ID e metadati

La riconciliazione metadata-only dei record canonici SRC-001…SRC-086 è documentata in [docs/34_RICONCILIAZIONE_CORPUS_86_PDF.md](34_RICONCILIAZIONE_CORPUS_86_PDF.md). Sono stati verificati 86 ID univoci e la continuità della sequenza. Non sono stati calcolati hash/page count né eseguiti download o deduplicazione binaria.


## 14. Aggiornamento review source-backed — SRC-024

SRC-024 (`How To Trade Price Action.pdf`, Library ID `libfile_0fb99a745d808191926f5d5dbdc62af4`, version 1, 143 pagine) è stato ulteriormente revisionato nel testo delle PDF pp.2–50. Le pagine PDF pp.114–134 erano già riportate come consultate in §10. La review rimane parziale: non tutte le pagine sono coperte e non è stata eseguita una visual review sistematica delle figure. Dossier: [docs/35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md](35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md).
