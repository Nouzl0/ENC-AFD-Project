"""Table and number output shared by all analysis steps.

Every table is written as CSV (full precision, for checking). Tables that the
paper shows are also written as a MyST ``{table}`` block in Markdown, which a
chapter pulls in with ``{include}`` and cites as ``[](#tbl-<name>)``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as C


def _fmt(v, digits: int) -> str:
    if isinstance(v, np.generic):
        v = v.item()  # numpy scalar -> Python scalar
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return f"{v:,}".replace(",", " ")
    if isinstance(v, float):
        return f"{v:.{digits}f}".replace("-", "−")
    return str(v)


def num(v: float, digits: int = 2) -> str:
    """Number as text with a typographic minus sign."""
    return _fmt(float(v), digits)


def ct(coef: float, t: float, digits: int = 2) -> str:
    """Estimate with its t-statistic in parentheses, e.g. "−7.71 (−6.55)"."""
    return "" if pd.isna(coef) else f"{num(coef, digits)} ({num(t)})"


_NUMERIC = re.compile(r"^[−\-+]?[\d.]")
# Long single words overflow narrow PDF table columns; a soft hyphen lets
# Typst break them and is invisible on the website.
SOFT_BREAKS = {"STMicroelectronics": "STMicro­electronics"}


def _is_numeric(col: pd.Series) -> bool:
    if pd.api.types.is_numeric_dtype(col) and not pd.api.types.is_bool_dtype(col):
        return True
    vals = [v for v in col if isinstance(v, str) and v]
    return bool(vals) and all(_NUMERIC.match(v) for v in vals)


def _cell(text: str) -> str:
    for word, broken in SOFT_BREAKS.items():
        text = text.replace(word, broken)
    return text.replace("|", r"\|")


def to_markdown(df: pd.DataFrame, digits: int | dict = 2) -> str:
    """Pipe table; ``digits`` is one number or a {column: digits} map."""
    dig = {c: digits.get(c, 2) if isinstance(digits, dict) else digits for c in df}
    lines = [
        "| " + " | ".join(_cell(str(c)) for c in df) + " |",
        "|" + "|".join("---:" if _is_numeric(df[c]) else "---" for c in df) + "|",
    ]
    lines += [
        "| " + " | ".join(_cell(_fmt(row[c], dig[c])) for c in df) + " |"
        for _, row in df.iterrows()
    ]
    return "\n".join(lines) + "\n"


def save_table(
    df: pd.DataFrame, name: str, digits: int | dict = 2, caption: str | None = None
) -> Path:
    """Write ``name``.csv, and with a caption also the Markdown table block."""
    C.TAB_DIR.mkdir(parents=True, exist_ok=True)
    path = C.TAB_DIR / f"{name}.csv"
    df.to_csv(path, index=False)
    if caption:
        label = "tbl-" + name.replace("_", "-")
        md = f":::{{table}} {caption}\n:label: {label}\n\n{to_markdown(df, digits)}:::\n"
        (C.TAB_DIR / f"{name}.md").write_text(md, encoding="utf-8")
    return path


def _plain(v):
    """JSON-ready value: numpy scalars, timestamps and rounded floats."""
    if isinstance(v, dict):
        return {str(k): _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if isinstance(v, np.generic):
        v = v.item()
    if isinstance(v, float):
        return round(v, 4)
    if isinstance(v, pd.Timestamp):
        return str(v.date())
    return v


def save_numbers(numbers: dict) -> Path:
    """Key numbers quoted in the text, so the prose can be checked against them."""
    C.TAB_DIR.mkdir(parents=True, exist_ok=True)
    path = C.TAB_DIR / "key_numbers.json"
    path.write_text(json.dumps(_plain(numbers), indent=2, ensure_ascii=False), encoding="utf-8")
    return path
