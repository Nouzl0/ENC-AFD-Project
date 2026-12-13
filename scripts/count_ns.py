"""Count normostrany (1 NS = 1,800 characters with spaces) of the paper's main text.

Figures, tables, included files, labels and the appendix are not counted.
Usage: python scripts/count_ns.py [--min 9 --max 11]
"""

import argparse
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
NS = 1800
SKIP = {"index.md", "appendix.md"}


def chapters() -> list[Path]:
    """Chapter files in the order of the toc in myst.yml."""
    toc = re.findall(r"- file:\s*(\S+)", (DOCS / "myst.yml").read_text(encoding="utf-8"))
    return [DOCS / f for f in toc if f not in SKIP]


def main_text(md: str) -> str:
    md = re.sub(r"^:::\{(figure|table)\}.*?^:::\s*$", "", md, flags=re.S | re.M)
    md = re.sub(r"^```\{include\}.*?^```\s*$", "", md, flags=re.S | re.M)
    md = re.sub(r"^\(\S+\)=\s*$", "", md, flags=re.M)  # labels
    md = re.sub(r"\n{2,}", "\n", md)
    return md.strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", type=float, default=9)
    ap.add_argument("--max", type=float, default=11)
    a = ap.parse_args()
    total = 0
    for f in chapters():
        n = len(main_text(f.read_text(encoding="utf-8")))
        total += n
        print(f"{f.name:<20}{n:>8,} chars {n / NS:>6.2f} NS")
    print(f"{'total':<20}{total:>8,} chars {total / NS:>6.2f} NS")
    ok = a.min <= total / NS <= a.max
    print("OK" if ok else f"outside {a.min}-{a.max} NS")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
