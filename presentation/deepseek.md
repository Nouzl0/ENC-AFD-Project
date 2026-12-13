# DeepSeek day

- not DeepSeek's first model (V2 May 2024, V3 Dec 2024)
- R1 released 20 Jan 2025 → app #1 in US App Store over the weekend → sell-off Mon 27 Jan
- market reacted a week late → event day is a judgement call, use a window of days

Run: `uv run python presentation/deepseek.py`

- one day: Mon 27 Jan vs Fri 24 Jan close
- Yahoo Finance, adjusted close, local currency
- group = plain average of its stocks

## Result

| group | return |
|---|---|
| Nvidia | **−17.0%** |
| EU AI-linked (10) | **−7.5%** |
| EU non-AI (10) | **+1.7%** |

## Notes

- Nvidia: −17%. Biggest one-day value loss of any US stock.
- EU AI-linked: almost all down. Worst: Siemens Energy −20%, ASM Intl −12%.
- Barely hit: STMicro +0.3%, SAP −0.8%, Infineon −1.9%.
- EU non-AI: almost all up (Nestlé +3.9%). Only Diageo slightly down.
- Gap between EU AI-linked and EU non-AI: ~9 points on the same day.
- Most of the EU trading day came before the US open → Europe fell on the news, not by following Nvidia's US session.
- Power/grid (Siemens Energy, Schneider) fell as hard as chips: the market priced "less AI data-centre spending".
- One day only, no market model → raw returns, not abnormal returns.
