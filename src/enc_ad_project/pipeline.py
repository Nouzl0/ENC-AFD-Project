"""The whole analysis: data -> descriptives -> four tests -> robustness.

Figures go to docs/figures/, tables to docs/tables/ (CSV; Markdown too for the
tables the paper includes), and the numbers quoted in the paper to
docs/tables/key_numbers.json. Run it with ``uv run enc-ad-project run``.
"""

from __future__ import annotations

import time

from tqdm.auto import tqdm

from . import appendix, descriptives, did, event_study, report, robustness, timing
from . import config as C
from . import data as D

STEPS = {
    "descriptives": descriptives.run,
    "event_study": event_study.run,
    "did": did.run,
    "timing": timing.run,
    "robustness": robustness.run,
}


def run(refresh: bool = False) -> dict:
    t0 = time.time()
    C.TAB_DIR.mkdir(parents=True, exist_ok=True)
    d = D.load(refresh)
    D.quality_report(d).to_csv(C.TAB_DIR / "data_quality.csv", index=False)
    key: dict = {"sample": {
        "start": str(C.SAMPLE_START.date()), "end": str(C.SAMPLE_END.date()),
        "eu_days": len(d.in_sample(d.eu)), "us_days": len(d.in_sample(d.us)),
        "joint_days": len(d.in_sample(d.joint)), "n_ai": len(d.ai), "n_ctrl": len(d.ctrl),
        "n_us": len(d.us_firms), "n_earnings": len(d.earnings),
    }}  # fmt: skip
    for name, step in (bar := tqdm(STEPS.items(), desc="analysis")):
        bar.set_postfix_str(name)
        key[name] = step(d)
    appendix.run(d, key)
    report.save_numbers(key)
    print(summary(key))
    print(f"done in {time.time() - t0:.0f} s; figures in {C.FIG_DIR}, tables in {C.TAB_DIR}")
    return key


def summary(k: dict) -> str:
    """The answers to the four questions, one per line."""
    tab = appendix.hypothesis_table(k)
    return "\n".join(f"{q.split(')')[0].strip('(')}: {a} | {e}" for q, a, e in
                     zip(tab["Question"], tab["Answer"], tab["Main evidence"]))  # fmt: skip
