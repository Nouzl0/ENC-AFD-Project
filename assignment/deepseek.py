"""DeepSeek day (Mon 27 Jan 2025): one-day returns behind the slide 2 chart.

Return = adjusted close on 27 Jan 2025 / adjusted close on the previous
trading day (Fri 24 Jan 2025) - 1, in each stock's local currency.
Group figure = equal-weighted average of the stocks in the group.

Run:  uv run python presentation/deepseek.py
"""

import pandas as pd
import yfinance as yf

DAY = "2025-01-27"

GROUPS = {
    "US AI (Nvidia)": {
        "NVDA": "Nvidia",
    },
    "EU AI-linked": {
        "ASML.AS": "ASML",
        "ASM.AS": "ASM International",
        "BESI.AS": "BE Semiconductor",
        "IFX.DE": "Infineon",
        "STMMI.MI": "STMicroelectronics",
        "SU.PA": "Schneider Electric",
        "ENR.DE": "Siemens Energy",
        "LR.PA": "Legrand",
        "PRY.MI": "Prysmian",
        "SAP.DE": "SAP",
    },
    "EU non-AI": {
        "NESN.SW": "Nestlé",
        "ULVR.L": "Unilever",
        "OR.PA": "L'Oréal",
        "ABI.BR": "AB InBev",
        "DGE.L": "Diageo",
        "ALV.DE": "Allianz",
        "BN.PA": "Danone",
        "HEIA.AS": "Heineken",
        "IBE.MC": "Iberdrola",
        "DTE.DE": "Deutsche Telekom",
    },
}


def main() -> None:
    tickers = [t for g in GROUPS.values() for t in g]
    # a few days either side so the previous trading day is always included
    px = yf.download(
        tickers, start="2025-01-20", end="2025-01-29", auto_adjust=True, progress=False
    )["Close"]

    rows = []
    for group, members in GROUPS.items():
        for ticker, name in members.items():
            s = px[ticker].dropna()
            prev = s[s.index < DAY].iloc[-1]
            day = s.loc[DAY]
            rows.append(
                {
                    "group": group,
                    "ticker": ticker,
                    "name": name,
                    "return_%": round((day / prev - 1) * 100, 2),
                }
            )

    df = pd.DataFrame(rows)
    print(f"\nReturns on {DAY} (DeepSeek day), %\n")
    print(df.to_string(index=False))
    print("\nGroup averages (equal-weighted), % -> slide 2 chart\n")
    print(df.groupby("group", sort=False)["return_%"].mean().round(1).to_string())


if __name__ == "__main__":
    main()
