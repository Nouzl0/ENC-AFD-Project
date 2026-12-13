(analysis)=
# Analysis

## Do European AI suppliers crash when US AI stocks crash?

**Method.** The test is an event study. For each portfolio, the previous year of data shows how it normally moves with the European market, $\alpha + \beta R_{m,t}$. The abnormal return on a given day is what is left:

$$AR_t = R_t - (\alpha + \beta R_{m,t}).$$

The abnormal returns of the AI spread over the shock day and the next day are added up. This *two-day abnormal return* is the main number throughout the paper.

**Yes.** [](#fig-h1) shows the average of the 30 AI crash days. The AI suppliers lost about 4 %, while defensive stocks rose by 1.4 %. The AI spread lost 5.5 % in two days, and the loss did not come back in the following week. On the 30 rally days the spread gained only 2.2 %. Per 1 % move of US AI stocks, crashes are passed on 2.3 times more strongly than rallies, so European AI suppliers share the downside more than the upside. The cyclical group, which also reacts strongly to the economy, did not fall on AI crash days. This shows that the fall is not just a reaction of risky stocks.

The effect was stronger after ChatGPT: the spread lost 6.3 % on the 24 crash days after it and 2.0 % on the 6 days before. Six days are too few for a firm conclusion, so the question of change over time is tested properly in the next section.

:::{figure} figures/h1_shock_paths.svg
:label: fig-h1
Average abnormal return of the European groups around 30 AI crash days (a) and 30 AI rally days (b). Black line: AI-linked minus defensive, with a 95 % band.
:::

**DeepSeek day** shows the same pattern in a single day. The European market as a whole did not move (−0.1 %), but the AI spread lost 8.2 % in two days, and 10 % after two weeks. Only 10 of about 1,200 ordinary days had a bigger fall. 14 of the 15 AI suppliers fell, and all 15 defensive firms rose ([](#fig-deepseek-firms)). The firms closest to data centres fell most: chip equipment (ASM International −12 %, ASML −7 %) and electrical equipment (Prysmian −9 %). Chip makers that sell mainly to car makers barely moved. The market did not punish "tech" in general. It punished the firms that depend on spending on AI data centres. Nothing happened a week earlier, on 20 January, when DeepSeek actually released its model. Prices reacted only when the news about AI spending reached the markets.

Scheduled news matters much less. Across 24 Nvidia earnings announcements, a 10 % surprise in Nvidia's stock moved the AI spread by only about 1 %, and the effect is not significant. Most of this news is expected, or it is about Nvidia alone.

:::{figure} figures/deepseek_firms.svg
:label: fig-deepseek-firms
Abnormal return of each European firm on DeepSeek day, by industry.
:::

## Did the link get stronger after ChatGPT?

**Method.** For every firm and quarter, the analysis measures how much the stock moves per 1 % move of US AI stocks (its *beta*, including the next-day reaction). Then the AI suppliers are compared with the defensive firms before and after ChatGPT (a difference-in-differences). A second test looks for the quarter in which the gap between the groups changed most, without fixing the date in advance.

**No.** [](#fig-h2)a shows that the AI suppliers were already closely tied to US AI stocks in 2021–2022, with a beta of 0.69. After ChatGPT it was 0.66, so practically the same. The gap to defensive firms did grow (by 0.11), but only because defensive firms stopped moving with US AI stocks: their beta fell from 0.15 to 0.01. This result is also weak. It passes one test but not the stricter ones. The cyclical group shows the same picture: its beta on US AI stocks fell from about 0.5 in 2022 to almost zero in 2026. Europe as a whole moved away from US AI stocks, while the AI suppliers stayed where they were. The search for the date of change finds two shifts ([](#fig-h2)b): in mid-2022, during the interest-rate shock, and in mid-2025, after DeepSeek and the tariffs. Neither is at ChatGPT. The AI boom of 2023–2024 did not tighten the European link.

:::{figure} figures/h2_comovement.svg
:label: fig-h2
(a) Beta of each European group on US AI stocks, by quarter. (b) Gap between AI-linked and defensive firms, relative to the end of 2022, with the two estimated shifts (vertical lines) and the average gap between them (dashed).
:::

## Is it about AI or about any US shock?

**Method.** Each day's move of US AI stocks is split into two parts: the part explained by the whole US market and the AI-specific rest. For example, if the S&P 500 falls 2 % and US AI stocks normally move 1.3 times the market, a 2.6 % fall is the market part. If US AI stocks fell 5 %, the remaining 2.4 % is the AI-specific part. A regression then measures how strongly the AI spread reacts to each part, controlling for the European market.

**It is about AI.** A 1 % AI-specific move of US AI stocks moves the AI spread by 0.76 %. A 1 % move caused by the whole market moves it by only 0.37 % ([](#fig-h3)b). The result is the same against the cyclical group, which reacts to the economy just as strongly. So the difference is not just about risky stocks falling more. On the 27 largest US market crashes, the AI spread lost only 0.7 %, compared with 5.5 % on AI crash days ([](#fig-h3)a).

**Liberation Day** is the clearest example. It was the second-worst day of the S&P 500 in the sample, and European AI suppliers fell 6 %. But the European market fell too, and most of this was the normal reaction of AI suppliers to a falling market. On the day itself the extra fall was 4 %, which looks large. The extra fall disappeared the next day and ended at −2 % over two days, which is not unusual.

:::{figure} figures/h3_ai_or_market.svg
:label: fig-h3
(a) Two-day abnormal return of the AI spread on each AI crash day and each US market crash day, with the average. (b) Reaction of the AI spread to the AI-specific and the market part of the US move, on the same day (t) and the next day (t−1).
:::

## Does Europe react on the same day or one day later?

**Method.** A regression links the AI spread to the AI-specific US move of the same day and the two previous days. The European return is also split into the night (from the close to the next open) and the trading day (from the open to the close).

**Mostly on the same day.** About 82 % of the reaction comes on the same day, the rest on the next day, and nothing after that ([](#fig-h4)a). The next-day part comes entirely at the morning open, and nothing more during the trading day ([](#fig-h4)b). This is the expected pattern. European markets close at 17:30, while US markets trade until 22:00. News from the US afternoon arrives after Europe has closed, and Europe prices it at the first chance. There is no slow drift that an investor could use. After ChatGPT the same-day reaction became stronger (0.70 instead of 0.50 per 1 % US move), so Europe now follows US AI news even more closely within the day. US moves predict European moves, but not the other way round.

:::{figure} figures/h4_timing.svg
:label: fig-h4
(a) Reaction of the AI spread to a 1 % AI-specific US move on the same day and one and two days before, before and after ChatGPT. (b) The same and next-day reaction split into the night and the trading day.
:::

## Overview

[](#tbl-hypotheses) summarises the answers.

```{include} tables/hypotheses.md
```
