"""Download, cache and clean prices; build returns and group portfolios.

Conventions
-----------
* Prices are Yahoo Finance adjusted closes (dividends and splits) in each
  stock's local currency, cached in ``data/prices.csv``.
* A *calendar* is a set of trading days. European stocks are measured on the
  European calendar (days on which most of the 30 EU stocks trade), US stocks
  on the US calendar (days on which the S&P 500 trades), and the timing
  analysis on the *joint* calendar (days on which both trade).
* A stock's return on a calendar day is its price change since its previous
  traded calendar day, so moves on days outside the calendar (e.g. London open
  while Frankfurt is closed) are carried into the next calendar day instead of
  being lost. If the stock did not trade on the calendar day the return is
  missing.
* Group portfolios are equal-weighted averages of the available stock returns
  (rebalanced daily). ``SPREAD`` = EU AI-linked minus EU defensive, a
  long-short portfolio that removes everything common to European stocks;
  ``SPREAD_CYC`` = EU AI-linked minus EU cyclical. ``US_AIX`` = US AI minus
  beta x S&P 500, with beta from the previous 250 US trading days: the part of
  the US AI move that the market does not explain (the market-model abnormal
  return of US AI chips, without look-ahead).
* Opening prices of the European stocks split each European day's return into
  an overnight part (previous close to open) and an intraday part (open to
  close), used to see when US news reaches European prices.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import yfinance as yf

from . import config as C

log = logging.getLogger(__name__)


# ── Download and cache ────────────────────────────────────────────────────
def _download(
    tickers: list[str], field: str = "Close", tries: int = 6, batch: int = 8
) -> pd.DataFrame:
    """Adjusted ``field`` prices for ``tickers``; retries failed tickers (flaky network)."""
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    got: dict[str, pd.Series] = {}
    for attempt in range(tries):
        pending = [t for t in tickers if t not in got]
        if not pending:
            break
        if attempt:
            print(f"  retrying {len(pending)} ticker(s): {', '.join(pending)}")
            time.sleep(3 * attempt)
        for i in range(0, len(pending), batch):
            chunk = pending[i : i + batch]
            try:
                px = yf.download(chunk, start=C.DOWNLOAD_START, end=C.DOWNLOAD_END,
                                 auto_adjust=True, progress=False, threads=False)  # fmt: skip
            except Exception as exc:  # noqa: BLE001 - yfinance/curl errors vary; retried
                log.warning("download failed for %s: %s", chunk, exc)
                continue
            if px is None or px.empty:
                continue
            close = px[field]
            close = close.to_frame(chunk[0]) if isinstance(close, pd.Series) else close
            got |= {t: close[t] for t in chunk if t in close and close[t].notna().any()}
    if missing := [t for t in tickers if t not in got]:
        raise RuntimeError(f"No data from Yahoo Finance for: {missing}")
    out = pd.DataFrame(got)[tickers]
    out.index = pd.DatetimeIndex(out.index).tz_localize(None).normalize()
    out.index.name = "date"
    return out.sort_index()


def _cached(path, tickers: list[str], field: str, refresh: bool) -> pd.DataFrame:
    C.DATA_DIR.mkdir(exist_ok=True)
    if path.exists() and not refresh:
        px = pd.read_csv(path, index_col="date", parse_dates=True)
        if not (missing := [t for t in tickers if t not in px]):
            return px[tickers]
        print(f"  {path.name} lacks {len(missing)} ticker(s); downloading them")
        px = px.join(_download(missing, field), how="outer")
    else:
        print(f"  downloading {len(tickers)} tickers ({field}) from Yahoo Finance")
        px = _download(tickers, field)
    px = px[tickers]
    px.to_csv(path, float_format="%.6f")
    return px


def load_prices(refresh: bool = False) -> pd.DataFrame:
    """Adjusted closes for every ticker in the config (cached)."""
    if not C.FIRMS:
        raise RuntimeError("No firm groups yet: run `enc-ad-project select` first.")
    return _cached(C.PRICES_CSV, C.ALL_TICKERS, "Close", refresh)


def load_opens(refresh: bool = False) -> pd.DataFrame:
    """Adjusted opening prices of the European stocks (cached)."""
    return _cached(C.OPENS_CSV, C.EU_TICKERS, "Open", refresh)


def _yahoo_earnings() -> pd.DatetimeIndex | None:
    """Nvidia announcement dates from the yfinance earnings calendar, or None."""
    for _ in range(4):
        try:
            ed = yf.Ticker("NVDA").get_earnings_dates(limit=40)
            if ed is not None and len(ed):
                idx = pd.DatetimeIndex(ed.index)
                if idx.tz is not None:
                    idx = idx.tz_convert("America/New_York").tz_localize(None)
                d = pd.DatetimeIndex(sorted(set(idx.normalize())))
                return d[(d >= C.SAMPLE_START) & (d <= C.SAMPLE_END)]
        except Exception as exc:  # noqa: BLE001 - optional source, falls back to config
            log.warning("earnings calendar failed: %s", exc)
        time.sleep(3)
    return None


def load_nvda_earnings(refresh: bool = False) -> pd.DatetimeIndex:
    """Nvidia earnings announcement dates (US date, released after the close).

    Taken from the yfinance earnings calendar and reconciled with the known
    2021-2025 schedule in the config: known dates missing from Yahoo are added,
    extra Yahoo dates inside the known period are dropped. Falls back to the
    known schedule if Yahoo is unavailable.
    """
    if C.EARNINGS_CSV.exists() and not refresh:
        return pd.DatetimeIndex(pd.read_csv(C.EARNINGS_CSV, parse_dates=["date"])["date"])
    known, dates = C.NVDA_EARNINGS_KNOWN, _yahoo_earnings()
    source = "known schedule (config)" if dates is None else "yfinance earnings calendar"
    if dates is None:
        dates = known
    else:
        added = pd.DatetimeIndex(known.difference(dates))
        extra = pd.DatetimeIndex(dates[dates <= known.max()].difference(known))
        for what, x in [
            ("missing from yfinance, added", added),
            ("extra in yfinance, dropped", extra),
        ]:
            if len(x):
                print(f"  note: known dates {what}: {[str(t.date()) for t in x]}")
        dates = pd.DatetimeIndex(dates.union(added).difference(extra))
    dates = dates[dates < C.SAMPLE_END]
    pd.DataFrame({"date": dates, "source": source}).to_csv(C.EARNINGS_CSV, index=False)
    return dates


# ── Calendars and returns ─────────────────────────────────────────────────
def eu_calendar(px: pd.DataFrame) -> pd.DatetimeIndex:
    """Days on which at least half of the rule-based European firms trade."""
    eu = [f.ticker for f in C.FIRMS if f.group != C.US_AI]
    return pd.DatetimeIndex(px.index[px[eu].notna().mean(axis=1) >= 0.5])


def us_calendar(px: pd.DataFrame) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(px.index[px[C.SPX].notna()])


def to_returns(
    prices: pd.DataFrame, cal: pd.DatetimeIndex, winsor: float | None = None
) -> pd.DataFrame:
    """Simple returns on calendar ``cal`` (see module docstring).

    ``winsor`` clips each stock's returns at its own quantiles.
    """
    p = prices.reindex(cal)  # NaN where the stock did not trade
    r = p / p.ffill().shift(1) - 1  # change since the previous traded calendar day
    for ticker, day in C.UNADJUSTED_SPINOFFS:
        if ticker in r.columns and pd.Timestamp(day) in r.index:
            r.loc[pd.Timestamp(day), ticker] = np.nan
    if winsor:
        r = r.clip(r.quantile(winsor), r.quantile(1 - winsor), axis=1)
    return r


def market_eu(px: pd.DataFrame, cal: pd.DatetimeIndex) -> pd.Series:
    """STOXX Europe 600 return; days where the index is missing use the ETF."""
    r = to_returns(px[[C.STOXX, C.STOXX_ETF]], cal)
    have = px[C.STOXX].reindex(cal).notna()
    clean = have & have.shift(1, fill_value=False)
    return r[C.STOXX].where(clean, r[C.STOXX_ETF]).rename("STOXX")


def eur_prices(px: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Convert local-currency prices to euros (price / EURxxx rate)."""
    out = px[cols].copy()
    for t in cols:
        if (ccy := C.currency(t)) in C.FX:
            out[t] = out[t] / px[C.FX[ccy]].ffill()
    return out


def portfolio(r: pd.DataFrame, cols: list[str]) -> pd.Series:
    """Equal-weighted average of available returns (NaN if none available)."""
    return r[cols].mean(axis=1)


def rolling_beta(y: pd.Series, x: pd.Series, n: int = C.EST_LEN) -> pd.Series:
    """Beta of ``y`` on ``x`` over the previous ``n`` days (known before day t)."""
    return (y.rolling(n).cov(x) / x.rolling(n).var()).shift(1)


def _rebase(r: pd.Series, cal: pd.DatetimeIndex) -> pd.Series:
    """Re-express a return series on another calendar via its level."""
    lv = (1 + r.fillna(0)).cumprod()
    lv = lv.reindex(lv.index.union(cal)).ffill().reindex(cal)
    return lv / lv.shift(1) - 1


# ── Dataset ───────────────────────────────────────────────────────────────
@dataclass
class Dataset:
    prices: pd.DataFrame
    ai: list[str]
    ctrl: list[str]
    cyc: list[str]
    us_firms: list[str]
    cal_eu: pd.DatetimeIndex
    cal_us: pd.DatetimeIndex
    cal_joint: pd.DatetimeIndex
    r_eu: pd.DataFrame  # EU stocks, EU calendar
    r_us: pd.DataFrame  # US stocks, US calendar
    eu: pd.DataFrame  # portfolios, spreads and STOXX on the EU calendar (+ overnight/intraday)
    us: pd.DataFrame  # US_AI, SPX, US_AIX, NVDA on US calendar
    joint: pd.DataFrame  # all of the above on the joint calendar
    r_eu_joint: pd.DataFrame  # EU stocks on the joint calendar
    earnings: pd.DatetimeIndex
    label: str = "main"
    meta: dict = field(default_factory=dict)  # cache (e.g. excluded days)

    def in_sample(self, df):
        return df.loc[C.SAMPLE_START : C.SAMPLE_END]


def _split_day(close: pd.DataFrame, opens: pd.DataFrame, cal: pd.DatetimeIndex, cols):
    """Overnight (previous close to open) and intraday (open to close) returns."""
    c, o = close[cols].reindex(cal), opens[cols].reindex(cal)
    on = o / c.ffill().shift(1) - 1
    on, intra = on.where(o.notna() & c.notna()), (c / o - 1).where(o.notna() & c.notna())
    # a stale open (equal to the previous close) carries no information
    stale = o.eq(c.ffill().shift(1))
    return on.mask(stale), intra.mask(stale)


def build(
    px: pd.DataFrame,
    earnings: pd.DatetimeIndex,
    opens: pd.DataFrame | None = None,
    *,
    eur: bool = False,
    hand_picked: bool = False,
    drop: tuple[str, ...] = (),
    winsor: float | None = None,
    label: str = "main",
) -> Dataset:
    """Returns and portfolios; the keywords build the robustness variants."""
    pick = C.HAND_PICKED if hand_picked else {g: C.tickers(g) for g in C.GROUP_ORDER}
    ai, ctrl = ([t for t in pick[g] if t not in drop] for g in (C.EU_AI, C.EU_CTRL))
    cyc, us_firms = C.tickers(C.EU_CYC), pick[C.US_AI]
    cal_eu, cal_us = eu_calendar(px), us_calendar(px)
    cal_joint = pd.DatetimeIndex(cal_eu.intersection(cal_us))

    eu_cols = list(dict.fromkeys(ai + ctrl + cyc))
    eu_px = eur_prices(px, eu_cols) if eur else px[eu_cols]
    r_eu = to_returns(eu_px, cal_eu, winsor)
    r_us = to_returns(px[us_firms], cal_us, winsor)
    eu = pd.DataFrame({"EU_AI": portfolio(r_eu, ai), "EU_CTRL": portfolio(r_eu, ctrl),
                       "EU_CYC": portfolio(r_eu, cyc), "STOXX": market_eu(px, cal_eu)})  # fmt: skip
    us = pd.DataFrame({"US_AI": portfolio(r_us, us_firms),
                       "SPX": to_returns(px[[C.SPX]], cal_us)[C.SPX], "NVDA": r_us["NVDA"]})  # fmt: skip
    joint = pd.DataFrame(
        {c: _rebase(eu[c], cal_joint) for c in eu} | {c: _rebase(us[c], cal_joint) for c in us}
    )
    for f in (eu, joint):
        f["SPREAD"] = f["EU_AI"] - f["EU_CTRL"]
        f["SPREAD_CYC"] = f["EU_AI"] - f["EU_CYC"]
    beta = rolling_beta(us["US_AI"], us["SPX"])
    beta_j = beta.reindex(cal_joint, method="ffill")
    us["US_MKT"], joint["US_MKT"] = beta * us["SPX"], beta_j * joint["SPX"]  # market-driven part
    for f in (us, joint):
        f["US_AIX"] = f["US_AI"] - f["US_MKT"]  # AI-specific part
    if opens is not None:  # overnight / intraday parts of the AI spread
        on, intra = _split_day(px, opens, cal_eu, ai + ctrl)
        eu["SPREAD_ON"] = portfolio(on, ai) - portfolio(on, ctrl)
        eu["SPREAD_ID"] = portfolio(intra, ai) - portfolio(intra, ctrl)
    return Dataset(
        prices=px, ai=ai, ctrl=ctrl, cyc=cyc, us_firms=us_firms,
        cal_eu=cal_eu, cal_us=cal_us, cal_joint=cal_joint,
        r_eu=r_eu, r_us=r_us, eu=eu, us=us, joint=joint,
        r_eu_joint=to_returns(eu_px, cal_joint, winsor),
        earnings=earnings, label=label,
    )  # fmt: skip


def load(refresh: bool = False, **variant) -> Dataset:
    """Prices, opening prices and earnings dates (cached) turned into a ``Dataset``.

    ``variant`` is passed to ``build``, e.g. ``load(eur=True)``.
    """
    return build(load_prices(refresh), load_nvda_earnings(refresh), load_opens(refresh), **variant)


# ── Data-quality report ───────────────────────────────────────────────────
def quality_report(d: Dataset) -> pd.DataFrame:
    rows = []
    for f in C.FIRMS:
        r = d.in_sample(d.r_us[f.ticker] if f.group == C.US_AI else d.r_eu[f.ticker])
        zero = (r == 0).astype(int)
        rows.append({
            "Ticker": f.ticker, "Firm": f.name, "Group": f.group, "Subsector": f.subsector,
            "Country": f.country, "Currency": C.currency(f.ticker),
            "Days": int(r.notna().sum()),
            "Missing (%)": 100 * r.isna().mean(),
            "Longest zero run": int(zero.groupby((zero == 0).cumsum()).sum().max()),
            "Days |r|>10%": int((r.abs() > 0.10).sum()),
            "Min return (%)": 100 * r.min(), "Min date": r.idxmin().date(),
            "Max return (%)": 100 * r.max(), "Max date": r.idxmax().date(),
        })  # fmt: skip
    return pd.DataFrame(rows)
