"""Project configuration: paths, sample, firm groups, events and parameters.

Everything that defines the analysis lives here so that it is fixed in one
place before any results are computed. Changing a firm list or an event date
here and re-running the pipeline updates every table and figure.
"""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


def ts(date: str) -> pd.Timestamp:
    """A date as a Timestamp (typed as one: ``pd.Timestamp(str)`` may be NaT)."""
    out = pd.Timestamp(date)
    assert isinstance(out, pd.Timestamp), date
    return out


# ── Paths ─────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"
FIG_DIR = DOCS_DIR / "figures"
TAB_DIR = DOCS_DIR / "tables"

PRICES_CSV = DATA_DIR / "prices.csv"
EARNINGS_CSV = DATA_DIR / "nvda_earnings.csv"
UNIVERSE_CSV = DATA_DIR / "universe.csv"  # every screened candidate (universe.py)
FIRMS_CSV = DATA_DIR / "firms.csv"  # the selected firms
OPENS_CSV = DATA_DIR / "opens.csv"  # opening prices of the European firms

# ── Sample ────────────────────────────────────────────────────────────────
# Analysis sample: Jan 2021 - Nov 2026. Prices are downloaded from Oct 2019 so
# that events early in the sample have a full 250-day estimation window.
DOWNLOAD_START = "2019-10-01"
SAMPLE_START = ts("2021-01-01")
SAMPLE_END = ts("2026-11-30")
DOWNLOAD_END = "2026-12-01"  # yfinance end date is exclusive

# ── Firm groups ───────────────────────────────────────────────────────────
US_AI, EU_AI, EU_CTRL, EU_CYC = "US AI", "EU AI-linked", "EU defensive", "EU cyclical"
GROUP_ORDER = [US_AI, EU_AI, EU_CTRL, EU_CYC]


@dataclass(frozen=True)
class Firm:
    ticker: str
    name: str
    group: str
    subsector: str
    country: str = ""
    currency: str = "EUR"


SUBSECTOR = {  # Yahoo industry -> short label
    "Semiconductors": "Chips", "Semiconductor Equipment & Materials": "Chip equipment",
    "Electrical Equipment & Parts": "Electrical equipment",
    "Packaged Foods": "Food", "Confectioners": "Food", "Farm Products": "Food",
    "Grocery Stores": "Food retail", "Food Distribution": "Food retail",
    "Household & Personal Products": "Household & personal", "Tobacco": "Tobacco",
    "Auto Manufacturers": "Autos", "Auto Parts": "Autos", "Chemicals": "Chemicals",
    "Specialty Chemicals": "Chemicals", "Building Materials": "Building materials",
}  # fmt: skip
LEGAL = r"(,? (Holding|Holdings|Group|N\.V\.|NV|SE|AG|S\.A\.|SA|S\.p\.A\.|plc|PLC|Inc\.|Inc|"
LEGAL += r"Corporation|Corp\.|Company|Co\.|ASA|A/S|AB|Oyj|KGaA|& Co\.|Ltd\.|Limited|"
LEGAL += r"Incorporated|S\.E\.|Aktiengesellschaft|Holding AG|SpA))+$"
SHORT_NAME = {"Advanced Micro Devices": "AMD", "NVIDIA": "Nvidia", "QUALCOMM": "Qualcomm",
              "Micron Technology": "Micron", "ABB Ltd": "ABB", "L'Air Liquide": "Air Liquide",
              "EMS-CHEMIE HOLDING": "EMS-Chemie", "Anheuser-Busch InBev SA/NV": "AB InBev",
              "British American Tobacco p.l.c.": "British American Tobacco",
              "Münchener Rückversicherungs-Gesellschaft Aktiengesellschaft in München": "Munich Re",
              "Assicurazioni Generali": "Generali", "BE Semiconductor Industries": "BE Semiconductor",
              "Infineon Technologies": "Infineon", "Bayerische Motoren Werke": "BMW"}  # fmt: skip


def short_name(name: str) -> str:
    import re

    for _ in range(3):
        name = re.sub(LEGAL, "", name.strip()).strip(" ,")
    return SHORT_NAME.get(name, name)


def subsector(industry: str) -> str:
    industry = str(industry).replace(" - ", "—")
    if industry.startswith("Insurance"):
        return "Insurance"
    if industry.startswith("Beverages"):
        return "Beverages"
    return SUBSECTOR.get(industry, industry)


def _load_firms() -> list[Firm]:
    """The rule-based groups selected by ``universe.py`` (data/firms.csv)."""
    if not FIRMS_CSV.exists():
        return []
    f = pd.read_csv(FIRMS_CSV)
    return [Firm(r.ticker, short_name(r.name), r.group, subsector(r.industry), r.country,
                 r.currency) for r in f.itertuples()]  # fmt: skip


FIRMS: list[Firm] = _load_firms()
FIRM_BY_TICKER = {f.ticker: f for f in FIRMS}


def tickers(group: str) -> list[str]:
    return [f.ticker for f in FIRMS if f.group == group]


# The groups of the seminar presentation, picked by hand (robustness check only)
HAND_PICKED = {
    US_AI: ["NVDA", "AMD", "AVGO", "MU", "TSM", "MSFT", "GOOGL", "META", "AMZN", "ORCL"],
    EU_AI: ["ASML.AS", "ASM.AS", "BESI.AS", "IFX.DE", "STMMI.MI", "AIXA.DE", "SOI.PA", "SU.PA",
            "ENR.DE", "LR.PA", "PRY.MI", "NEX.PA", "ABBN.SW", "NKT.CO", "SAP.DE"],
    EU_CTRL: ["NESN.SW", "ULVR.L", "OR.PA", "ABI.BR", "DGE.L", "BN.PA", "HEIA.AS", "HEN3.DE",
              "BEI.DE", "ALV.DE", "MUV2.DE", "ZURN.SW", "CS.PA", "IBE.MC", "DTE.DE"],
}  # fmt: skip


# ── Benchmarks and FX ─────────────────────────────────────────────────────
STOXX = "^STOXX"  # STOXX Europe 600 index
STOXX_ETF = "EXSA.DE"  # iShares STOXX Europe 600 ETF, fills index gaps
SPX = "^GSPC"
BENCHMARKS = [STOXX, STOXX_ETF, SPX]

# Price of one euro in the local currency (Yahoo "EURxxx=X" quotes)
FX = {c: f"EUR{c}=X" for c in ("CHF", "GBP", "DKK", "SEK", "NOK")}
SUFFIX_CCY = {".SW": "CHF", ".L": "GBP", ".CO": "DKK", ".ST": "SEK", ".OL": "NOK"}


def currency(ticker: str) -> str:
    """Trading currency (GBp quotes count as GBP: returns are unaffected)."""
    if ticker in FIRM_BY_TICKER:
        return FIRM_BY_TICKER[ticker].currency.replace("GBp", "GBP")
    for suffix, ccy in SUFFIX_CCY.items():
        if ticker.endswith(suffix):
            return ccy
    return "USD" if "." not in ticker else "EUR"


EU_TICKERS = list(dict.fromkeys(
    [f.ticker for f in FIRMS if f.group != US_AI] + HAND_PICKED[EU_AI] + HAND_PICKED[EU_CTRL]))  # fmt: skip
US_TICKERS = list(dict.fromkeys(tickers(US_AI) + HAND_PICKED[US_AI]))
ALL_TICKERS = EU_TICKERS + US_TICKERS + BENCHMARKS + list(FX.values())

# ── Events ────────────────────────────────────────────────────────────────
CHATGPT = ts("2022-11-30")


@dataclass(frozen=True)
class Event:
    key: str
    label: str
    day0: pd.Timestamp  # first European trading day that can react
    us_day0: pd.Timestamp  # first US trading day that can react
    kind: str  # "AI" or "non-AI"
    note: str


EVENTS: dict[str, Event] = {
    e.key: e
    for e in [
        Event("deepseek", "DeepSeek sell-off", ts("2025-01-27"), ts("2025-01-27"), "AI",
              "R1 released 20 Jan; app went viral over the weekend"),
        Event("liberation", "Liberation Day tariffs", ts("2025-04-03"), ts("2025-04-03"),
              "non-AI", "Announced 2 Apr after the US close"),
    ]
}  # fmt: skip
DEEPSEEK_R1 = ts("2025-01-20")  # alternative day 0 (robustness)

# Nvidia announces after the US close, so the market reacts the next trading
# day. Known announcement dates 2021-2025 (cross-check and fallback for the
# yfinance earnings calendar).
NVDA_EARNINGS_KNOWN = pd.to_datetime([
    "2021-02-24", "2021-05-26", "2021-08-18", "2021-11-17",
    "2022-02-16", "2022-05-25", "2022-08-24", "2022-11-16",
    "2023-02-22", "2023-05-24", "2023-08-23", "2023-11-21",
    "2024-02-21", "2024-05-22", "2024-08-28", "2024-11-20",
    "2025-02-26", "2025-05-28", "2025-08-27", "2025-11-19",
])  # fmt: skip

# ── Method parameters ─────────────────────────────────────────────────────
EST_LEN = 250  # estimation window length (trading days)
EST_GAP = 30  # gap between estimation window and day 0
WINDOWS = [(0, 0), (0, 1), (-1, 1), (0, 2), (0, 5), (-5, 5)]
MAIN_WINDOW = (0, 1)
EXCLUDE_RADIUS = 5  # days around other events dropped from estimation windows
CRASH_Q = 0.02  # shock days: bottom / top 2 % of the US AI-specific (or S&P 500) return
VAR_MAXLAGS = 5

# Spin-offs that Yahoo Finance does not adjust for: the price falls by the value
# of the spun-off shares on the ex-date. That day's return is set to missing.
UNADJUSTED_SPINOFFS = [("HOLN.SW", "2025-06-16")]  # Holcim: Amrize spin-off
