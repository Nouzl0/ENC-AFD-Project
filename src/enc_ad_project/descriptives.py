"""Descriptive statistics: group returns, volatility and correlation with US AI."""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C
from . import plots as P
from . import report as R
from .data import Dataset

SERIES = [("US_AI", "us", C.US_AI), ("EU_AI", "eu", C.EU_AI), ("EU_CTRL", "eu", C.EU_CTRL),
          ("EU_CYC", "eu", C.EU_CYC)]  # fmt: skip
PERIODS = {
    "2021–2026": (C.SAMPLE_START, C.SAMPLE_END),
    "Before ChatGPT": (C.SAMPLE_START, C.CHATGPT - pd.Timedelta(days=1)),
    "After ChatGPT": (C.CHATGPT, C.SAMPLE_END),
}


def weekly(d: Dataset) -> pd.DataFrame:
    """Friday-to-Friday returns; weekly data sidestep the time-zone gap."""
    out = {c: (1 + getattr(d, f)[c].fillna(0)).cumprod().resample("W-FRI").last().pct_change()
           for c, f, _ in SERIES}  # fmt: skip
    return d.in_sample(pd.DataFrame(out)).dropna()


def summary_table(d: Dataset) -> pd.DataFrame:
    """Annualised mean return and volatility, shape and weekly correlation by period.

    Return p.a. is the arithmetic mean daily return x 252 (not a compound rate).
    """
    wk, rows = weekly(d), []
    firms = {"US_AI": d.r_us[d.us_firms], "EU_AI": d.r_eu[d.ai], "EU_CTRL": d.r_eu[d.ctrl],
             "EU_CYC": d.r_eu[d.cyc]}  # fmt: skip
    for col, frame, label in SERIES:
        for pname, (a, b) in PERIODS.items():
            r, w = getattr(d, frame)[col].loc[a:b].dropna(), wk.loc[a:b]
            rows.append({
                "Group": label, "Period": pname, "Days": len(r),
                "Return p.a. (%)": 100 * 252 * r.mean(),
                "Volatility p.a. (%)": 100 * np.sqrt(252) * r.std(),
                "Avg. firm volatility (%)": 100 * np.sqrt(252) * firms[col].loc[a:b].std().mean(),
                "Skewness": r.skew(), "Excess kurtosis": r.kurt(),
                "Worst day (%)": 100 * r.min(), "Best day (%)": 100 * r.max(),
                "Weekly corr. with US AI": w[col].corr(w["US_AI"]),
            })  # fmt: skip
    return pd.DataFrame(rows)


def run(d: Dataset) -> dict:
    tab = summary_table(d)
    shown = ["Group", "Period", "Return p.a. (%)", "Volatility p.a. (%)", "Worst day (%)",
             "Best day (%)", "Weekly corr. with US AI"]  # fmt: skip
    R.save_table(
        tab.loc[tab["Period"] != "2021–2026", shown].rename(
            columns={
                "Volatility p.a. (%)": "Volatility p.a. (%)",
                "Weekly corr. with US AI": "Correlation with US AI",
            }  # fmt: skip
        ),
        "descriptives",
        {"Correlation with US AI": 2}
        | dict.fromkeys(
            ["Return p.a. (%)", "Volatility p.a. (%)", "Worst day (%)", "Best day (%)"], 1
        ),
        caption=(
            "The group portfolios before and after ChatGPT. Return and volatility are per year; "
            "the correlation with US AI stocks uses weekly returns."
        ),
    )
    tab.to_csv(C.TAB_DIR / "descriptives_full.csv", index=False)  # with skewness, kurtosis
    P.cumulative({lab: 100 * (1 + d.in_sample(getattr(d, f)[c]).fillna(0)).cumprod()
                  for c, f, lab in SERIES})  # fmt: skip
    key = tab.set_index(["Group", "Period"])
    levels = {lab: 100 * (1 + d.in_sample(getattr(d, f)[c]).fillna(0)).cumprod()
              for c, f, lab in SERIES}  # fmt: skip
    return {"value_end": {k: float(v.iloc[-1]) for k, v in levels.items()}} | {
        f"{g} {p} {c}": key.loc[(g, p), c]
        for g in C.GROUP_ORDER
        for p in ["Before ChatGPT", "After ChatGPT", "2021–2026"]
        for c in ["Volatility p.a. (%)", "Weekly corr. with US AI", "Return p.a. (%)"]
    }
