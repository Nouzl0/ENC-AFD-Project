# Project topic suggestions – Analýza finančních dat (ZS 2026/27)

Twenty candidate topics for the semester project, each scored on syllabus fit, fit with the course materials, appeal to the professor, and how feasible the data is.

---

## 1. What we are being graded against

**The syllabus.** It counts most, so it carries the largest weight in the scores.
- Grading: semester paper 45 %, presentation or defence 25 %, oral exam 30 %.
- The paper must use **real financial data**. The topic is the student's own choice (week 13).
- Stated goals: get, clean, merge and visualise data; apply suitable econometrics; **interpret the results economically**; tell **correlation from causality**; work reproducibly in Stata/Python.
- Each week names its own *data / finance problems*. A topic that matches them literally is a safe choice:

| Wk | Syllabus theme | Example data / problems the syllabus names |
|---|---|---|
| 1 | Data sources, cleaning, merging | stock prices, accounting data, macro series, merging sources |
| 2 | EDA, visualisation | indices, FX, **crypto, VIX**, outliers, crisis episodes, volatility |
| 3 | Regression, specification | returns, factors, firm characteristics |
| 4 | Time series I: persistence | indices, FX, rates; momentum, mean reversion, volatility |
| 5 | Time series II: shocks | **crisis data, oil and stocks, crypto; contagion, spillovers, news reactions, structural breaks** |
| 6 | Panel data, heterogeneity | firm accounting panels, **bank performance**, ownership |
| 7 | Specification, identification | macro and policy data, sector data, **external shocks** |
| 8 | Correlation vs. causality | **sanctions, political events, monetary policy announcements**; selection, reverse causality, natural experiments |
| 9 | DiD and event studies | **earnings announcements, regulatory interventions, M&A**; abnormal returns |
| 10 | Surveys, weights, matching | household finance surveys, propensity scores |
| 11 | Prediction and ML | bankruptcy, credit risk, fraud |
| 12 | Robustness, reproducibility | sensitivity, alternative specifications |
| 13 | Integration and presentation | student-chosen dataset |

**The course materials** (weeks 1–9 zips in `assignment/other/extracted/`) build towards **event studies, panel fixed effects and DiD on firm or market data**. Ready-made code and synthetic data exist for: firm cross-section regression (wk 3), asset price and event series (wk 4), event windows and market dynamics (wk 5), firm panel FE (wk 6), specification and outliers (wk 7), selection and policy panel (wk 8), DiD firm panel and event returns (wk 9). Topics that reuse this code are cheaper to build and show we followed the course.

**The audience: Prof. J. Hanousek** (from our notes).
- Math background (Charles University): will appreciate a clean identification argument and see through a vague one.
- An active GameStop trader in 2021, and made money on the shorts: knows retail and meme-stock dynamics first-hand, so a GME-related topic will interest him and also face an expert.
- Quirky and funny; likes *interesting ideas*. His pitch brief ("bum-bum-bum… convince me you're doing something interesting and have data and an idea how to do it") rewards a sharp hook over textbook safety.
- Travels to the US to visit colleagues: US market topics and US–EU comparisons are familiar ground for him.

## 2. Scoring method

Each topic gets 1–5 on four criteria:

| Criterion | Weight | Meaning |
|---|---|---|
| **S: Syllabus fit** | 40 % | How many syllabus weeks it uses, and whether the syllabus names this kind of problem |
| **M: Materials fit** | 20 % | How much of the wk 1–9 code and methods carries over |
| **P: Professor appeal** | 20 % | Hook, originality, fit with his interests |
| **F: Feasibility** | 20 % | Free data, a ~20 h workload, low risk of getting stuck |

**Score = 0.4·S + 0.2·M + 0.2·P + 0.2·F** (max 5.0). The scores are judgement calls meant to compare topics, not precise measurements.

---

## 3. Ranking overview

| Rank | # | Topic | S | M | P | F | **Score** |
|---|---|---|---|---|---|---|---|
| 1 | 1 | AI news shocks: US → EU spillovers | 5 | 5 | 5 | 4 | **4.8** |
| 2 | 2 | GameStop and the Robinhood buying restriction | 5 | 4 | 5 | 4 | **4.6** |
| 3 | 3 | Ozempic's victims: GLP-1 trial shocks | 4 | 5 | 4 | 5 | **4.4** |
| 3 | 4 | Russia exposure and European stocks (2022) | 5 | 5 | 3 | 4 | **4.4** |
| 5 | 5 | SVB collapse: which banks got punished | 5 | 4 | 4 | 3 | **4.2** |
| 6 | 6 | Liberation Day tariffs: shock and reversal | 4 | 5 | 4 | 3 | **4.0** |
| 6 | 7 | FTX collapse: crypto contagion | 4 | 4 | 4 | 4 | **4.0** |
| 6 | 8 | European rearmament: defence stocks | 4 | 4 | 3 | 5 | **4.0** |
| 6 | 9 | S&P 500 inclusion: is the effect dead? | 4 | 5 | 2 | 5 | **4.0** |
| 10 | 10 | Prediction markets and the "Trump trade" | 4 | 3 | 5 | 3 | **3.8** |
| 11 | 11 | ČNB rate decisions and the Czech market | 4 | 4 | 3 | 3 | **3.6** |
| 11 | 12 | Gas prices and energy-intensive industry | 4 | 4 | 3 | 3 | **3.6** |
| 11 | 13 | Wikipedia attention and retail trading | 3 | 3 | 5 | 4 | **3.6** |
| 11 | 14 | Post-earnings drift: does it survive? | 4 | 4 | 3 | 3 | **3.6** |
| 11 | 15 | Spot Bitcoin ETFs and crypto–equity linkage | 3 | 4 | 3 | 5 | **3.6** |
| 16 | 16 | Czech windfall tax on banks and energy | 4 | 4 | 3 | 2 | **3.4** |
| 16 | 17 | M&A announcement returns | 4 | 4 | 3 | 2 | **3.4** |
| 18 | 18 | ČNB hikes and mortgage pass-through | 3 | 3 | 2 | 4 | **3.0** |
| 19 | 19 | Stock market participation (US SCF survey) | 3 | 1 | 3 | 4 | **2.8** |
| 20 | 20 | Bankruptcy prediction: logit vs. ML | 2 | 1 | 2 | 5 | **2.4** |

---

## 4. The topics

### 1. AI news shocks: how US AI news spreads to Europe — **4.8**
- **Question:** do AI news shocks spread from the US to Europe? Are European AI-supply-chain stocks (ASML, Infineon, Schneider, Siemens Energy, SAP) more volatile and more dependent on US AI news than non-AI European stocks?
- **Events:** ChatGPT launch (30 Nov 2022); DeepSeek R1 sell-off (27 Jan 2025: Nvidia down about 17 %, and European suppliers fell that morning *before* the US open); about 15 Nvidia earnings releases.
- **Data:** yfinance daily prices for about 15 US AI, 15 EU AI and matched EU non-AI firms. AI exposure is defined by holdings of public AI ETFs. Hyperscaler capital spending from SEC EDGAR serves as motivation ("the AI investment boom").
- **Method:** rolling volatility (wk 2, 4); event study with abnormal returns (wk 5, 9); DiD of EU-AI vs. EU-non-AI × post-ChatGPT with day fixed effects (wk 6, 9); VAR and lead-lag from US to EU (wk 5).
- **Syllabus:** wk 5 almost word for word ("news reactions, spillover, structural breaks"), plus wk 2, 4, 6, 9, 12.
- **Professor:** a fresh topic with a US–EU angle and a good story; the DeepSeek timing detail is the kind of quirk he'd enjoy.
- **Weaknesses:** "AI exposure" is a judgement call (but defined by a rule); ChatGPT came during the 2022 rate shock (day fixed effects handle it); about 30 treated firms.

### 2. GameStop and the Robinhood buying restriction (Jan 2021) — **4.6**
- **Question:** on 28 Jan 2021, Robinhood and other brokers restricted *buying* in about a dozen meme stocks (a longer list followed the next day). Did the restriction itself cause the collapse in those stocks, compared with similar high-short-interest stocks that were *not* restricted?
- **Data:** yfinance prices and volume; short interest from FINRA (free, published twice a month) plus FINRA daily short-sale volume files; restricted-ticker lists from contemporary press reports.
- **Method:** natural experiment (wk 8); DiD of restricted vs. matched unrestricted high-short-interest stocks (wk 9); outliers and extreme returns as a theme (wk 2 and the wk 7 outlier lecture); contagion and co-movement among meme stocks (wk 5).
- **Syllabus:** a textbook wk 8 natural experiment plus wk 9 regulatory or intervention-style event, and wk 2/7 extreme observations.
- **Professor:** the strongest hook on the list, since he traded it. That's double-edged: he will know details we don't, so the analysis must be careful and humble. A good pitch line: "You traded it; we want to measure what the brokers' buy button did."
- **Weaknesses:** several restricted tickers were later delisted or renamed (BBBY, EXPR, NAKD), so yfinance history is missing and we'd need survivorship handling or alternative sources; small treated group; a matched control group is essential.

### 3. Ozempic's victims: weight-loss drug trial shocks — **4.4**
- **Question:** when GLP-1 trial results landed, did markets reprice the expected "losers": snack makers, dialysis providers, sleep-apnea and diabetes device makers?
- **Events:** SELECT cardiovascular results (8 Aug 2023); FLOW kidney trial stopped early for efficacy (10 Oct 2023, after which DaVita and Fresenius fell sharply); Novo and Lilly earnings releases.
- **Data:** yfinance only; a "loser" basket against a same-sector control basket, US and EU firms.
- **Method:** multi-event study with abnormal returns by industry (wk 5, 9); DiD of losers vs. controls (wk 9); regression of returns on firm characteristics (wk 3).
- **Syllabus:** wk 5 news reactions and wk 9 event study; directly reuses the wk 9 event-returns code.
- **Professor:** memorable and slightly absurd ("the drug that crashed a dialysis company"), which suits his humour.
- **Weaknesses:** the selection of loser firms is subjective and must be justified up front; effects may be concentrated in a few firms.

### 4. Russia exposure and European stock returns after 24 Feb 2022 — **4.4**
- **Question:** did European firms operating in Russia lose more value after the invasion, and did announcing an exit help?
- **Data:** yfinance prices for STOXX 600 firms; exposure from the public Yale CELI "Leave Russia" classification; STOXX, VIX and Brent as controls.
- **Method:** event study (wk 5, 9); firm and day fixed-effects DiD (wk 6, 9); cross-section of returns on exposure (wk 3, 7); matching on sector and size (wk 10 preview).
- **Syllabus:** wk 8 names *sanctions and political events* explicitly; strong across wk 3–9.
- **Professor:** solid but heavily studied, so low novelty.
- **Weaknesses:** firms didn't choose Russia exposure at random (energy and industrials dominate); the exposure classification changes over time.

### 5. SVB collapse: which banks did the market punish? (March 2023) — **4.2**
- **Question:** after SVB failed (10 Mar 2023), did regional banks with larger unrealized securities losses and more uninsured deposits fall more?
- **Data:** yfinance bank prices; FDIC BankFind API / call reports (uninsured deposits, held-to-maturity securities losses), all free. Optional: European banks around the Credit Suisse rescue (19 Mar).
- **Method:** event study (wk 9); cross-section of returns on balance-sheet weaknesses measured before the shock (wk 3, 7); bank panel (wk 6).
- **Syllabus:** wk 6 names *bank performance* explicitly; wk 5 contagion; wk 9.
- **Professor:** a serious finance question with a clear mechanism; US banking ties in with his US contacts.
- **Weaknesses:** linking tickers to FDIC bank IDs (holding company vs. bank) takes manual work; a popular topic in academic papers.

### 6. Liberation Day tariffs: shock and reversal (April 2025) — **4.0**
- **Question:** did firms with more US revenue fall more on 2 Apr 2025 and recover more after the 90-day pause on 9 Apr?
- **Data:** yfinance; exposure from sector proxies or the geographic revenue breakdown in annual reports for about 50 firms.
- **Method:** event study on both events, where the reversal acts as a built-in check (wk 9); DiD of exposed vs. domestic firms (wk 9); policy-shock identification (wk 7).
- **Syllabus:** wk 7 *policy data and external shocks*, wk 8 political events, wk 9.
- **Professor:** topical, US–EU, and a nice reversal story.
- **Weaknesses:** collecting revenue exposure by hand; very noisy market weeks with many announcements.

### 7. FTX collapse: crypto contagion (Nov 2022) — **4.0**
- **Question:** how did the FTX collapse spread across crypto assets and crypto-linked stocks (Coinbase, MicroStrategy, Silvergate)? Did assets with FTX or Alameda ties fall more?
- **Data:** yfinance crypto and stock prices; FTX/Alameda ties from public bankruptcy filings and press reporting.
- **Method:** event study (wk 5, 9); volatility clustering and spillovers (wk 5); cross-section of returns on FTX ties (wk 3).
- **Syllabus:** wk 2 and wk 5 explicitly mention crypto and contagion.
- **Professor:** a fun fraud story with a market-structure angle.
- **Weaknesses:** crypto returns are extremely noisy; the "FTX ties" measure is rough; few traditional stocks to work with.

### 8. European rearmament: defence stocks — **4.0**
- **Question:** how did European defence stocks (Rheinmetall, BAE, Saab, Leonardo, Thales) react to geopolitical news compared with US defence firms?
- **Events:** 24 Feb 2022; 28 Feb 2025 (Oval Office meeting); 4 Mar 2025 (ReArm Europe); 18 Mar 2025 (German debt-brake vote).
- **Data:** yfinance only.
- **Method:** multi-event study; DiD of EU vs. US defence; structural break in volatility and market beta (wk 5).
- **Syllabus:** wk 5, 7 (external shocks), 8 (political events), 9.
- **Professor:** topical, but an obvious choice.
- **Weaknesses:** about 10 EU firms; whether US defence firms are a fair comparison is debatable.

### 9. S&P 500 index inclusion: is the effect dead? — **4.0**
- **Question:** stocks used to jump when added to the S&P 500. Has the effect shrunk as passive investing grew?
- **Data:** Wikipedia's S&P 500 changes table (announcement dates, hundreds of events) plus yfinance.
- **Method:** classic event study (wk 9); regression of returns on year, size and liquidity (wk 3); robustness (wk 12).
- **Syllabus:** wk 9 core method, done very cleanly.
- **Professor:** the most statistically rigorous option but the least exciting.
- **Weaknesses:** survivorship bias from removed firms; a well-known result.

### 10. Prediction markets and the "Trump trade" (2024 election) — **3.8**
- **Question:** did stocks expected to benefit from a Trump win (crypto, private prisons, Tesla, banks) or lose from it (clean energy) move with **Polymarket election odds** day by day?
- **Data:** Polymarket public price history (the API needs checking first); yfinance.
- **Method:** time-series regression of returns on daily odds changes (wk 4); event study around the debate and election night (wk 9); political events (wk 8).
- **Syllabus:** wk 8 political events, wk 4 time series.
- **Professor:** very appealing to a math person (odds as a continuous treatment) with a US connection.
- **Weaknesses:** Polymarket data access needs checking; odds and stocks respond to the same news, so cause and effect are hard to separate; politically charged.

### 11. ČNB rate decisions and the Czech market — **3.6**
- **Question:** how do the PX index, EUR/CZK and Czech bank stocks react to ČNB decisions, and does the surprise matter more than the decision itself?
- **Data:** ČNB decision history and the ARAD database; Stooq prices; PRIBOR/FRA moves as the surprise measure.
- **Method:** event study across about 80 decisions (wk 9); regression of returns on the surprise (wk 3).
- **Syllabus:** wk 8 names *monetary policy announcements* explicitly.
- **Professor:** a local angle, though less exciting.
- **Weaknesses:** a small, illiquid PX; building the surprise measure is hard; weak expected statistical power.

### 12. Gas prices and energy-intensive industry (2021–23) — **3.6**
- **Question:** did gas-intensive sectors become more sensitive to Dutch TTF gas prices during the crisis?
- **Data:** TTF futures (yfinance `TTF=F`, history depth needs checking); stock prices; Eurostat energy intensity.
- **Method:** panel with gas-price changes × energy intensity (wk 6, 7); rolling betas (wk 4).
- **Syllabus:** wk 5 *oil and stocks*, wk 6, wk 7 sector data.
- **Professor:** solid and European, but not exciting.
- **Weaknesses:** gas prices move with the whole economy; mapping firms to sectors.

### 13. Wikipedia attention and retail trading — **3.6**
- **Question:** does a jump in public attention to a stock (Wikipedia page views) predict next-day returns and volatility? GameStop serves as the case study.
- **Data:** Wikimedia Pageviews API (free, reliable); yfinance.
- **Method:** firm × day panel with lagged attention (wk 6); Granger causality (wk 5); reverse-causality discussion (wk 8).
- **Syllabus:** wk 4, 6, 8, but not causal.
- **Professor:** a meme-stock angle and a novel data source.
- **Weaknesses:** price moves also drive attention; can only claim lead-lag relationships.

### 14. Post-earnings drift: does it survive? — **3.6**
- **Question:** after an earnings surprise, do prices keep drifting in the same direction, and is that weaker now than it used to be?
- **Data:** yfinance earnings dates with EPS estimates and actuals (history is limited to recent years); prices.
- **Method:** event study (wk 9); regression of returns on the surprise (wk 3).
- **Syllabus:** wk 9 names *earnings announcements* explicitly.
- **Professor:** classic but unoriginal.
- **Weaknesses:** free history of earnings surprises is short and patchy.

### 15. Spot Bitcoin ETFs and crypto–equity linkage (Jan 2024) — **3.6**
- **Question:** did BTC's correlation and volatility spillover with US equities change after the spot ETF approval (10 Jan 2024)?
- **Data:** yfinance and FRED (BTC, ETH, SPY, QQQ, VIX).
- **Method:** rolling correlation (wk 2, 4); stationarity tests, VAR and Granger causality (wk 5); structural break test; ETH as a placebo.
- **Syllabus:** wk 2, 4, 5 (crypto named).
- **Professor:** mildly interesting.
- **Weaknesses:** a single event with no control group means weak causality.

### 16. Czech windfall tax on banks and energy (2022–23) — **3.4**
- **Question:** how did the excess-profit tax affect valuations of ČEZ, KB and Moneta compared with untaxed CEE and European peers?
- **Data:** Stooq; the legislative timeline; peers in PL, AT, HU.
- **Method:** multi-event study; DiD; synthetic control as an optional extra.
- **Syllabus:** wk 7, 8, 9 (*regulatory intervention*).
- **Professor:** local relevance, but small.
- **Weaknesses:** about 5–8 treated firms; blurred event dates; energy prices moved at the same time.

### 17. M&A announcement returns — **3.4**
- **Question:** do acquirers lose and targets gain on announcement, and does deal size or a cross-border deal matter?
- **Data:** proper deal databases (SDC) are paywalled, so we'd build a sample from Wikipedia's lists of largest acquisitions or SEC 8-K filings.
- **Method:** event study (wk 9); regression of returns on deal characteristics (wk 3).
- **Syllabus:** wk 9 names *M&A* explicitly.
- **Professor:** classic.
- **Weaknesses:** building the deal sample by hand is the bottleneck; unoriginal.

### 18. ČNB hikes and mortgage pass-through (2021–23) — **3.0**
- **Question:** how fast did ČNB hikes pass through to mortgage rates, lending volumes and house prices, compared with euro-area Slovakia?
- **Data:** ČNB ARAD, ČSÚ, NBS/ECB, all free.
- **Method:** stationarity tests, VAR and impulse responses (wk 4, 5).
- **Syllabus:** wk 4, 5, 7 (macro data).
- **Professor:** local, but dry.
- **Weaknesses:** few macro observations; no stock-market element; little use of the course's firm-level code.

### 19. Stock market participation (US Survey of Consumer Finances) — **2.8**
- **Question:** what predicts whether households own stocks (income, education, financial literacy), and how much do survey weights change the answer?
- **Data:** US SCF, free with survey weights.
- **Method:** weighted vs. unweighted estimates; logit; propensity-score matching (wk 10).
- **Syllabus:** wk 10 names household finance surveys explicitly, but the course hasn't covered it yet.
- **Professor:** decent, but far from markets.
- **Weaknesses:** no course materials yet; SCF multiple-imputation structure is fiddly.

### 20. Bankruptcy prediction: logit vs. machine learning — **2.4**
- **Question:** do tree and ensemble models beat a logit and the Altman Z-score at predicting firm failure?
- **Data:** UCI Polish Companies Bankruptcy dataset (or Lending Club loans for credit risk).
- **Method:** train/test split, AUC, feature importance (wk 11).
- **Syllabus:** wk 11 only; predictive, not causal.
- **Professor:** a standard Kaggle exercise.
- **Weaknesses:** skips the course's core (time series, panel data, causality); no materials yet.

---

## 5. Recommendation

| If you want… | Pick |
|---|---|
| The best overall score (syllabus, materials and pitch) | **#1 AI news shocks** |
| The biggest reaction from Hanousek | **#2 GameStop / Robinhood restriction**, but expect expert questions |
| The easiest data with a memorable story | **#3 Ozempic's victims** |
| The most rigorous finance project | **#5 SVB** |

**Suggested decision:** #1 or #2.
- #1 is safer: fresh, the data is easy, and it maps cleanly onto wk 5 and wk 9.
- #2 has the higher upside with this professor: a natural experiment he lived through, and a real DiD design. The cost is that he'll check every detail.
- Either way, run a one-hour data sanity check before Monday (DeepSeek day for #1, the restricted tickers on 28 Jan 2021 for #2), so the pitch shows one real chart.
