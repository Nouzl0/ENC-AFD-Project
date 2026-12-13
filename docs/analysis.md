(analysis)=
# Analysis

## Do European AI suppliers crash when US AI stocks crash?

**Method.** The test is an event study. For each portfolio, the previous year of data shows how it normally moves with the European market, $\alpha + \beta R_{m,t}$. The abnormal return on a given day is what is left:

$$AR_t = R_t - (\alpha + \beta R_{m,t}).$$

The abnormal returns of the AI spread over the shock day and the next day are added up. This *two-day abnormal return* is the main number throughout the paper.

**Yes.** [](#fig-h1)a follows the three European groups through the average of the 30 AI crash days. The AI suppliers lost about 4 % in two days, while defensive stocks rose by 1.4 %, so the AI spread lost 5.5 %. The loss did not come back in the following week. The cyclical group, which also reacts strongly to the economy, barely moved, so the fall is not just a reaction of risky stocks. [](#fig-h1)b compares crashes with rallies. In the two European days after a US crash day, the AI spread fell more than US AI stocks did (5.5 % against 4.0 %). On the 30 rally days it gained only 2.2 % against 3.8 %. Per 1 % US move, crashes are passed on 2.3 times more strongly than rallies, so European AI suppliers share the downside more than the upside.

The effect was stronger after ChatGPT: the spread lost 6.3 % on the 24 crash days after it and 2.0 % on the 6 days before. Six days are too few for a firm conclusion, so the question of change over time is tested properly in the next section.

:::{figure} figures/h1_shock_paths.svg
:label: fig-h1
(a) Average abnormal return of the three European groups after the 30 AI crash days, counted from the day before. (b) Average AI-specific move of US AI stocks on the US shock day, and the two-day abnormal return of the European AI spread (same and next European day), on AI crash days and AI rally days.
:::

**DeepSeek day** shows the same pattern in a single day. The European market as a whole did not move (−0.1 %), but the AI spread lost 8.2 % in two days, and 10 % after two weeks ([](#tbl-event-study)). Only 10 of about 1,200 ordinary days had a bigger fall. 14 of the 15 AI suppliers fell, and all 15 defensive firms rose ([](#fig-deepseek-firms)). The firms closest to data centres fell most: chip equipment (ASM International −12 %, ASML −7 %) and electrical equipment (Prysmian −9 %). Chip makers that sell mainly to car makers barely moved. The market did not punish "tech" in general. It punished the firms that depend on spending on AI data centres. Nothing happened a week earlier, on 20 January, when DeepSeek actually released its model. Prices reacted only when the news about AI spending reached the markets.

Scheduled news matters much less. Across 24 Nvidia earnings announcements, a 10 % surprise in Nvidia's stock moved the AI spread by only about 1 %, and the effect is not significant. Most of this news is expected, or it is about Nvidia alone.

:::{figure} figures/deepseek_firms.svg
:label: fig-deepseek-firms
Abnormal return of each European firm on DeepSeek day, by industry.
:::

## Did the link get stronger after ChatGPT?

**Method.** For every firm and quarter, the analysis measures how much the stock moves per 1 % move of US AI stocks (its *beta*, including the next-day reaction). Then the AI suppliers are compared with the defensive firms before and after ChatGPT (a difference-in-differences). A second test looks for the quarter in which the gap between the groups changed most, without fixing the date in advance.

**No.** [](#fig-h2) shows that the AI suppliers were already closely tied to US AI stocks in 2021–2022, with a beta of 0.69. After ChatGPT it was 0.66, so practically the same. The gap to defensive firms did grow (by 0.11), but only because defensive firms stopped moving with US AI stocks: their beta fell from 0.15 to 0.01. This result is also weak. It passes one test but not the stricter ones ([](#tbl-did-main)). The cyclical group shows the same picture: its beta on US AI stocks fell from about 0.5 in 2022 to almost zero in 2026. Europe as a whole moved away from US AI stocks, while the AI suppliers stayed where they were. The search for the date of change finds two shifts: in mid-2022, during the interest-rate shock, and in mid-2025, after DeepSeek and the tariffs. Neither is at ChatGPT. The AI boom of 2023–2024 did not tighten the European link.

:::{figure} figures/h2_comovement.svg
:label: fig-h2
Beta of each European group on US AI stocks, by half-year (average of the firms' quarterly betas). Dashed lines: averages before and after ChatGPT, also given on the right.
:::

## Is it about AI or about any US shock?

**Method.** Each day's move of US AI stocks is split into two parts: the part explained by the whole US market and the AI-specific rest. For example, if the S&P 500 falls 2 % and US AI stocks normally move 1.3 times the market, a 2.6 % fall is the market part. If US AI stocks fell 5 %, the remaining 2.4 % is the AI-specific part. A regression then measures how strongly the AI spread reacts to each part, controlling for the European market.

**It is about AI.** A 1 % AI-specific move of US AI stocks moves the AI spread by 0.76 %. A 1 % move caused by the whole market moves it by only 0.37 % ([](#fig-h3)b). The result is the same against the cyclical group, which also reacts strongly to the economy. So the difference is not just about risky stocks falling more. On the 27 US market crash days, the AI spread lost only 0.7 %, compared with 5.5 % on AI crash days ([](#fig-h3)a).

**Liberation Day** is the clearest example. It was the second-worst day of the S&P 500 in the sample, and European AI suppliers fell 6 %. But the European market fell too, and most of this was the normal reaction of AI suppliers to a falling market. On the day itself the extra fall was 4 %, which looks large. The extra fall disappeared the next day and ended at −2 % over two days, which is not unusual.

:::{figure} figures/h3_ai_or_market.svg
:label: fig-h3
(a) Two-day abnormal return of the AI spread on each AI crash day and each US market crash day, with the average and its 95 % interval. (b) Move of the AI spread per 1 % move of US AI stocks, split into the AI-specific and the whole-market part, on the same day and the next day.
:::

## Does Europe react on the same day or later?

**Method.** A regression links the AI spread to the AI-specific US move of the same day and the two days before. To see when during the day Europe reacts, its return is also split into the night (close to next open) and the trading session (open to close).

**Mostly on the same day.** [](#fig-h4) follows a 1 % AI-specific move of US AI stocks through the European trading hours. A small part (0.12) is already in the morning price, from news that broke overnight. Most of it (0.52) comes during the European session on the same day, which overlaps with the first two US trading hours. Overall, about 82 % of the reaction comes on the same day. The rest (0.12) arrives at the next morning's open, and almost nothing comes after that. This is the expected pattern. European markets close at 17:30, while US markets trade until 22:00, so news from the US afternoon reaches Europe only at its next open. Europe prices it at the first chance, and there is no slow drift that an investor could use. After ChatGPT the same-day reaction became stronger (0.70 instead of 0.50 per 1 % US move), so Europe now follows US AI news more closely within the day.

:::{figure} figures/h4_timing.svg
:label: fig-h4
Cumulative move of the AI spread after a 1 % AI-specific move of US AI stocks, step by step through European trading hours (Central European time). Jumps at 9:00 are news priced at the open; ramps are moves during the session.
:::

## Overview

[](#tbl-hypotheses) summarises the answers.

```{include} tables/hypotheses.md
```
