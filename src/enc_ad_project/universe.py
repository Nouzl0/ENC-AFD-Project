"""Rule-based selection of the firm groups.

The groups are not picked by hand. Each group is defined by an industry rule
(Yahoo Finance / Morningstar industry classification) and filled with the
largest firms by market capitalisation at the end of 2020, before the sample
starts, so no firm enters because of how it performed later.

Rule, applied to every stock on the main exchange of 15 European countries
(Xetra, Euronext, SIX, LSE, Borsa Italiana, BME, Nasdaq Nordic, Oslo,
Vienna, Dublin, Lisbon) and on the US exchanges:

1. headquarters in Europe (US for the US AI group); a stock on Xetra or the
   Vienna exchange counts only if the company is German (Austrian), because
   these exchanges also trade thousands of foreign secondary listings;
2. industry in the group's list (``GROUPS``);
3. a continuous price history under one Yahoo symbol from the end of 2020 to
   the end of the sample (firms that listed later, or whose symbol changed,
   drop out: the analysis needs the whole period);
4. one listing per company: US-dollar lines of European firms (such as
   Diageo's USD line in London) are secondary lines, a holding company counts
   as the company it holds (Heineken Holding = Heineken), and among the
   remaining listings the one with the largest traded value is kept;
5. the ``n`` largest firms by market capitalisation in euros on the last
   trading day of 2020 (price x shares outstanding today; share counts
   change little, and prices are split-adjusted).

The screen is run once (``enc-ad-project select``) and cached in
``data/universe.csv`` (all candidates, with the reason any was dropped) and
``data/firms.csv`` (the selected firms), so the analysis is reproducible
offline.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass

import pandas as pd
import yfinance as yf
from tqdm.auto import tqdm
from yfinance import EquityQuery as Q

from . import config as C

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Rule:
    group: str
    industries: tuple[str, ...]
    exchanges: tuple[str, ...]
    countries: tuple[str, ...]
    n: int


EU_EXCHANGES = ("GER", "PAR", "AMS", "BRU", "LIS", "EBS", "LSE", "MIL", "MCE", "CPH", "STO",
                "HEL", "OSL", "VIE", "ISE")  # fmt: skip
EU_COUNTRIES = ("Austria", "Belgium", "Denmark", "Finland", "France", "Germany", "Ireland",
                "Italy", "Luxembourg", "Netherlands", "Norway", "Portugal", "Spain", "Sweden",
                "Switzerland", "United Kingdom")  # fmt: skip
US_EXCHANGES = ("NMS", "NYQ", "NGM", "NCM", "ASE")

AI_HARDWARE = ("Semiconductors", "Semiconductor Equipment & Materials")
DEFENSIVE = ("Beverages—Brewers", "Beverages—Non-Alcoholic", "Beverages—Wineries & Distilleries",
             "Confectioners", "Farm Products", "Food Distribution", "Grocery Stores",
             "Household & Personal Products", "Packaged Foods", "Tobacco",
             "Insurance—Diversified", "Insurance—Life", "Insurance—Property & Casualty",
             "Insurance—Reinsurance")  # fmt: skip
CYCLICAL = ("Auto Manufacturers", "Auto Parts", "Chemicals", "Specialty Chemicals",
            "Building Materials")  # fmt: skip

GROUPS = [
    Rule(C.US_AI, AI_HARDWARE, US_EXCHANGES, ("United States",), 10),
    Rule(C.EU_AI, (*AI_HARDWARE, "Electrical Equipment & Parts"), EU_EXCHANGES, EU_COUNTRIES, 15),
    Rule(C.EU_CTRL, DEFENSIVE, EU_EXCHANGES, EU_COUNTRIES, 15),
    Rule(C.EU_CYC, CYCLICAL, EU_EXCHANGES, EU_COUNTRIES, 15),
]
MIN_CAP_NOW = 1e9  # pre-filter (EUR, today) that keeps the profile look-ups manageable
SIZE_DATE = "2020-12-30"  # last trading day of 2020 on most exchanges


def _retry(f, tries: int = 5):
    for k in range(tries):
        try:
            return f()
        except Exception as exc:  # noqa: BLE001 - network errors vary; retried
            log.warning("yahoo request failed (%s), retrying", exc)
            time.sleep(2 * (k + 1))
    raise RuntimeError("Yahoo Finance request failed repeatedly")


def screen(rule: Rule) -> pd.DataFrame:
    """All quotes on the rule's exchanges in its industries (screener, paginated)."""
    q = Q("and", [Q("is-in", ["exchange", *rule.exchanges]),
                  Q("is-in", ["industry", *rule.industries])])  # fmt: skip
    rows, offset = [], 0
    while True:
        r = _retry(lambda o=offset: yf.screen(q, offset=o, size=250, sortField="intradaymarketcap",
                                     sortAsc=False))  # fmt: skip
        quotes = r.get("quotes", [])
        rows += quotes
        offset += len(quotes)
        if not quotes or offset >= r.get("total", 0):
            break
    keep = ["symbol", "longName", "exchange", "currency", "marketCap", "sharesOutstanding",
            "averageDailyVolume3Month", "regularMarketPrice", "quoteType"]  # fmt: skip
    df = pd.DataFrame(rows).reindex(columns=keep)
    return df[df["quoteType"].eq("EQUITY")].assign(group=rule.group)


def _fx_now(ccys) -> dict[str, float]:
    """Euros per unit of each currency, latest quote (pence handled as GBP / 100)."""
    out = {"EUR": 1.0, "GBp": None}
    for c in set(ccys) - {"EUR", "GBp"}:
        px = _retry(lambda c=c: yf.Ticker(f"EUR{c}=X").history(period="5d")["Close"])
        out[c] = 1 / float(px.iloc[-1])
    out["GBp"] = out.get("GBP", 1 / 0.85) / 100 if "GBP" in out else 1 / 85
    return out


def _profile(symbol: str) -> dict:
    i = _retry(lambda: yf.Ticker(symbol).info)
    return {"country": i.get("country"), "industry": i.get("industry")}


def _closes_2020(symbols: list[str]) -> pd.Series:
    """Unadjusted-for-dividends (split-adjusted) close on the last days of 2020."""
    px = _retry(lambda: yf.download(symbols, start="2020-12-20", end="2021-01-01",
                                    auto_adjust=False, progress=False, threads=False))  # fmt: skip
    close = px["Close"] if isinstance(px.columns, pd.MultiIndex) else px[["Close"]]
    return close.ffill().iloc[-1].reindex(symbols)


def _fx_2020(ccys) -> dict[str, float]:
    out = {"EUR": 1.0}
    for c in {c for c in ccys if c not in ("EUR", "GBp")} | {"GBP"}:
        px = _retry(lambda c=c: yf.download(f"EUR{c}=X", start="2020-12-20", end="2021-01-01",
                                            progress=False, auto_adjust=False))  # fmt: skip
        out[c] = 1 / float(px["Close"].squeeze().ffill().iloc[-1])
    out["GBp"] = out["GBP"] / 100
    return out


def build_universe() -> pd.DataFrame:
    """Screen, look up profiles and size every candidate; mark the reason for exclusion."""
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    cands = pd.concat([screen(r) for r in tqdm(GROUPS, desc="screening")], ignore_index=True)
    cands = cands.drop_duplicates(["group", "symbol"]).reset_index(drop=True)
    fx = _fx_now(cands["currency"].dropna().unique())
    cands["cap_now_eur"] = cands["marketCap"] * cands["currency"].map(fx)
    cands = cands[cands["cap_now_eur"] >= MIN_CAP_NOW].reset_index(drop=True)
    cache = C.DATA_DIR / "universe_profiles.csv"
    known = pd.read_csv(cache, index_col="symbol") if cache.exists() else pd.DataFrame()
    todo = [s for s in cands["symbol"].unique() if s not in known.index]
    new = pd.DataFrame(
        [_profile(s) for s in tqdm(todo, desc="profiles")], index=pd.Index(todo, name="symbol")
    )
    prof = pd.concat([known, new])
    prof.to_csv(cache)
    cands = cands.join(prof, on="symbol")
    close = pd.concat([_closes_2020(list(c)) for c in
                       [cands["symbol"][i : i + 40] for i in range(0, len(cands), 40)]])  # fmt: skip
    cands["close_2020"] = cands["symbol"].map(close[~close.index.duplicated()])
    fx20 = _fx_2020(cands["currency"].dropna().unique())
    cands["cap_2020_eur"] = (
        cands["close_2020"] * cands["sharesOutstanding"] * cands["currency"].map(fx20)
    )
    cands["traded_value"] = (
        cands["averageDailyVolume3Month"] * cands["regularMarketPrice"] * cands["currency"].map(fx)
    )
    cands.to_csv(C.DATA_DIR / "universe_raw.csv", index=False)  # before the rule: re-apply offline
    return apply_rule(cands)


def apply_rule(cands: pd.DataFrame) -> pd.DataFrame:
    """Steps 1-5 of the rule on the screened candidates; adds ``excluded`` and ``rank``."""
    df = cands.copy()
    rules = {r.group: r for r in GROUPS}
    home = df.apply(lambda x: x["country"] in rules[x["group"]].countries, axis=1)
    xetra_foreign = (df["exchange"].eq("GER") & df["country"].ne("Germany")) | (
        df["exchange"].eq("VIE") & df["country"].ne("Austria")
    )
    df["excluded"] = ""
    df.loc[~home, "excluded"] = "headquarters outside the region"
    df.loc[home & xetra_foreign, "excluded"] = "foreign secondary listing on Xetra or Vienna"
    df.loc[df["excluded"].eq("") & df["close_2020"].isna(), "excluded"] = (
        "no price history at end of 2020"
    )
    usd_line = df["currency"].eq("USD") & df["country"].ne("United States")
    df.loc[df["excluded"].eq("") & usd_line, "excluded"] = "US-dollar line of a European firm"
    ok = df["excluded"].eq("")
    # one listing per company: the most traded one
    df["company"] = (
        df["longName"].str.lower()
        .str.replace(r"\b(holding|n.v|s.a|ag|se|plc|p.l.c)\b.?", "", regex=True)
        .str.replace(r"[^a-z0-9]", "", regex=True)
    )  # fmt: skip
    best = df[ok].sort_values("traded_value", ascending=False).drop_duplicates("company").index
    df.loc[ok & ~df.index.isin(best), "excluded"] = "secondary listing of the same company"
    ok = df["excluded"].eq("")
    df["rank"] = df[ok].groupby("group")["cap_2020_eur"].rank(ascending=False, method="first")
    n = df["group"].map({r.group: r.n for r in GROUPS})
    df.loc[ok & (df["rank"] > n), "excluded"] = "outside the size cut-off"
    df["selected"] = df["excluded"].eq("")
    return df.sort_values(["group", "cap_2020_eur"], ascending=[True, False])


def save(df: pd.DataFrame) -> None:
    C.DATA_DIR.mkdir(exist_ok=True)
    df.to_csv(C.UNIVERSE_CSV, index=False)
    sel = df[df["selected"]].rename(columns={"symbol": "ticker", "longName": "name"})
    sel[
        ["ticker", "name", "group", "industry", "country", "currency", "cap_2020_eur", "rank"]
    ].to_csv(C.FIRMS_CSV, index=False)
