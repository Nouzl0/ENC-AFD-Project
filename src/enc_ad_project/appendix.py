"""Generated text for the paper: the hypothesis summary and the appendix lists.

The firm lists and the shock-day lists are written as compact paragraphs
(``docs/tables/appendix_*.md``) rather than long tables.
"""

from __future__ import annotations

import pandas as pd

from . import config as C
from . import event_study as ES
from . import report as R
from .data import Dataset
from .report import num


def pv(p: float) -> str:
    """'p < 0.001' or 'p = 0.012'."""
    return "p < 0.001" if p < 0.001 else f"p = {num(p, 3)}"


def firm_lists() -> str:
    """One paragraph per group: the rule, then the firms by subsector."""
    out = []
    u = pd.read_csv(C.FIRMS_CSV)
    for g in C.GROUP_ORDER:
        firms = [f for f in C.FIRMS if f.group == g]
        cap = u.set_index("ticker")["cap_2020_eur"]
        by_sub: dict[str, list[str]] = {}
        for f in sorted(firms, key=lambda f: -cap.get(f.ticker, 0)):
            by_sub.setdefault(f.subsector, []).append(f"{f.name} ({f.country})")
        parts = "; ".join(f"*{s}*: {', '.join(v)}" for s, v in by_sub.items())
        out.append(f"**{g}** ({len(firms)} firms). {parts}.")
    return "\n\n".join(out) + "\n"


def _dates(days) -> str:
    """Dates grouped by year: '2021: 26 Feb, 4 Mar; 2022: ...'."""
    s = pd.Series(pd.DatetimeIndex(sorted(days)))
    return "; ".join(f"{y}: " + ", ".join(f"{t.day} {t:%b}" for t in g)
                     for y, g in s.groupby(s.dt.year))  # fmt: skip


def day_lists(d: Dataset) -> str:
    days = ES.shock_days(d)
    rules = {
        "AI crash": "the 2 % of US trading days with the lowest AI-specific US return (US AI minus beta × S&P 500)",
        "AI rally": "the 2 % of days with the highest AI-specific US return. This can include days when the market fell, if US AI stocks fell much less than usual, such as 4 April 2025",
        "US market crash": "the 2 % of days with the lowest S&P 500 return, among the days that are not AI crash or rally days",
    }  # fmt: skip
    out = [f"**{t} days** ({(days['type'] == t).sum()}), {r}: {_dates(days.loc[days['type'] == t, 'date'])}."
           for t, r in rules.items()]  # fmt: skip
    nv = ES.earnings_days(d)
    out.append(f"**Nvidia earnings announcements** ({len(nv)}), all announcements in the sample, "
               f"released after the US close: {_dates(nv['announced'])}.")  # fmt: skip
    return "\n\n".join(out) + "\n"


def h2_verdict(co: dict, brk: dict) -> str:
    """The gap can widen because AI-linked firms couple or because the others decouple."""
    if co["post_ai"] > co["pre_ai"] and co["p_collapsed"] < 0.05 and co["delta"] > 0:
        return "Yes"
    return "No"


def shifts(brk: dict) -> str:
    return " and ".join(f"{q[-2:]} {q[:4]}" for q, f in brk["peaks"].items() if f > brk["crit"])


def hypothesis_table(k: dict) -> pd.DataFrame:
    """One row per question: short answer and the main evidence, from the key numbers."""
    es, dd, tm = k["event_study"], k["did"], k["timing"]
    sh = {(r["Days"], r["Portfolio"]): r for r in es["shock"]}
    crash = sh[("AI crash days", "AI-linked − defensive")]
    mkt = sh[("US market crash days", "AI-linked − defensive")]
    ds = es["events"]["deepseek"]["SPREAD"]["[0,+1]"]
    asym = es["asymmetry"]["SPREAD"]
    co, brk = dd["comove"], dd["break"]["comove"]
    reg = es["ai_vs_market"]["SPREAD"]
    ll = tm["leadlag"]["AI-linked − defensive | 2021–2026"]
    ai = reg["x0"]["coef"] + reg["x1"]["coef"]
    mk = reg["m0"]["coef"] + reg["m1"]["coef"]
    share = ll["share"]  # same-day slope / (same-day + next-day slope)
    rows = [
        ("(1) When US AI stocks crash, do European AI suppliers crash too?",
         "Yes" if crash["_t"] < -1.96 and ds["t"] < -1.96 else "No",
         f"{num(crash['_car'], 1)} % on {crash['N']} AI crash days and {num(ds['car'], 1)} % on DeepSeek day "
         f"(vs defensive stocks, two days); crashes pass on {num(asym['crash'] / asym['rally'], 1)}× more than rallies"),
        ("(2) Did they start moving more like US AI stocks after ChatGPT?",
         h2_verdict(co, brk),
         f"beta of AI-linked firms {num(co['pre_ai'], 2)} before and {num(co['post_ai'], 2)} after; "
         f"the gap grew only because defensive firms decoupled; it shifted in {shifts(brk)}, not at ChatGPT"),
        ("(3) Is it about AI, or any big US shock?",
         "AI" if reg["equal"]["p"] < 0.05 and ai > mk else "Any shock",
         f"{num(ai, 2)} per 1 % AI-specific US move vs {num(mk, 2)} per 1 % market move; "
         f"{num(mkt['_car'], 1)} % on {mkt['N']} US market crash days"),
        ("(4) Does Europe react on the same day or later?",
         "Mostly same day" if ll["b0"] > ll["b1"] else "Next day",
         f"{num(100 * share, 0)} % on the same day, the rest at the next morning's open"),
    ]  # fmt: skip
    return pd.DataFrame(rows, columns=["Question", "Answer", "Main evidence"])


def run(d: Dataset, key: dict) -> None:
    (C.TAB_DIR / "appendix_firms.md").write_text(firm_lists(), encoding="utf-8")
    (C.TAB_DIR / "appendix_days.md").write_text(day_lists(d), encoding="utf-8")
    R.save_table(hypothesis_table(key), "hypotheses",
                 caption="Answers to the four questions.")  # fmt: skip
