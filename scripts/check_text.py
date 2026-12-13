"""Readability lint for the paper's main text.

Errors (exit code 1): unknown citation keys, links to missing labels,
more than MAX_FORMULAS display formulas. Warnings: long sentences, jargon.
Usage: python scripts/check_text.py [--max-words 30]
"""

import argparse
import re
import sys

from count_ns import DOCS, chapters, main_text

MAX_FORMULAS = 2
JARGON = [
    "heteroskedastic",
    "identification",
    "dimson",
    "orthogonal",
    "idiosyncratic",
    "furthermore",
    "moreover",
    "henceforth",
    "thereby",
    "whereby",
    "notwithstanding",
    "aforementioned",
    "salient",
    "endogen",
    "exogen",
    "stochastic",
    "asymptotic",
]


def sentences(text: str) -> list[str]:
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    text = re.sub(r"^\s*([-*]|\d+\.)\s+", "", text, flags=re.M)
    out = []
    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            continue
        out += [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(*\[@])", line) if s.strip()]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-words", type=int, default=30)
    a = ap.parse_args()
    bib = set(re.findall(r"@\w+\{(\w+),", (DOCS / "references.bib").read_text(encoding="utf-8")))
    all_md = "".join(p.read_text(encoding="utf-8") for p in DOCS.glob("*.md"))
    labels = set(re.findall(r"^\((\S+)\)=", all_md, flags=re.M))
    labels |= set(re.findall(r":label:\s*(\S+)", all_md))
    labels |= set(
        re.findall(
            r":label:\s*(\S+)",
            "".join(p.read_text(encoding="utf-8") for p in (DOCS / "tables").glob("*.md")),
        )
    )
    errors = warnings = 0
    formulas = 0
    for f in chapters():
        raw = f.read_text(encoding="utf-8")
        formulas += raw.count("$$") // 2
        for key in re.findall(r"@([A-Z][A-Za-z]+\d{4})", raw):
            if key not in bib:
                print(f"ERROR {f.name}: unknown citation @{key}")
                errors += 1
        for target in re.findall(r"\]\(#([\w-]+)\)", raw):
            if target not in labels:
                print(f"ERROR {f.name}: link to missing label #{target}")
                errors += 1
        text = main_text(raw)
        for s in sentences(text):
            n = len(s.split())
            if n > a.max_words:
                print(f"warn  {f.name}: {n} words: {s[:90]}...")
                warnings += 1
        low = re.sub(r"@\w+", "", text).lower()  # citation keys are not jargon
        for w in JARGON:
            if w in low:
                print(f"warn  {f.name}: jargon '{w}'")
                warnings += 1
    # every figure and table should be pointed to from the text, or nobody reads it
    pointed = set(re.findall(r"\]\(#([\w-]+)\)", all_md))
    for label in sorted(lab for lab in labels if lab.startswith(("fig-", "tbl-"))):
        if label not in pointed:
            print(f"warn  {label} is never referred to in the text")
            warnings += 1
    if formulas > MAX_FORMULAS:
        print(f"ERROR {formulas} display formulas (max {MAX_FORMULAS})")
        errors += 1
    print(f"{errors} errors, {warnings} warnings, {formulas} display formulas")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
