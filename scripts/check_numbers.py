"""Check that every number in the paper's text was actually computed.

Each number in the main chapters (and figure captions) is looked up among the
values in docs/tables/key_numbers.json and docs/tables/*.csv, also as a share
(x 100) and with either sign. A number counts as found if a computed value
rounds to it at the precision written; a count (a whole number not followed
by %) must equal a computed whole number or table length; after "about", "almost", "roughly" or
"around" a 10 % gap is allowed. Years, dates, clock times and list numbers are
skipped. Unfound numbers are printed for a manual look; they are not always
wrong (a number can come from a sum or a ratio), so the exit code stays 0.
Usage: python scripts/check_numbers.py [--all]  (--all also lists found numbers)
"""

import argparse
import csv
import json
import re
import sys

from count_ns import DOCS, chapters

BIG = 80  # rows; per-firm tables (45 rows) stay in, panels and day lists go
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
NUM = re.compile(r"(?<![\w.])[−-]?\d[\d,]*(?:\.\d+)?")
APPROX = re.compile(r"(about|almost|roughly|around|nearly|some)\s+\S*$", re.I)


def computed() -> tuple[list[float], set[int]]:
    """All computed values (also x 100, sign dropped) and the whole-number counts."""
    vals: list[float] = []
    ints: set[int] = set()

    def add(text: str) -> None:
        text = re.sub(r"\d{4}-\d\d-\d\d|\d{4}Q\d", " ", text)  # dates and quarters
        for tok in re.findall(r"-?\d+(?:\.\d+)?", text.replace("−", "-").replace(",", "")):
            vals.append(float(tok))
            if "." not in tok:
                ints.add(abs(int(tok)))

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            ints.add(len(v))
            for x in v:
                walk(x)
        elif isinstance(v, bool):
            pass
        elif isinstance(v, int):
            vals.append(float(v))
            ints.add(abs(v))
        elif isinstance(v, float):
            vals.append(v)
        elif isinstance(v, str):
            add(v)

    walk(json.loads((DOCS / "tables" / "key_numbers.json").read_text(encoding="utf-8")))
    for f in (DOCS / "tables").glob("*.csv"):
        with f.open(encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        if len(rows) > BIG:  # large panels would match almost any number
            continue
        ints.add(len(rows) - 1)
        for row in rows:
            for cell in row:
                add(cell)
    out = {abs(round(c, 6)) for v in vals for c in (v, 100 * v)}
    return sorted(out), ints


def skip(text: str, start: int, end: int, raw: str) -> bool:
    before, after = text[max(0, start - 12) : start], text[end : end + 12]
    v = raw.replace(",", "").replace("−", "-").lstrip("-")
    if re.fullmatch(r"(19|20)\d\d", v):  # a year
        return True
    if re.match(rf"\s*({MONTHS})", after) or re.search(rf"({MONTHS})\s*$", before):  # a date
        return True
    if after.startswith(":") and re.match(r":\d\d", after) or re.search(r"\d:$", before):
        return True  # a clock time
    if re.match(r"\s*invested", after):  # "value of 100 invested"
        return True
    if re.search(r"(S&P|Europe)\s*$", before):  # index names
        return True
    if re.match(r"Q\d", after) or re.search(r"\dQ$", before):  # a quarter
        return True
    line_start = text[text.rfind("\n", 0, start) + 1 : end + 2]
    return bool(re.match(r"^\s*\d+\.\s", line_start))  # a numbered list item


def found(x: float, decimals: int, approx: bool, pct: bool, vals, ints) -> bool:
    x = abs(x)
    if decimals == 0 and not pct and not approx:  # a count must be a computed whole number
        return int(x) in ints
    tol = max(0.1 * x, 0.5 * 10**-decimals) if approx else 0.5 * 10**-decimals + 1e-9
    return any(abs(v - x) <= tol for v in vals)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    vals, ints = computed()
    missing = 0
    for f in chapters():
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith(("#", "(", ":label", "```", ":::{")) or "figures/" in line:
                continue
            text = re.sub(r"\[[^\]]*\]\([^)]*\)|@\w+", lambda m: " " * len(m.group()), line)
            for m in NUM.finditer(text):
                raw = m.group()
                if skip(text, m.start(), m.end(), raw):
                    continue
                x = float(raw.replace(",", "").replace("−", "-"))
                dec = len(raw.split(".")[1]) if "." in raw else 0
                pct = text[m.end() :].lstrip().startswith(("%", "times", "×"))
                ok = found(x, dec, bool(APPROX.search(text[: m.start()])), pct, vals, ints)
                if not ok or a.all:
                    ctx = text[max(0, m.start() - 40) : m.end() + 25].strip()
                    print(f"{'ok  ' if ok else 'chk '} {f.name}:{i}: {raw:>7}  …{ctx}…")
                missing += not ok
    print(f"{missing} numbers not found among the computed results (check them by hand)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
