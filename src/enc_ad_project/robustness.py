"""Robustness checks.

1. Event study: alternative event and estimation windows, a constant-mean
   model, euro returns, other group definitions, the DeepSeek release date.
2. Randomisation inference: the AI-linked minus control CAR on every ordinary
   day of the sample gives an empirical distribution against which the event
   CARs are ranked, without relying on the normal approximation.
3. Difference-in-differences: other frequencies and break dates, a placebo
   break, other group definitions, winsorised and euro returns,
   leave-one-firm-out.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from tqdm.auto import tqdm

from . import config as C
from . import did
from . import event_study as ES
from . import plots as P
from . import report as R
from .data import Dataset, build

SPREAD = P.SPREAD_LABEL
COL_LABEL = {"SPREAD": SPREAD, "SPREAD_CYC": P.SPREAD_CYC_LABEL}


# ── 1. Event study ────────────────────────────────────────────────────────
def event_summary(d: Dataset, window=C.MAIN_WINDOW, deepseek_day0=None, crash=True,
                  col="SPREAD", **kw) -> dict:  # fmt: skip
    """Headline event-study results of an AI spread under one specification."""
    ds = ES.eu_mm(d, col, deepseek_day0 or C.EVENTS["deepseek"].day0, window, **kw)
    lib = ES.eu_mm(d, col, C.EVENTS["liberation"].day0, window, **kw)
    _, reg = ES.nvda_regressions(ES.nvda_events(d, window, **kw))
    nv = reg["spread_cyc" if col == "SPREAD_CYC" else "spread"]
    out = {"DeepSeek CAR (%)": 100 * ds.car, "DeepSeek t": ds.t,
           "Liberation Day CAR (%)": 100 * lib.car, "Liberation Day t": lib.t,
           "Nvidia slope": nv["slope"], "Nvidia t": nv["t"],
           "Crash days CAR (%)": np.nan, "Crash days t": np.nan}  # fmt: skip
    if crash:
        summ, _ = ES.shock_day_study(d, **kw)
        row = summ[(summ["Days"] == "AI crash days") & (summ["Portfolio"] == COL_LABEL[col])].iloc[
            0
        ]
        out |= {"Crash days CAR (%)": row["_car"], "Crash days t": row["_t"]}
    return out


EVENT_COLS = {"DeepSeek": "DeepSeek CAR, % (t)", "Liberation Day": "Liberation Day CAR, % (t)",
              "Nvidia": "Nvidia slope (t)", "Crash days": "Crash days CAR, % (t)"}  # fmt: skip


def compact_event(ev: pd.DataFrame) -> pd.DataFrame:
    """One "estimate (t)" cell per result."""
    est = {"Nvidia": "Nvidia slope"}
    return pd.DataFrame({"Specification": ev["Specification"]} | {
        name: [R.ct(a, b) for a, b in zip(ev[est.get(k, f"{k} CAR (%)")], ev[f"{k} t"])]
        for k, name in EVENT_COLS.items()})  # fmt: skip


def event_robustness(d: Dataset, variants: dict[str, Dataset]) -> pd.DataFrame:
    specs: list[tuple[str, Dataset, dict]] = [("Main specification", d, {})]
    specs += [(f"Event window {ES.wlabel(w)}".replace("-", "−"), d, {"window": w, "crash": False})
              for w in [(0, 0), (-1, 1), (0, 2), (0, 5), (-5, 5)]]  # fmt: skip
    specs += [
        ("Estimation window 120 days", d, {"est_len": 120}),
        ("Constant-mean model", d, {"model": "mean"}),
        ("Returns in euros", variants["eur"], {}),
        ("Control: EU cyclical", d, {"col": "SPREAD_CYC"}),
        ("Hand-picked groups", variants["hand"], {}),
        ("DeepSeek dated 20 Jan (R1)", d, {"deepseek_day0": C.DEEPSEEK_R1, "crash": False}),
    ]
    rows = []
    for name, dd, kw in tqdm(specs, desc="event robustness", leave=False):
        r = event_summary(dd, **kw)
        if "deepseek_day0" in kw:  # only the DeepSeek columns change
            r = {k: v if k.startswith("DeepSeek") else np.nan for k, v in r.items()}
        rows.append({"Specification": name} | r)
    return pd.DataFrame(rows)


def crash_robustness(d: Dataset) -> pd.DataFrame:
    """Crash days without the 2026 cluster and without the named events."""
    _, long = ES.shock_day_study(d)
    g = long[(long["type"] == "AI crash") & (long["Portfolio"] == SPREAD)]
    named = g["date"].isin(
        [e.day0 for e in C.EVENTS.values()] + list(ES.earnings_days(d)["eu_day0"])
    )
    cluster = g["date"] >= C.ts("2026-01-01")
    subsets = {"All crash days": g, "Without 2026": g[~cluster],
               "Without named events (DeepSeek, tariffs, Nvidia earnings)": g[~named],
               "Without both": g[~cluster & ~named]}  # fmt: skip
    return pd.DataFrame([
        {"Crash days": name, "N": len(x), "AR same day (%)": 100 * x["ar_same"].mean(),
         "AR next day (%)": 100 * x["ar_next"].mean(), "CAR 2 days (%)": 100 * x["car"].mean(),
         "t (CAR)": x["car"].mean() / x["car"].sem()}
        for name, x in subsets.items()])  # fmt: skip


# ── 2. Randomisation inference ────────────────────────────────────────────
def placebo_days(d: Dataset) -> pd.DataFrame:
    """Day-0 AR and CAR [0,+1] of the AI spread on every ordinary day."""
    cal = d.cal_eu
    first = cal[C.EST_LEN + C.EST_GAP + 5]
    days = cal[(cal >= max(first, C.SAMPLE_START)) & (cal <= C.SAMPLE_END)]
    days = days[~days.isin(ES.excluded(d, "eu"))][:-1]
    fits = (ES.eu_mm(d, "SPREAD", t, (0, 1)) for t in tqdm(days, desc="placebo days", leave=False))
    return pd.DataFrame(
        [{"date": t, "ar0": r.ar.iloc[0], "car": r.car} for t, r in zip(days, fits)]
    )


def placebo(d: Dataset, pl: pd.DataFrame) -> pd.DataFrame:
    """Rank each event among the placebo days.

    Empirical p = (#{placebo |x| >= |event|} + 1) / (N + 1): the event day is
    counted as one draw of the null distribution, so p is never zero
    (Phipson and Smyth 2010).
    """
    out = []
    for ev in C.EVENTS.values():
        r = ES.eu_mm(d, "SPREAD", ev.day0, (0, 1))
        for lab, val, dist in [("Day 0", r.ar.loc[0], pl["ar0"]), ("[0,+1]", r.car, pl["car"])]:
            out.append({"Event": ev.label, "Window": lab, f"{SPREAD} (%)": 100 * val,
                        "Placebo days": len(dist),
                        "Empirical p-value": ((dist.abs() >= abs(val)).sum() + 1) / (len(dist) + 1),
                        "Rank (most negative = 1)": int((dist < val).sum() + 1)})  # fmt: skip
    return pd.DataFrame(out)


# ── 3. Difference-in-differences ──────────────────────────────────────────
DID_LABELS = {"comove": "Co-movement", "comove_ai": "AI-specific"}

# plain row names for the figures (the CSV tables keep the technical names)
PLAIN = {
    "Main specification": "Main version",
    "Event window [0,0]": "Shock day only",
    "Event window [−1,+1]": "Day before to day after",
    "Event window [0,+2]": "Three days",
    "Event window [0,+5]": "One week",
    "Event window [−5,+5]": "Week before to week after",
    "Estimation window 120 days": "Normal moves from 120 days, not 250",
    "Constant-mean model": "Model without the market",
    "Returns in euros": "Returns in euros",
    "Control: EU cyclical": "Cyclical instead of defensive",
    "Hand-picked groups": "Hand-picked firms",
    "DeepSeek dated 20 Jan (R1)": "DeepSeek dated 20 January",
    "Monthly panel": "Monthly instead of quarterly",
    "Placebo break Jan 2022": "Fake break: January 2022",
    "Break Jul 2023": "Break: July 2023",
    "Break Jan 2025": "Break: January 2025",
    "Returns winsorised 1 % / 99 %": "Extreme days trimmed",
}


def _did_row(name: str, p: pd.DataFrame, control: str = "ctrl") -> dict:
    """Firm-clustered δ, "firm / collapsed" p-values, and the se (for the figure only)."""
    row = {"Specification": name}
    for y, lab in DID_LABELS.items():
        e, c = did.estimate(p, y, control=control), did.collapsed(p, y, control)
        row |= {f"{lab} δ": e["delta"], f"{lab} p": f"{e['p']:.3f} / {c['p']:.3f}",
                f"_{lab} se": e["se"]}  # fmt: skip
    return row


def did_robustness(d: Dataset, variants: dict[str, Dataset]) -> tuple[pd.DataFrame, dict]:
    pq = did.panel(d)
    pre = did.panel(d, "Q", C.ts("2022-01-01"))
    specs = {
        "Main specification": lambda: (pq, "ctrl"),
        "Monthly panel": lambda: (did.panel(d, "M"), "ctrl"),
        "Placebo break Jan 2022": lambda: (pre[pre["period"].dt.start_time < C.CHATGPT], "ctrl"),
        "Break Jul 2023": lambda: (did.panel(d, "Q", C.ts("2023-07-01")), "ctrl"),
        "Break Jan 2025": lambda: (did.panel(d, "Q", C.ts("2025-01-01")), "ctrl"),
        "Control: EU cyclical": lambda: (pq, "cyc"),
        "Hand-picked groups": lambda: (did.panel(variants["hand"]), "ctrl"),
        "Returns winsorised 1 % / 99 %": lambda: (did.panel(variants["winsor"]), "ctrl"),
        "Returns in euros": lambda: (did.panel(variants["eur"]), "ctrl"),
    }
    rows = [_did_row(n, *f()) for n, f in tqdm(specs.items(), desc="DiD robustness", leave=False)]

    firms = pq.loc[pq["grp"].isin(["ai", "ctrl"]), "ticker"].unique()
    loo = pd.DataFrame([{y: did.estimate(pq[pq["ticker"] != t], y)["delta"] for y in did.OUTCOMES}
                        for t in tqdm(firms, desc="leave one out", leave=False)])  # fmt: skip
    rng = {y: (loo[y].min(), loo[y].max()) for y in did.OUTCOMES}
    for i, which in enumerate(("smallest", "largest")):
        rows.append({"Specification": f"Leave one out: {which} δ"}
                    | {f"{lab} δ": rng[y][i] for y, lab in DID_LABELS.items()})  # fmt: skip
    return pd.DataFrame(rows), {"loo": rng}


# ── Run ───────────────────────────────────────────────────────────────────
def variants(d: Dataset) -> dict[str, Dataset]:
    px, e = d.prices, d.earnings
    return {"eur": build(px, e, eur=True, label="eur"),
            "hand": build(px, e, hand_picked=True, label="hand"),
            "winsor": build(px, e, winsor=0.01, label="winsor")}  # fmt: skip


def run(d: Dataset) -> dict:
    v = variants(d)
    ev = event_robustness(d, v)
    R.save_table(compact_event(ev), "robustness_event")
    cr = crash_robustness(d)
    R.save_table(cr, "robustness_crash")

    pl = placebo_days(d)
    ri = placebo(d, pl)
    R.save_table(
        ri.drop(columns=["Placebo days"]),
        "placebo",
        {"Empirical p-value": 3, f"{SPREAD} (%)": 2},
        caption=(
            f"DeepSeek day and Liberation Day compared with {len(pl):,} ordinary days. The p-value is "
            "the share of ordinary days with a move at least as large."
        ),
    )
    ri_ev = ri[ri["Window"] == "[0,+1]"].set_index("Event")[f"{SPREAD} (%)"]
    P.placebo(pl, {e.label: (ri_ev[e.label], e.kind) for e in C.EVENTS.values()})

    dr, key = did_robustness(d, v)
    panels = {"DeepSeek": "DeepSeek day", "Liberation Day": "Liberation Day",
              "Crash days": "AI crash days"}  # fmt: skip
    spec = ev["Specification"].map(lambda x: PLAIN.get(x, x))
    P.forest({t: pd.DataFrame({"Specification": spec, "est": ev[f"{c} CAR (%)"],
                               "se": (ev[f"{c} CAR (%)"] / ev[f"{c} t"]).abs()})
              for c, t in panels.items()}, "robustness_event", "Abnormal return of the AI spread (%)")  # fmt: skip
    main = dr[~dr["Specification"].str.startswith("Leave one out")]
    title = "Change in the gap after the break date"
    did_plain = PLAIN | {"Main specification": "Main version (break at ChatGPT)"}
    P.forest({title: pd.DataFrame({"Specification": main["Specification"].map(lambda x: did_plain.get(x, x)),
                                   "est": main["Co-movement δ"],
                                   "se": main["_Co-movement se"]}).reset_index(drop=True)},
             "robustness_did", "Change in the gap in beta (AI-linked − defensive)",
             ranges={title: key["loo"]["comove"]}, width=0.62)  # fmt: skip
    dr = dr.drop(columns=[c for c in dr if c.startswith("_")])
    R.save_table(dr, "robustness_did")
    n = cr.set_index("Crash days")["N"]
    key["crash_days_2026"] = int(n["All crash days"] - n["Without 2026"])
    return key | {"event": ev.to_dict(orient="records"), "crash": cr.to_dict(orient="records"),
                  "placebo": ri.to_dict(orient="records"), "did": dr.to_dict(orient="records")}  # fmt: skip
