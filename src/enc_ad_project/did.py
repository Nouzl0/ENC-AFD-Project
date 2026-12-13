"""Difference-in-differences: has the link to US AI tightened since ChatGPT?

A firm x quarter panel of the 45 European firms (AI-linked, defensive,
cyclical); the main comparison is AI-linked vs defensive, the cyclical group
is the alternative control. For every firm and quarter
three outcomes are measured from daily returns:

* ``comove``    - co-movement with US AI stocks: Dimson (1979) beta, the sum of
                  the slopes on the US AI return of the same day and of the day
                  before (Europe closes before the US, so part of a US day's
                  news reaches European prices only the next day);
* ``comove_ai`` - AI-specific co-movement: the same Dimson sum on the AI-specific
                  US return (US AI minus beta × S&P 500), controlling for the S&P 500 at
                  t and t-1;
* ``vol``       - realised volatility (annualised standard deviation, %),
                  a secondary outcome reported in the robustness checks.

Specification: y_iq = mu_i + lambda_q + delta * (AI_i x Post_q) + e_iq, with
firm and quarter fixed effects. Standard errors are clustered by firm (and, as
a check, by firm and quarter). With only 30 clusters, tests and intervals use
the t distribution with G - 1 degrees of freedom rather than the normal
(Cameron and Miller 2015). The outcomes are themselves estimates; their
sampling noise enters the residual and widens, but does not bias, delta.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

from . import config as C
from . import plots as P
from . import report as R
from .data import Dataset

OUTCOMES = {
    "comove": "Co-movement with US AI (beta)",
    "comove_ai": "AI-specific co-movement (beta)",
}
GROUP_OF = {C.EU_AI: "ai", C.EU_CTRL: "ctrl", C.EU_CYC: "cyc"}
BASE = pd.Period("2022Q4", "Q")


def _slopes(y: np.ndarray, X: np.ndarray) -> np.ndarray:
    return np.linalg.lstsq(np.column_stack([np.ones(len(X)), X]), y, rcond=None)[0][1:]


def panel(d: Dataset, freq: str = "Q", break_date: pd.Timestamp = C.CHATGPT) -> pd.DataFrame:
    """Firm x period outcomes; Post = 1 for periods starting on or after ``break_date``."""
    j = d.joint
    reg = d.in_sample(pd.DataFrame({"us": j["US_AI"], "us_l": j["US_AI"].shift(1),
                                    "x": j["US_AIX"], "x_l": j["US_AIX"].shift(1),
                                    "s": j["SPX"], "s_l": j["SPX"].shift(1)}))  # fmt: skip
    rj, re = d.in_sample(d.r_eu_joint), d.in_sample(d.r_eu)
    min_obs = 40 if freq == "Q" else 15
    rows = []
    for t in dict.fromkeys(d.ai + d.ctrl + d.cyc):
        df = pd.concat([rj[t].rename("r"), reg], axis=1)
        for q, g in df.groupby(reg.index.to_period(freq)):
            g = g.dropna()
            if len(g) >= min_obs:
                r = g["r"].to_numpy()
                rows.append({"ticker": t, "period": q,
                             "comove": _slopes(r, g[["us", "us_l"]].to_numpy()).sum(),
                             "comove_ai": _slopes(r, g[["x", "x_l", "s", "s_l"]].to_numpy())[:2].sum()})  # fmt: skip
        vol = re[t].groupby(re.index.to_period(freq)).agg(["std", "count"])
        rows += [{"ticker": t, "period": q, "vol": 100 * np.sqrt(252) * v["std"]}
                 for q, v in vol.iterrows() if v["count"] >= min_obs]  # fmt: skip
    p = pd.DataFrame(rows).groupby(["ticker", "period"], as_index=False).first()
    p["grp"] = np.select([p["ticker"].isin(d.ai), p["ticker"].isin(d.ctrl)], ["ai", "ctrl"], "cyc")
    p["ai"] = p["ticker"].isin(d.ai).astype(int)
    p["post"] = (p["period"].dt.start_time >= break_date).astype(int)
    p["ai_post"] = p["ai"] * p["post"]
    p["firm"], p["per"] = p["ticker"], p["period"].astype(str)
    return p


def _fit(df: pd.DataFrame, formula: str, groups):
    """OLS with clustered errors and t(G - 1) inference.

    Clustered variances of the many fixed-effect dummies can be non-PSD (more
    parameters than clusters); they are not used, so the warning is silenced.
    statsmodels computes standard errors lazily: read them inside the guard.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        f = smf.ols(formula, df).fit(cov_type="cluster", cov_kwds={"groups": groups}, use_t=True)
        return f, f.params, f.bse, f.pvalues, f.conf_int()


def versus(p: pd.DataFrame, control: str = "ctrl") -> pd.DataFrame:
    """The AI-linked firms and one control group."""
    return p[p["grp"].isin(["ai", control])]


def estimate(p: pd.DataFrame, y: str, twoway: bool = False, control: str = "ctrl") -> dict:
    df = versus(p, control).dropna(subset=[y])
    firm = pd.factorize(df["firm"])[0]
    groups = np.column_stack([firm, pd.factorize(df["per"])[0]]) if twoway else firm
    f, b, se, pv, _ = _fit(df, f"{y} ~ ai_post + firm + per", groups)
    m = df.groupby(["post", "ai"])[y].mean()
    return {
        "delta": b["ai_post"], "se": se["ai_post"], "t": b["ai_post"] / se["ai_post"],
        "p": pv["ai_post"], "n": int(f.nobs), "firms": df["firm"].nunique(),
        "pre_ai": m[(0, 1)], "pre_ctrl": m[(0, 0)], "post_ai": m[(1, 1)], "post_ctrl": m[(1, 0)],
    }  # fmt: skip


def collapsed(p: pd.DataFrame, y: str, control: str = "ctrl") -> dict:
    """Conservative check (Bertrand, Duflo and Mullainathan 2004).

    Collapse the panel to one number per period, the AI-linked minus control
    gap, and regress it on Post with Newey-West errors. Shocks common to all
    AI-linked firms in a period, which firm clustering ignores, then count as
    noise. Also tests for a linear trend in the gap before the break.
    """
    df = versus(p, control).dropna(subset=[y])
    gap = df.groupby(["period", "ai"])[y].mean().unstack()
    gap = pd.DataFrame({"gap": gap[1] - gap[0], "post": df.groupby("period")["post"].first()})
    m = sm.OLS(gap["gap"], sm.add_constant(gap["post"].astype(float))).fit(
        cov_type="HAC", cov_kwds={"maxlags": 2 if len(gap) < 40 else 3}
    )
    pre = gap.loc[gap["post"] == 0, "gap"].to_numpy()
    tr = sm.OLS(pre, sm.add_constant(np.arange(len(pre), dtype=float))).fit()
    return {"delta": m.params["post"], "p": m.pvalues["post"], "periods": len(gap),
            "pre_slope": tr.params[1], "pre_slope_p": tr.pvalues[1]}  # fmt: skip


def dynamic(p: pd.DataFrame, y: str, control: str = "ctrl") -> pd.DataFrame:
    """AI x period coefficients relative to BASE, with 95 % intervals (t(G - 1))."""
    df = versus(p, control).dropna(subset=[y]).copy()
    names = {q: f"d{i}" for i, q in enumerate(sorted(df["period"].unique())) if q != BASE}
    for q, n in names.items():
        df[n] = df["ai"] * (df["period"] == q)
    _, b, _, _, ci = _fit(df, f"{y} ~ {' + '.join(names.values())} + firm + per",
                          pd.factorize(df["firm"])[0])  # fmt: skip
    rows = [{"period": BASE, "coef": 0.0, "lo": 0.0, "hi": 0.0}]
    rows += [{"period": q, "coef": b[n], "lo": ci.loc[n, 0], "hi": ci.loc[n, 1]}
             for q, n in names.items()]  # fmt: skip
    return pd.DataFrame(rows).sort_values("period", ignore_index=True)


def gap_series(p: pd.DataFrame, y: str, control: str = "ctrl") -> pd.Series:
    """AI-linked minus control mean of ``y`` per period."""
    g = versus(p, control).dropna(subset=[y]).groupby(["period", "ai"])[y].mean().unstack()
    return (g[1] - g[0]).rename("gap")


def _sup_f_null(n: int, trim: float, reps: int = 20000, seed: int = 1) -> np.ndarray:
    """Asymptotic null distribution of the sup-F statistic for a mean shift
    (Andrews 1993): sup over r in [trim, 1 - trim] of (B(r) - r B(1))^2 / (r (1 - r))."""
    rng = np.random.default_rng(seed)
    steps = 1000
    w = rng.standard_normal((reps, steps)).cumsum(axis=1) / np.sqrt(steps)
    r = np.arange(1, steps + 1) / steps
    bridge = w - r * w[:, -1:]
    inside = (r >= trim) & (r <= 1 - trim)
    return (bridge[:, inside] ** 2 / (r[inside] * (1 - r[inside]))).max(axis=1)


def break_test(gap: pd.Series, trim: float = 0.15) -> dict:
    """Structural break at an unknown date in the mean of the quarterly gap.

    For every candidate break (the middle 70 % of quarters) the gap is
    regressed on a constant and a post-break dummy with Newey-West errors; the
    largest Wald statistic (sup-F) is compared with its asymptotic null
    distribution (Andrews 1993), so the break date is estimated, not chosen.
    """
    n = len(gap)
    lo, hi = int(np.ceil(trim * n)), int(np.floor((1 - trim) * n))
    stats_ = {}
    for k in range(lo, hi + 1):
        post = (np.arange(n) >= k).astype(float)
        m = sm.OLS(gap.to_numpy(), sm.add_constant(post)).fit(
            cov_type="HAC", cov_kwds={"maxlags": 2}
        )
        stats_[gap.index[k]] = float(m.tvalues[1] ** 2)
    sup = pd.Series(stats_)
    when = sup.idxmax()
    null = _sup_f_null(n, trim)
    k = list(gap.index).index(when)
    return {"break": str(when), "sup_f": float(sup.max()), "p": float((null >= sup.max()).mean()),
            "before": float(gap.iloc[:k].mean()), "after": float(gap.iloc[k:].mean()),
            "chatgpt_f": float(sup.get(pd.Period("2023Q1", "Q"), np.nan)),
            "crit": float(np.quantile(null, 0.95)),
            # the largest F before and after ChatGPT: a single-break test picks
            # one date, but two near-equal peaks mean the gap moved twice
            "peaks": {str(q): float(sup[q]) for q in
                      (sup[sup.index <= BASE].idxmax(), sup[sup.index > BASE].idxmax())},
            "f_by_quarter": {str(q): round(v, 2) for q, v in sup.items()}}  # fmt: skip


def group_levels(p: pd.DataFrame, y: str = "comove") -> pd.DataFrame:
    """Mean outcome per period and group (AI-linked, defensive, cyclical)."""
    return p.groupby(["period", "grp"])[y].mean().unstack()[["ai", "ctrl", "cyc"]]


STATS = [  # (row label, source, key)
    ("AI-linked, before ChatGPT", "firm", "pre_ai"),
    ("Defensive, before ChatGPT", "firm", "pre_ctrl"),
    ("AI-linked, after ChatGPT", "firm", "post_ai"),
    ("Defensive, after ChatGPT", "firm", "post_ctrl"),
    ("Change in the gap (δ)", "firm", "delta"),
    ("p, errors clustered by firm", "firm", "p"),
    ("p, clustered by firm and quarter", "twoway", "p"),
    ("p, one gap per quarter", "collapsed", "p"),
    ("Gap trend before ChatGPT, per quarter", "collapsed", "pre_slope"),
    ("p, trend before ChatGPT", "collapsed", "pre_slope_p"),
    ("Observations (firm × quarter)", "firm", "n"),
]


def run(d: Dataset) -> dict:
    p = panel(d)
    res = {y: {"firm": estimate(p, y), "twoway": estimate(p, y, twoway=True),
               "collapsed": collapsed(p, y)} for y in [*OUTCOMES, "vol"]}  # fmt: skip

    def cell(y, src, k):
        v = res[y][src][k]
        return str(int(v)) if k == "n" else R.num(v, 3)

    tab = pd.DataFrame({"Statistic": [s[0] for s in STATS]}
                       | {OUTCOMES[y]: [cell(y, s[1], s[2]) for s in STATS] for y in OUTCOMES})  # fmt: skip
    R.save_table(
        tab,
        "did_main",
        caption=(
            "Difference-in-differences of the beta on US AI stocks, AI-linked vs defensive firms, "
            "by quarter. The three p-values go from the least to the most strict method."
        ),
    )
    dyn = dynamic(p, "comove")
    gap = gap_series(p, "comove")
    brk = {y: break_test(gap_series(p, y)) for y in OUTCOMES}
    levels = group_levels(p, "comove")
    P.did_h2(levels, dyn, gap, brk["comove"])
    p.drop(columns=["firm", "per"]).to_csv(C.TAB_DIR / "did_panel.csv", index=False)
    key = {y: r["firm"] | {"p_twoway": r["twoway"]["p"], "p_collapsed": r["collapsed"]["p"],
                           "pre_slope": r["collapsed"]["pre_slope"],
                           "pre_slope_p": r["collapsed"]["pre_slope_p"]}
           for y, r in res.items()}  # fmt: skip
    key["break"] = brk
    key["levels_by_year"] = {
        g: {str(yr): round(float(v), 3) for yr, v in s.groupby(s.index.year).mean().items()}
        for g, s in levels.items()
    }
    key["dynamic"] = {str(q): round(float(c), 3) for q, c in zip(dyn["period"], dyn["coef"])}
    return key
