"""Command-line interface: ``uv run enc-ad-project --help``.

enc-ad-project run [--refresh]          full analysis -> docs/tables, docs/figures
enc-ad-project download                 refresh the cached prices and earnings dates
enc-ad-project info                     sample, firms and events
enc-ad-project event 2025-01-27         ad-hoc event study for any date
enc-ad-project did --break-date 2023-07-01
enc-ad-project timing --start 2023-01-01
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Annotated

import pandas as pd
import typer

from . import config as C

app = typer.Typer(help="US-Europe AI shock spillovers: event study, DiD and timing.",
                  no_args_is_help=True, add_completion=False)  # fmt: skip
pd.set_option("display.width", 120)
pd.set_option("display.float_format", "{:.3f}".format)


def _load(eur: bool = False):
    from .data import load

    return load(eur=eur)


@app.command()
def run(refresh: Annotated[bool, typer.Option(help="Re-download prices first.")] = False) -> None:
    """Run the full analysis and regenerate every table and figure of the paper."""
    from .pipeline import run as _run

    _run(refresh)


@app.command()
def select(
    offline: Annotated[
        bool, typer.Option(help="Re-apply the rule to the cached screen only.")
    ] = False,
) -> None:
    """Select the firm groups by rule: industry, headquarters, listing, size at the end of 2020."""
    from . import universe as U

    if offline:
        df = U.apply_rule(pd.read_csv(C.DATA_DIR / "universe_raw.csv"))
    else:
        df = U.build_universe()
    U.save(df)
    sel = df[df["selected"]]
    for g, x in sel.groupby("group", sort=False):
        typer.echo(f"{g}: " + ", ".join(x["longName"]))
    typer.echo(f"-> {C.FIRMS_CSV}; delete data/prices.csv or run `download` to fetch new tickers")


@app.command()
def download() -> None:
    """Re-download prices and Nvidia earnings dates from Yahoo Finance into data/."""
    from .data import load_nvda_earnings, load_opens, load_prices

    px = load_prices(refresh=True)
    load_opens(refresh=True)
    e = load_nvda_earnings(refresh=True)
    typer.echo(f"{px.shape[1]} series, {px.index[0]:%Y-%m-%d} to {px.index[-1]:%Y-%m-%d}; "
               f"{len(e)} Nvidia announcements -> {C.DATA_DIR}")  # fmt: skip


@app.command()
def info() -> None:
    """Sample period, firms by group, and the events."""
    typer.echo(f"Sample {C.SAMPLE_START:%Y-%m-%d} to {C.SAMPLE_END:%Y-%m-%d}; "
               f"ChatGPT break {C.CHATGPT:%Y-%m-%d}\n")  # fmt: skip
    firms = pd.DataFrame([asdict(f) for f in C.FIRMS])
    for g, x in firms.groupby("group", sort=False):
        typer.echo(f"{g} ({len(x)})")
        typer.echo(x.drop(columns="group").to_string(index=False) + "\n")
    typer.echo(pd.DataFrame([asdict(e) for e in C.EVENTS.values()]).to_string(index=False))


@app.command()
def event(
    date: Annotated[str, typer.Argument(help="Event date; the first trading day on or after it is day 0.")],
    series: Annotated[str, typer.Option("--series", "-s", help="SPREAD, EU_AI, EU_CTRL, US_AI, "
                                        "US_AIX or a ticker such as ASML.AS or NVDA.")] = "SPREAD",
    start: Annotated[int, typer.Option(help="First event day.")] = 0,
    end: Annotated[int, typer.Option(help="Last event day.")] = 1,
    est_len: Annotated[int, typer.Option(help="Estimation window (trading days).")] = C.EST_LEN,
    mean_model: Annotated[bool, typer.Option(help="Constant-mean instead of market model.")] = False,
    eur: Annotated[bool, typer.Option(help="Returns in euros.")] = False,
) -> None:  # fmt: skip
    """Market-model event study of one series around DATE."""
    from . import event_study as ES

    d = _load(eur)
    us = series in d.us or series in d.r_us
    if not (us or series in d.eu or series in d.r_eu):
        raise typer.BadParameter(f"unknown series {series!r}", param_hint="--series")
    day0 = ES.next_day(d.cal_us if us else d.cal_eu, C.ts(date))
    r = (ES.us_mm if us else ES.eu_mm)(d, series, day0, (start, end), est_len=est_len,
                                       model="mean" if mean_model else "market")  # fmt: skip
    typer.echo(f"{series}, day 0 = {day0:%Y-%m-%d} ({'US' if us else 'European'} calendar)")
    typer.echo(f"alpha {r.alpha:.5f}  beta {r.beta:.3f}  sigma {100 * r.sigma:.3f}%  "
               f"estimation days {r.n_est}")  # fmt: skip
    ar = 100 * r.ar
    typer.echo(pd.DataFrame({"AR (%)": ar, "CAR (%)": ar.cumsum()}).rename_axis("day").to_string())
    typer.echo(f"CAR {ES.wlabel((start, end))} = {100 * r.car:+.2f}%  t = {r.t:.2f}  p = {r.p:.4f}")


@app.command()
def did(
    break_date: Annotated[str, typer.Option(help="Post = periods starting on or after this date.")] = "2022-11-30",
    freq: Annotated[str, typer.Option(help="Panel frequency: Q (quarter) or M (month).")] = "Q",
    eur: Annotated[bool, typer.Option(help="Returns in euros.")] = False,
) -> None:  # fmt: skip
    """Difference-in-differences of the co-movement outcomes for any break date."""
    from . import did as DID

    p = DID.panel(_load(eur), freq.upper(), C.ts(break_date))
    rows = []
    for y, lab in DID.OUTCOMES.items():
        e, tw, co = DID.estimate(p, y), DID.estimate(p, y, twoway=True), DID.collapsed(p, y)
        rows.append({"Outcome": lab, "delta": e["delta"], "se": e["se"], "p firm": e["p"],
                     "p two-way": tw["p"], "p collapsed": co["p"],
                     "pre-trend/period": co["pre_slope"], "p pre-trend": co["pre_slope_p"],
                     "obs": e["n"]})  # fmt: skip
    typer.echo(pd.DataFrame(rows).to_string(index=False))


@app.command()
def timing(
    start: Annotated[str, typer.Option(help="Sample start.")] = str(C.SAMPLE_START.date()),
    end: Annotated[str, typer.Option(help="Sample end.")] = str(C.SAMPLE_END.date()),
    lags: Annotated[int, typer.Option(help="US lags in the lead-lag regression.")] = 2,
) -> None:  # fmt: skip
    """Lead-lag regression of the AI spread on AI-specific US returns, and a VAR."""
    from . import timing as T

    d = _load()
    m = T.leadlag_fit(d, lags=lags, start=C.ts(start), end=C.ts(end))
    typer.echo(pd.DataFrame({"coef": m.params, "se (NW)": m.bse, "t": m.tvalues, "p": m.pvalues})
               .to_string())  # fmt: skip
    y = 100 * d.in_sample(d.joint[["SPREAD", "US_AIX"]]).dropna().loc[start:end]
    v = T.fit_var(y)
    for cause, effect in [("US_AIX", "SPREAD"), ("SPREAD", "US_AIX")]:
        g = v.test_causality(effect, [cause], kind="f")
        typer.echo(f"VAR({v.k_ar}) Granger {cause} -> {effect}: "
                   f"F = {float(g.test_statistic):.2f}, p = {float(g.pvalue):.4f}")  # fmt: skip


if __name__ == "__main__":
    app()
