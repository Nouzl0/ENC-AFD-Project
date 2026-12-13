(robustness)=
# Robustness

A result is only useful if it does not depend on small choices in the analysis. The main tests were therefore repeated with one choice changed at a time:

- the length of the event window and of the period used to estimate normal returns;
- the model, using a simpler one that ignores the market;
- the currency, using returns in euros;
- the comparison group, using the cyclical group instead of the defensive one;
- the firm groups, using the first, hand-picked version.

**Crashes (questions 1 and 3).** The DeepSeek result stays between −6 % and −10 % and is significant every time ([](#fig-robustness-event)). The crash-day result stays between −4 % and −6 %. Most crash days (20 of 30) fall in 2026, when US AI stocks were very volatile, so that year was also dropped. The remaining 11 days still show a fall of 3.3 %. Liberation Day looks large only in the simple model that ignores the market, which confirms that it was a market effect.

Daily returns have more extreme days than standard tests assume. DeepSeek day and Liberation Day were therefore also compared with all 1,222 ordinary days in the sample. Only about 1 % of ordinary days had a larger two-day move than DeepSeek day, while about a third had a larger move than Liberation Day (see the appendix).

:::{figure} figures/robustness_event.svg
:label: fig-robustness-event
Main results under different choices, with 95 % intervals (filled: main version).
:::

**The ChatGPT change (question 2).** The small increase of the gap after ChatGPT is not stable ([](#fig-robustness-did)). A fake break date in January 2022, before ChatGPT, gives almost the same increase, so the change is not specific to ChatGPT. A break in January 2025 gives a larger and clearly significant increase, which agrees with the shift found in mid-2025. This supports the answer "no change at ChatGPT". Volatility was also checked, but the gap in volatility was already growing before ChatGPT, so it cannot be linked to it.

:::{figure} figures/robustness_did.svg
:label: fig-robustness-did
Change in the gap after the break date under different choices, with 95 % intervals (filled: main version).
:::
