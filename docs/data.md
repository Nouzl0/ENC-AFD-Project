(data)=
# Data

This chapter explains where the stock prices come from, which firms are followed and why, and which days count as US shocks.

## Stock prices

The main data are daily stock prices from Yahoo Finance, a free public source. The sample runs from January 2021 to November 2026, about 1,500 trading days. Returns are daily price changes, including dividends. Two broad indices stand for the whole market: the STOXX Europe 600 for Europe and the S&P 500 for the US. The data needed little cleaning. Missing prices are rare and come from local holidays. Holcim's −48 % on 16 June 2025 was a spin-off, not a real loss, so that day was removed.

## Firm groups

The firms are not picked by hand. Each group is defined by industry and holds the largest firms of that industry by stock market value at the end of 2020, before the sample starts. A fixed rule avoids picking firms because of how they later performed. When a firm had no usable price line, the rule took the next largest firm. This happened once, for Diageo, where Yahoo only offered a rarely traded US-dollar line. There are four groups, and each has a clear role:

1. **US AI** (10 firms) is the source of the shocks. It holds US chip makers and chip-equipment makers, such as Nvidia, Broadcom and Applied Materials.
2. **EU AI-linked** (15 firms) is the group the question is about. It holds European firms in chips, chip equipment and electrical equipment, such as ASML, Infineon and ABB. They supply the hardware and power behind AI data centres.
3. **EU defensive** (15 firms) is the main comparison. It holds food, drinks, household goods, tobacco and insurance firms, such as Nestlé and Allianz. This is the "safe" part of Europe that investors use to diversify.
4. **EU cyclical** (15 firms) is a stricter comparison. It holds cars, chemicals and building materials, such as BMW and BASF. Like the AI suppliers, these firms react strongly to the economy, but they sell nothing to data centres.

Each group is an equal-weighted portfolio. The main measure is the *AI spread*: the return of the AI-linked group minus the defensive group. Anything that moves all European stocks cancels out in this difference. All firms are listed in the [appendix](#appendix).

[](#fig-cumulative) shows how differently the groups performed. US AI stocks grew almost five times, mostly after ChatGPT. European AI suppliers and defensive stocks roughly doubled, and cyclical stocks grew least. [](#tbl-descriptives) in the appendix gives their returns, volatility and correlations.

:::{figure} figures/cumulative_returns.svg
:label: fig-cumulative
Value of 100 invested in each group in January 2021 (log scale).
:::

## Shock days

The shock days are also chosen by a rule, not by reading the news. The difficulty is that US AI stocks often fall simply because the whole US market falls. So first, the part of the US AI return that the S&P 500 explains is removed. What is left is the *AI-specific move*. From it, three sets of days are defined:

- **AI crash days** (30 days): the 2 % of days with the worst AI-specific move. On these days US AI stocks fell 4 % more than the market explains, while the S&P 500 barely moved.
- **AI rally days** (30 days): the 2 % of days with the best AI-specific move. They test whether Europe follows the US up as well as down.
- **US market crash days** (27 days): the 2 % worst days of the S&P 500 that are not AI days. On these days the S&P 500 lost 3.2 % on average. They test whether Europe reacts to AI news or to any bad US day.

Two well-known days fit these rules and are studied in more detail. The **DeepSeek sell-off** on 27 January 2025 is an AI crash day. A Chinese firm showed a cheap AI model, and Nvidia lost about 17 % in one day. The **Liberation Day tariffs** on 3 April 2025 are a US market crash day, when new US import tariffs hit almost all stocks. All shock days are listed in the [appendix](#appendix).
