"""Timing: does Europe react the same day or the next? (hypothesis 4)

Trading hours: Europe trades about 9:00-17:30 CET and the US 15:30-22:00 CET.
A European day-t return therefore covers US news from the previous evening
(after 17:30 on t-1), the overnight session and the first two hours of the
US session on day t. The US day-t return covers news until 22:00 on t.
News released in the US after 17:30 CET can only reach European prices on
the next day, which is what the lagged US return picks up. A significant
coefficient two days back would mean an extra delay beyond trading hours.

European opening prices split each European day into the overnight part
(17:30 on t-1 to 9:00 on t) and the trading session (9:00-17:30 on t). If
the next-day response is news from the US afternoon, it should arrive in the
overnight part, i.e. at the European open.

All series are on the joint calendar (days on which both markets trade).
"""

from __future__ import annotations

import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.tsa.api import VAR

from . import config as C
from . import plots as P
from . import report as R
from .data import Dataset

SAMPLES = {
    "2021–2026": (C.SAMPLE_START, C.SAMPLE_END),
    "Before ChatGPT": (C.SAMPLE_START, C.CHATGPT - pd.Timedelta(days=1)),
    "After ChatGPT": (C.CHATGPT, C.SAMPLE_END),
}
# (dependent label, European series, US regressor label, US series)
SPECS = [
    (P.SPREAD_LABEL, "SPREAD", "US AI-specific", "US_AIX"),
    (C.EU_AI, "EU_AI", "US AI", "US_AI"),
]
LAGS = ["Same day t", "Day t−1", "Day t−2"]


def leadlag_fit(d: Dataset, y: str = "SPREAD", x: str = "US_AIX", lags: int = 2,
                start=C.SAMPLE_START, end=C.SAMPLE_END):  # fmt: skip
    """OLS of European ``y`` (in %) on US ``x`` at t, ..., t-lags; Newey-West (5 lags)."""
    j = 100 * d.joint
    df = pd.DataFrame({"y": j[y]} | {f"x{k}": j[x].shift(k) for k in range(lags + 1)})
    df = d.in_sample(df).dropna().loc[start:end]
    rhs = " + ".join(f"x{k}" for k in range(lags + 1))
    return smf.ols(f"y ~ {rhs}", df).fit(cov_type="HAC", cov_kwds={"maxlags": 5})


def leadlag(d: Dataset) -> tuple[pd.DataFrame, dict]:
    rows, key = [], {}
    for dep, y, reg, x in SPECS:
        for sname, (a, b) in SAMPLES.items():
            m = leadlag_fit(d, y, x, start=a, end=b)
            b0, b1, b2 = m.params[["x0", "x1", "x2"]]
            share = b0 / (b0 + b1)
            rows.append({"Regression": f"{dep} on {reg}", "Sample": sname}
                        | {f"{lab} (t)": R.ct(m.params[f"x{k}"], m.tvalues[f"x{k}"])
                           for k, lab in enumerate(LAGS)}
                        | {"Same-day share": share, "R²": m.rsquared, "Days": int(m.nobs)})  # fmt: skip
            key[f"{dep} | {sname}"] = (
                {f"b{k}": m.params[f"x{k}"] for k in range(3)}
                | {f"p{k}": m.pvalues[f"x{k}"] for k in range(3)}
                | {f"se{k}": m.bse[f"x{k}"] for k in range(3)}
                | {"share": share, "r2": m.rsquared}
            )
    return pd.DataFrame(rows), key


def fit_var(y: pd.DataFrame):
    """VAR with the lag length chosen by BIC (at least one lag)."""
    y = y.reset_index(drop=True)  # trading days have no regular frequency
    p = max(1, int(VAR(y).select_order(maxlags=C.VAR_MAXLAGS).selected_orders["bic"]))
    return VAR(y).fit(p)


GRANGER_NULL = {
    "US_AIX": "US AI-specific returns do not help predict the European spread",
    "SPREAD": "The European spread does not help predict US AI-specific returns",
}


def granger(d: Dataset) -> tuple[pd.DataFrame, dict]:
    """Granger causality in a two-variable VAR of the AI spread and the AI-specific US return."""
    base = 100 * d.in_sample(d.joint[["SPREAD", "US_AIX"]]).dropna()
    rows, key = [], {}
    for sname, (a, b) in SAMPLES.items():
        res = fit_var(base.loc[a:b])
        for cause, effect in [("US_AIX", "SPREAD"), ("SPREAD", "US_AIX")]:
            g = res.test_causality(effect, [cause], kind="f")
            F, p = float(g.test_statistic), float(g.pvalue)
            rows.append({"Sample": sname, "Null hypothesis": GRANGER_NULL[cause],
                         "Lags (BIC)": res.k_ar, "F": F, "p": p})  # fmt: skip
            key[f"granger {cause}->{effect} | {sname}"] = {"F": F, "p": p, "lags": res.k_ar}
    return pd.DataFrame(rows), key


SPLIT = {"SPREAD_ON": "Overnight (17:30–9:00)", "SPREAD_ID": "Trading session (9:00–17:30)"}


def overnight_split(d: Dataset) -> pd.DataFrame:
    """Slopes of the overnight and trading-session parts of the AI spread on the
    AI-specific US return of the same and the previous US day (Newey-West)."""
    j = 100 * d.in_sample(d.joint)
    rows = []
    for col, lab in SPLIT.items():
        y = 100 * d.in_sample(d.eu[col]).reindex(j.index)
        df = pd.DataFrame({"y": y, "x0": j["US_AIX"], "x1": j["US_AIX"].shift(1)}).dropna()
        m = smf.ols("y ~ x0 + x1", df).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
        rows += [{"part": lab, "us_day": k, "coef": m.params[x], "se": m.bse[x],
                  "t": m.tvalues[x], "p": m.pvalues[x], "days": int(m.nobs)}
                 for k, x in [("t", "x0"), ("t−1", "x1")]]  # fmt: skip
    return pd.DataFrame(rows)


def run(d: Dataset) -> dict:
    ll, key_ll = leadlag(d)
    R.save_table(ll, "leadlag")  # Newey-West (5 lags) t in parentheses
    gr, key_var = granger(d)
    R.save_table(gr, "granger")
    split = overnight_split(d)
    R.save_table(split, "overnight_split")
    slopes = {s: pd.DataFrame({"coef": [key_ll[f"{P.SPREAD_LABEL} | {s}"][f"b{k}"] for k in range(3)],
                               "se": [key_ll[f"{P.SPREAD_LABEL} | {s}"][f"se{k}"] for k in range(3)]})
              for s in ("Before ChatGPT", "After ChatGPT")}  # fmt: skip
    P.timing(slopes, split)
    return {"leadlag": key_ll, "var": key_var,
            "split": {f"{r.part} | {r.us_day}": {"coef": r.coef, "se": r.se, "p": r.p}
                      for r in split.itertuples()}}  # fmt: skip
