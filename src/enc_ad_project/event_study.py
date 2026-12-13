"""Event study: market-model abnormal returns (hypotheses 1 and 3).

Groups are tested with the *portfolio approach*: the equal-weighted group
return is treated as one asset with its own market model. All firms share the
event date, so their abnormal returns are correlated and a cross-sectional
t-test would overstate significance; the portfolio's estimation-window
residual variance already contains that correlation (Brown and Warner 1985;
MacKinlay 1997). The ``SPREAD`` portfolio (EU AI-linked minus EU defensive)
answers directly whether AI-linked stocks reacted more than other European
stocks on the same day; ``SPREAD_CYC`` uses the cyclical group instead.

Shock days are chosen by rule, not by hand: AI crash (rally) days are the
bottom (top) 2 % of the AI-specific US return (US AI minus beta × S&P 500); US market
crash days are the bottom 2 % of the S&P 500 return among the remaining days.

The CAR test uses var(CAR) = L * sigma^2 and ignores the sampling error of
alpha and beta; with 250 estimation days that error adds well under 1 % to
the variance (MacKinlay 1997, eq. 7).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from . import config as C
from . import plots as P
from . import report as R
from .data import Dataset

SPREAD = P.SPREAD_LABEL
SPREAD_CYC = P.SPREAD_CYC_LABEL
EU_PORTS = {"EU_AI": C.EU_AI, "EU_CTRL": C.EU_CTRL, "EU_CYC": C.EU_CYC, "SPREAD": SPREAD,
            "SPREAD_CYC": SPREAD_CYC}  # fmt: skip


# ── Core estimator ────────────────────────────────────────────────────────
@dataclass
class MM:
    alpha: float
    beta: float
    sigma: float  # residual standard deviation in the estimation window
    n_est: int
    ar: pd.Series  # abnormal returns in the event window, indexed by event day
    car: float
    t: float
    p: float


def market_model(
    y: pd.Series,
    m: pd.Series,
    day0: pd.Timestamp,
    window: tuple[int, int] = C.MAIN_WINDOW,
    *,
    est_len: int = C.EST_LEN,
    gap: int = C.EST_GAP,
    exclude: pd.DatetimeIndex | None = None,
    model: str = "market",
) -> MM:
    """Abnormal returns of ``y`` around ``day0`` (both series on one calendar).

    Estimation window: ``est_len`` days ending ``gap`` days before day 0,
    minus any ``exclude`` days. AR = y - alpha - beta * m (``model="mean"``:
    AR = y - mean). t = CAR / (sigma * sqrt(L)), p from t with the
    estimation-window degrees of freedom.
    """
    df = pd.concat({"y": y, "m": m}, axis=1)
    pos0 = df.index.get_loc(day0)  # KeyError if day0 is not a trading day
    assert isinstance(pos0, int)
    est = df.iloc[max(0, pos0 - gap - est_len) : pos0 - gap].dropna()
    if exclude is not None:
        est = est[~est.index.isin(exclude)]
    if model == "market":
        X = np.column_stack([np.ones(len(est)), est["m"]])
        alpha, beta = np.linalg.lstsq(X, est["y"].to_numpy(), rcond=None)[0]
        k = 2
    else:
        alpha, beta, k = est["y"].mean(), 0.0, 1
    dof = len(est) - k
    sigma = float(np.sqrt(((est["y"] - alpha - beta * est["m"]) ** 2).sum() / dof))

    lo, hi = window
    ev = df.iloc[pos0 + lo : pos0 + hi + 1]
    ar = pd.Series((ev["y"] - alpha - beta * ev["m"]).to_numpy(), index=range(lo, lo + len(ev)))
    n = int(ar.notna().sum())
    car = float(ar.sum())
    t = car / (sigma * np.sqrt(n)) if n else np.nan
    return MM(float(alpha), float(beta), sigma, len(est), ar, car, t,
              float(2 * stats.t.sf(abs(t), dof)))  # fmt: skip


# ── Helpers ───────────────────────────────────────────────────────────────
def next_day(cal: pd.DatetimeIndex, date: pd.Timestamp, strict: bool = False) -> pd.Timestamp:
    """First day of ``cal`` on or after ``date`` (strictly after if ``strict``)."""
    return cal[cal > date][0] if strict else cal[cal >= date][0]


def earnings_days(d: Dataset) -> pd.DataFrame:
    """Reaction days for each Nvidia announcement (released after the US close)."""
    return pd.DataFrame({
        "announced": d.earnings,
        "us_day0": [next_day(d.cal_us, a, strict=True) for a in d.earnings],
        "eu_day0": [next_day(d.cal_eu, a, strict=True) for a in d.earnings],
    })  # fmt: skip


def excluded(d: Dataset, which: str) -> pd.DatetimeIndex:
    """Days within +-EXCLUDE_RADIUS of any event or Nvidia reaction day ("eu"/"us")."""
    key = f"exclude_{which}"
    if key not in d.meta:
        cal = d.cal_eu if which == "eu" else d.cal_us
        days = [e.day0 if which == "eu" else e.us_day0 for e in C.EVENTS.values()]
        pos = cal.get_indexer(pd.DatetimeIndex(days + list(earnings_days(d)[f"{which}_day0"])))
        r = C.EXCLUDE_RADIUS
        near = {i for p in pos[pos >= 0] for i in range(max(0, p - r), min(len(cal), p + r + 1))}
        d.meta[key] = pd.DatetimeIndex(cal[sorted(near)])
    return d.meta[key]


def eu_mm(d: Dataset, col: str, day0, window=C.MAIN_WINDOW, **kw) -> MM:
    """Market model against the STOXX Europe 600 for a portfolio or EU ticker."""
    y = d.eu[col] if col in d.eu else d.r_eu[col]
    return market_model(y, d.eu["STOXX"], day0, window, exclude=excluded(d, "eu"), **kw)


def us_mm(d: Dataset, col: str, day0, window=C.MAIN_WINDOW, **kw) -> MM:
    """Market model against the S&P 500 for a portfolio or US ticker."""
    y = d.us[col] if col in d.us else d.r_us[col]
    return market_model(y, d.us["SPX"], day0, window, exclude=excluded(d, "us"), **kw)


def wlabel(w: tuple[int, int]) -> str:
    return f"[{w[0]:+d},{w[1]:+d}]".replace("+0", "0")


# ── (a) Single events: DeepSeek, Liberation Day, tariff pause ─────────────
def single_events(d: Dataset, windows=C.WINDOWS, **kw) -> pd.DataFrame:
    rows = []
    for ev in C.EVENTS.values():
        ports = [("US_AI", C.US_AI, us_mm, ev.us_day0)]
        ports += [(c, lab, eu_mm, ev.day0) for c, lab in EU_PORTS.items()]
        for col, lab, fn, day0 in ports:
            for w in windows:
                r = fn(d, col, day0, w, **kw)
                rows.append({"event": ev.key, "Event": ev.label, "Portfolio": lab, "col": col,
                             "window": wlabel(w), "CAR (%)": 100 * r.car, "t": r.t, "p": r.p,
                             "beta": r.beta})  # fmt: skip
    return pd.DataFrame(rows)


def single_event_table(long: pd.DataFrame) -> pd.DataFrame:
    """Compact table: AR day 0, CAR [0,+1], CAR [0,+5] with t-stats."""
    g = long.set_index(["Event", "Portfolio", "window"])
    out = long[["Event", "Portfolio"]].drop_duplicates().reset_index(drop=True)
    for w, name in [("[0,0]", "Day 0"), ("[0,+1]", "CAR [0,+1]"), ("[0,+5]", "CAR [0,+5]")]:
        out[f"{name}, % (t)"] = [R.ct(*g.loc[(e, p, w), ["CAR (%)", "t"]])
                                 for e, p in zip(out["Event"], out["Portfolio"])]  # fmt: skip
    return out


def per_stock(d: Dataset) -> pd.DataFrame:
    """Firm-level reactions on DeepSeek day and Liberation Day."""
    ds, lib = C.EVENTS["deepseek"], C.EVENTS["liberation"]
    rows = []
    for t in d.ai + d.ctrl + d.cyc:
        f, a = C.FIRM_BY_TICKER[t], eu_mm(d, t, ds.day0, (0, 1))
        rows.append({
            "Firm": f.name, "Group": f.group, "Subsector": f.subsector, "Country": f.country,
            "Beta": a.beta, "DeepSeek return day 0 (%)": 100 * d.r_eu.loc[ds.day0, t],
            "DeepSeek AR day 0 (%)": 100 * a.ar.loc[0], "DeepSeek CAR [0,+1] (%)": 100 * a.car,
            "Liberation CAR [0,+1] (%)": 100 * eu_mm(d, t, lib.day0, (0, 1)).car,
        })  # fmt: skip
    return pd.DataFrame(rows).sort_values(["Group", "DeepSeek AR day 0 (%)"])


def raw_returns(d: Dataset, day) -> dict:
    """Raw returns (%) of Nvidia, the portfolios and the market on one day."""
    return {"NVDA": 100 * d.r_us.loc[day, "NVDA"], "US AI": 100 * d.us.loc[day, "US_AI"],
            "S&P 500": 100 * d.us.loc[day, "SPX"]} | {
        lab: 100 * d.eu.loc[day, c] for c, lab in [("EU_AI", C.EU_AI), ("EU_CTRL", C.EU_CTRL),
                                                    ("EU_CYC", C.EU_CYC), ("STOXX", "STOXX 600")]}  # fmt: skip


def car_paths(d: Dataset, key: str, window=(-5, 10)) -> tuple[pd.DataFrame, float]:
    """CARs (%) of the European portfolios from the window start, and the spread's sigma (%)."""
    ev = C.EVENTS[key]
    fits = {c: eu_mm(d, c, ev.day0, window) for c in ["EU_AI", "EU_CTRL", "SPREAD"]}
    return pd.DataFrame({c: 100 * f.ar.cumsum() for c, f in fits.items()}), 100 * fits[
        "SPREAD"
    ].sigma


# ── (b) Nvidia earnings ───────────────────────────────────────────────────
def nvda_events(d: Dataset, window=C.MAIN_WINDOW, **kw) -> pd.DataFrame:
    """Nvidia's own AR on the US reaction day and the European CARs, per announcement."""
    rows = []
    for e in earnings_days(d).itertuples():
        row = {"Announced": e.announced.date(), "EU day 0": e.eu_day0.date(),
               "Post": e.announced >= C.CHATGPT,
               "Nvidia AR (%)": 100 * us_mm(d, "NVDA", e.us_day0, (0, 0), **kw).car,
               "US AI AR (%)": 100 * us_mm(d, "US_AI", e.us_day0, (0, 0), **kw).car}  # fmt: skip
        for col, lab in EU_PORTS.items():
            r = eu_mm(d, col, e.eu_day0, window, **kw)
            row |= {f"{lab} CAR (%)": 100 * r.car, f"{lab} t": r.t}
        rows.append(row)
    return pd.DataFrame(rows)


def nvda_regressions(ev: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Cross-event transmission: EU CAR on Nvidia's own abnormal return (HC1 errors).

    Also the extra slope after ChatGPT (interaction) and the sign-adjusted
    mean CAR (CAR x sign of Nvidia's AR), which does not let good and bad
    news cancel.
    """
    names = {"ai": C.EU_AI, "ctrl": C.EU_CTRL, "spread": SPREAD, "spread_cyc": SPREAD_CYC}
    df = ev.rename(columns={"Nvidia AR (%)": "nv"} | {f"{v} CAR (%)": k for k, v in names.items()})
    df["post"] = df["Post"].astype(int)
    rows, key = [], {}
    for y, lab in names.items():
        m = smf.ols(f"{y} ~ nv", df).fit(cov_type="HC1")
        mi = smf.ols(f"{y} ~ nv * post", df).fit(cov_type="HC1")
        sa = np.sign(df["nv"]) * df[y]
        tt = stats.ttest_1samp(sa, 0)
        rows.append({
            "European CAR [0,+1]": lab,
            "Slope on Nvidia AR (t)": R.ct(m.params["nv"], m.tvalues["nv"]),
            "Extra slope after ChatGPT (t)": R.ct(mi.params["nv:post"], mi.tvalues["nv:post"]),
            "Sign-adjusted mean CAR, % (t)": R.ct(sa.mean(), tt.statistic),
            "R²": m.rsquared, "Events": int(m.nobs),
        })  # fmt: skip
        key[y] = {"slope": m.params["nv"], "t": m.tvalues["nv"], "p": m.pvalues["nv"],
                  "extra_post": mi.params["nv:post"], "p_extra_post": mi.pvalues["nv:post"],
                  "signed_mean": sa.mean(), "signed_t": tt.statistic, "signed_p": tt.pvalue}  # fmt: skip
    return pd.DataFrame(rows), key


# ── (c) Rule-based shock days ─────────────────────────────────────────────
SHOCK_TYPES = ["AI crash", "AI rally", "US market crash"]


def shock_days(d: Dataset) -> pd.DataFrame:
    """US days in the bottom / top CRASH_Q of the AI-specific US return (AI crash /
    rally days), and in the bottom CRASH_Q of the S&P 500 among the other days
    (US market crash days)."""
    us = d.in_sample(d.us[["US_AIX", "SPX"]]).dropna()
    us = us[us.index <= d.cal_eu[-2]]  # keep days with a following EU day
    x = us["US_AIX"]
    lo, hi = x.quantile([C.CRASH_Q, 1 - C.CRASH_Q])
    ai = x[(x <= lo) | (x >= hi)].index
    rest = us.drop(ai)
    mkt = rest[rest["SPX"] <= us["SPX"].quantile(C.CRASH_Q)].index
    out = pd.concat([us.loc[x[x <= lo].index].assign(type="AI crash"),
                     us.loc[x[x >= hi].index].assign(type="AI rally"),
                     us.loc[mkt].assign(type="US market crash")])  # fmt: skip
    return out.rename(columns={"US_AIX": "us_aix", "SPX": "spx"}).rename_axis("date").reset_index()


def eu_day0(d: Dataset, us_day) -> pd.Timestamp:
    """European day 0 of a US day: the same calendar day if Europe trades, else the next."""
    return next_day(d.cal_eu, us_day)


def shock_day_study(d: Dataset, **kw) -> tuple[pd.DataFrame, pd.DataFrame]:
    """EU abnormal returns on the same calendar day and the next EU day.

    t-statistics use the cross-event standard deviation, which treats the
    shock days as independent. Shock days cluster in time; when two shock
    days follow each other, the "next day" of the first is the "same day" of
    the second and that European session counts twice. The robustness checks
    drop the 2026 cluster.
    """
    rows = []
    for s in shock_days(d).itertuples():
        nxt = next_day(d.cal_eu, s.date, strict=True)
        for col, lab in EU_PORTS.items():
            same = eu_mm(d, col, s.date, (0, 0), **kw).car if s.date in d.cal_eu else np.nan
            ar_next = eu_mm(d, col, nxt, (0, 0), **kw).car
            rows.append({"date": s.date, "type": s.type, "post": s.date >= C.CHATGPT,
                         "us_aix": s.us_aix, "spx": s.spx, "Portfolio": lab, "ar_same": same,
                         "ar_next": ar_next, "car": np.nansum([same, ar_next])})  # fmt: skip
    long = pd.DataFrame(rows)

    subsets = {
        "AI crash days": long["type"] == "AI crash",
        "  before ChatGPT": (long["type"] == "AI crash") & ~long["post"],
        "  after ChatGPT": (long["type"] == "AI crash") & long["post"],
        "AI rally days": long["type"] == "AI rally",
        "US market crash days": long["type"] == "US market crash",
    }
    summ = []
    for name, mask in subsets.items():
        for lab in EU_PORTS.values():
            g = long[mask & (long["Portfolio"] == lab)]
            summ.append({
                "Days": name, "N": g["date"].nunique(),
                "US AI-specific (%)": 100 * g["us_aix"].mean(),
                "S&P 500 (%)": 100 * g["spx"].mean(), "Portfolio": lab,
                "AR same day, % (t)": R.ct(100 * g["ar_same"].mean(), tstat(g["ar_same"])),
                "AR next day, % (t)": R.ct(100 * g["ar_next"].mean(), tstat(g["ar_next"])),
                "CAR 2 days, % (t)": R.ct(100 * g["car"].mean(), tstat(g["car"])),
                "_car": 100 * g["car"].mean(), "_t": tstat(g["car"]),
                "_same": 100 * g["ar_same"].mean(), "_next": 100 * g["ar_next"].mean(),
            })  # fmt: skip
    return pd.DataFrame(summ), long


def tstat(v) -> float:
    """Mean over its standard error (cross-event)."""
    v = pd.Series(v).dropna()
    return v.mean() / v.sem() if len(v) > 1 else np.nan


def asymmetry(long: pd.DataFrame, col: str = SPREAD) -> dict:
    """Transmission per 1 % AI-specific US move on crash vs rally days (Welch test)."""
    g = long[long["Portfolio"] == col]
    crash = g.loc[g["type"] == "AI crash", "car"] / -g.loc[g["type"] == "AI crash", "us_aix"]
    rally = g.loc[g["type"] == "AI rally", "car"] / g.loc[g["type"] == "AI rally", "us_aix"]
    tt = stats.ttest_ind(-crash, rally, equal_var=False)  # crash slope is negative of a loss
    return {"crash": float(-crash.mean()), "rally": float(rally.mean()),
            "t": float(tt.statistic), "p": float(tt.pvalue)}  # fmt: skip


def shock_paths(d: Dataset, window=(-2, 5)) -> dict[str, pd.DataFrame]:
    """Average CAR path (%) of the European portfolios around each type of shock day.

    Returns, per shock type, a frame indexed by event day with the mean CAR of
    EU_AI, EU_CTRL, EU_CYC and SPREAD (cumulated from the window start) and the
    cross-event standard error of the SPREAD CAR.
    """
    out = {}
    days = shock_days(d)
    for typ in SHOCK_TYPES:
        cars = {c: [] for c in ["EU_AI", "EU_CTRL", "EU_CYC", "SPREAD"]}
        for t in days.loc[days["type"] == typ, "date"]:
            day0 = eu_day0(d, t)
            for c in cars:
                cars[c].append(100 * eu_mm(d, c, day0, window).ar.cumsum())
        df = pd.DataFrame({c: pd.concat(v, axis=1).mean(axis=1) for c, v in cars.items()})
        df["SPREAD_se"] = pd.concat(cars["SPREAD"], axis=1).sem(axis=1)
        out[typ] = df
    return out


def regression_ai_vs_market(d: Dataset, y: str = "SPREAD"):
    """Spread on the two parts of the US AI return, net of the STOXX 600.

    The US AI return is split into a market-driven part (beta x S&P 500) and
    an AI-specific part (the rest), both in percentage points of the US AI
    return, on days t and t-1. If European AI-linked stocks copied any US
    move, both parts would transmit alike; if the link is about AI news, the
    AI-specific part transmits more. Newey-West errors (5 lags), joint
    calendar, returns in %. Returns the fit and the Wald test of equal
    transmission (sum over t and t-1).
    """
    j = 100 * d.in_sample(d.joint)
    df = pd.DataFrame({"y": j[y], "x0": j["US_AIX"], "x1": j["US_AIX"].shift(1),
                       "m0": j["US_MKT"], "m1": j["US_MKT"].shift(1), "eu": j["STOXX"]}).dropna()  # fmt: skip
    f = smf.ols("y ~ x0 + x1 + m0 + m1 + eu", df).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    w = f.t_test("x0 + x1 - m0 - m1 = 0")
    return f, {"diff": float(np.squeeze(w.effect)), "t": float(np.squeeze(w.tvalue)),
               "p": float(np.squeeze(w.pvalue))}  # fmt: skip


def run(d: Dataset) -> dict:
    long = single_events(d)
    R.save_table(long.drop(columns=["event", "col"]), "event_windows_all")
    tab = single_event_table(long)
    R.save_table(
        tab[tab["Portfolio"] != SPREAD_CYC],
        "event_study",
        caption="Abnormal returns on DeepSeek day and Liberation Day, in % (t-statistic in brackets).",
    )
    ps = per_stock(d)
    R.save_table(ps, "event_per_stock")
    P.deepseek_firms(ps)

    ev = nvda_events(d)
    R.save_table(ev.drop(columns=[c for c in ev if c.endswith(" t")]), "nvda_events")
    reg, reg_key = nvda_regressions(ev)
    R.save_table(reg, "nvda_regressions")
    shock, shock_long = shock_day_study(d)
    R.save_table(shock.drop(columns=[c for c in shock if c.startswith("_")]), "shock_days")
    R.save_table(shock_days(d), "shock_day_list")
    R.save_table(earnings_days(d), "nvda_dates")
    asym = {
        c: asymmetry(shock_long, lab) for c, lab in [("SPREAD", SPREAD), ("SPREAD_CYC", SPREAD_CYC)]
    }
    paths = shock_paths(d)
    P.shock_paths(paths, shock)
    m = {y: regression_ai_vs_market(d, y) for y in ("SPREAD", "SPREAD_CYC")}
    reg_aim = {y: {k: {"coef": float(f.params[k]), "se": float(f.bse[k]), "t": float(f.tvalues[k]),
                       "p": float(f.pvalues[k])} for k in f.params.index}
                  | {"r2": f.rsquared, "equal": w} for y, (f, w) in m.items()}  # fmt: skip
    P.ai_or_market(shock_long, reg_aim)

    def get(event, col, window):
        g = long[(long["event"] == event) & (long["col"] == col) & (long["window"] == window)]
        return {k: float(g[c].iloc[0]) for k, c in [("car", "CAR (%)"), ("t", "t"), ("p", "p")]}

    days = shock_days(d)
    us = d.in_sample(d.us)
    ds_path, _ = car_paths(d, "deepseek")
    ranks = {  # rank of the named events under the shock-day rules (1 = most extreme fall)
        "deepseek_aix_rank": int(
            (us["US_AIX"] <= us.loc[C.EVENTS["deepseek"].us_day0, "US_AIX"]).sum()
        ),
        "liberation_spx_rank": int(
            (us["SPX"] <= us.loc[C.EVENTS["liberation"].us_day0, "SPX"]).sum()
        ),
        "deepseek_spread_day10": float(ds_path["SPREAD"].loc[10] - ds_path["SPREAD"].loc[-1]),
    }
    return {
        "raw": {e: raw_returns(d, C.EVENTS[e].day0) for e in C.EVENTS},
        "events": {
            e: {
                c: {w: get(e, c, w) for w in ["[0,0]", "[0,+1]", "[0,+5]"]}
                for c in ["US_AI", *EU_PORTS]
            }
            for e in C.EVENTS
        },  # fmt: skip
        "nvda": reg_key,
        "nvda_n": len(ev),
        "shock": shock[["Days", "N", "Portfolio", "_same", "_next", "_car", "_t"]].to_dict(
            orient="records"
        ),
        "shock_types": days.groupby("type")["date"]
        .apply(lambda x: [str(t.date()) for t in x])
        .to_dict(),
        "asymmetry": asym,
        "ai_vs_market": reg_aim,
        "paths": {t: p.round(3).reset_index().to_dict(orient="list") for t, p in paths.items()},
        "per_stock": {
            "ai_negative": int((ps.loc[ps["Group"] == C.EU_AI, "DeepSeek AR day 0 (%)"] < 0).sum()),
            "ctrl_positive": int(
                (ps.loc[ps["Group"] == C.EU_CTRL, "DeepSeek AR day 0 (%)"] > 0).sum()
            ),
            "cyc_positive": int(
                (ps.loc[ps["Group"] == C.EU_CYC, "DeepSeek AR day 0 (%)"] > 0).sum()
            ),
        },
    } | ranks
