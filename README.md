# US–EU Market Spillover in AI-Related Stocks

Seminar project for *Analysis of Financial Data* (ENC-AFD), Mendel University in Brno.

## The question

When US AI stocks fall, does Europe fall too?

Europe has no Nvidia, but it makes much of the hardware behind AI: chip machines (ASML, ASM International), power equipment (ABB, Legrand) and cables (Prysmian). On 27 January 2025, the day of the DeepSeek shock, Nvidia fell 17 %, the European market as a whole did not move, European AI suppliers fell 4.2 % and European defensive stocks (food, drinks, insurance) rose 2.0 %. The project asks whether that day was a one-off or a pattern, in four questions:

1. When US AI stocks crash, do European AI suppliers crash too?
2. Did the link get stronger after ChatGPT?
3. Is it about AI, or any big US shock?
4. Does Europe react on the same day or later?

## What was found

| Question | Answer | Main evidence |
|---|---|---|
| 1. Crash together? | **Yes** | On 30 AI crash days, European AI suppliers lost 5.5 % against defensive stocks in two days (8.2 % on DeepSeek day). Falls pass on more strongly than rallies. |
| 2. Stronger after ChatGPT? | **No** | The suppliers' beta on US AI stocks was 0.69 before and 0.66 after. The link was already strong. |
| 3. AI or any US shock? | **AI** | A 1 % AI-specific US move moves the suppliers by 0.76 %, a 1 % move of the whole US market by only 0.37 %. |
| 4. Same day or later? | **Same day** | About 82 % of the reaction comes on the same day. The rest follows the next morning. |

In short: European AI suppliers do not protect a portfolio against a fall of US AI stocks, because they carry the same AI risk. European defensive stocks do.

The data are daily prices from Yahoo Finance, 2021–2026. The four groups are US AI, EU AI suppliers, EU defensive and EU cyclical. Firms and shock days are picked by fixed rules, not by hand.

## Files

| Path | Content |
|---|---|
| `docs/exports/project.pdf` | The paper |
| `docs/US_EU_AI_Spillover.pptx` | The presentation |
| `docs/` | Paper source (MyST Markdown), figures and tables |
| `src/enc_ad_project/` | Analysis code |
| `data/` | Cached prices and the selected firms |
| `scripts/examples.ipynb` | How to use the code interactively |

## Run it

```sh
uv sync
uv run enc-ad-project run   # full analysis from the cached data, about two minutes
```

`uv run enc-ad-project --help` lists the other commands. To build the PDF, run `bash scripts/build_pdf.sh`; it needs [Typst](https://typst.app).
