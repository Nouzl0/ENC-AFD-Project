"""Figures for the paper. Each function draws results computed elsewhere.

Style: the four group colours are categorical slots 1-4 of a validated
palette (colour follows the group, never its rank); differences between groups
(the AI spread, DiD coefficients) are not a group and are drawn in ink. Orange,
aqua and yellow are below 3:1 contrast on white, so every series is also named
in a legend or a direct label, and no scatter-type chart shows more than three
group colours (the fourth fails the all-pairs colour-vision check). Figures are drawn at their printed size (the PDF
places them at 90 % of the 6.5 in text width), so font sizes are real points.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from . import config as C  # noqa: E402
from .report import num  # noqa: E402

COLORS = {C.US_AI: "#257de0", C.EU_AI: "#f47230", C.EU_CTRL: "#00b894", C.EU_CYC: "#f2a600"}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SPREAD, SPREAD_LABEL, SPREAD_CYC_LABEL = INK, "AI-linked − defensive", "AI-linked − cyclical"
BAND, MARK = "#d9d9d9", "#9a9a9a"  # confidence bands, event reference lines
FULL_W = 5.85
EVENT_MARKERS = [
    (C.CHATGPT, "ChatGPT"),
    (C.EVENTS["deepseek"].day0, "DeepSeek"),
    (C.EVENTS["liberation"].day0, "Liberation Day"),
]
PANEL_GROUPS = [("EU_AI", C.EU_AI), ("EU_CTRL", C.EU_CTRL)]

plt.rcParams.update({
    "figure.dpi": 100, "savefig.dpi": 220, "figure.figsize": (FULL_W, 2.8),
    "figure.constrained_layout.use": True,
    "figure.constrained_layout.h_pad": 0.04, "figure.constrained_layout.w_pad": 0.04,
    "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"], "font.size": 8,
    "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.titlepad": 6, "axes.labelsize": 8, "axes.labelcolor": INK2,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
    "grid.color": GRID, "grid.linewidth": 0.5, "grid.linestyle": "-",
    "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 3, "ytick.major.pad": 3,
    "lines.linewidth": 1.4, "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
    "lines.markersize": 4, "errorbar.capsize": 0,
    "legend.frameon": False, "legend.fontsize": 7.5, "legend.handlelength": 1.6,
    "legend.borderaxespad": 0.2, "text.color": INK,
    "svg.fonttype": "path",  # the figure looks the same on every machine
})  # fmt: skip


# ── Helpers ───────────────────────────────────────────────────────────────
def save(fig: plt.Figure, name: str) -> Path:
    """Write ``name``.svg (vector, used by the paper) and ``name``.png (preview)."""
    C.FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = C.FIG_DIR / f"{name}.svg"
    for p in (path, path.with_suffix(".png")):
        fig.savefig(p, facecolor="white", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    return path


def event_lines(ax, markers=EVENT_MARKERS, labels: bool = True, left=("DeepSeek",)) -> None:
    """Hairline reference lines for dated events; names in ``left`` go left of the line."""
    for day, name in markers:
        ax.axvline(day, color=MARK, lw=0.6, zorder=0.5)
        if labels:
            on_left = name in left
            ax.annotate(name, (day, 1.0), xycoords=("data", "axes fraction"),
                        xytext=(-3 if on_left else 3, -1), textcoords="offset points",
                        ha="right" if on_left else "left", va="top", fontsize=7, color=INK2)  # fmt: skip


def end_label(ax, x, y, text: str) -> None:
    """Direct label at the end of a line, in text ink (never the series colour)."""
    ax.annotate(text, (x, y), xytext=(4, 0), textcoords="offset points", va="center",
                fontsize=7.5, color=INK)  # fmt: skip


def end_labels(ax, items: list[tuple], min_gap: float = 0.07) -> None:
    """End-of-line labels pushed apart vertically so they never overlap.

    ``items`` holds (x, y, text) in data units; ``min_gap`` is in axes fraction.
    Call after the axis limits and scale are final.
    """
    to_ax = ax.transAxes.inverted()
    pts = sorted((to_ax.transform(ax.transData.transform((mdates.date2num(x), y)))[1], t, x, y)
                 for x, y, t in items)  # fmt: skip
    ys = [q[0] for q in pts]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + min_gap)
    for (_, t, x, y), yy in zip(pts, ys):
        ax.annotate(t, (x, y), xytext=(1.01, yy), textcoords="axes fraction",
                    va="center", fontsize=7.5, color=INK)  # fmt: skip


def date_axis(ax, pad_days: int = 0) -> None:
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(C.SAMPLE_START, C.SAMPLE_END + pd.Timedelta(days=pad_days))


def point_ranges(ax, xs, est, se, label=None, filled=True, marker="o", horizontal=False):
    """Estimates with 95 % intervals; hollow markers for the secondary series."""
    est, se = np.asarray(est, float), np.asarray(se, float)
    lo, hi = est - 1.96 * se, est + 1.96 * se
    (ax.hlines if horizontal else ax.vlines)(xs, lo, hi, color=MARK, lw=1.0)
    x, y = (est, xs) if horizontal else (xs, est)
    ax.scatter(x, y, s=20, marker=marker, zorder=3, label=label, lw=0.9,
               color=SPREAD if filled else "white", edgecolor=SPREAD)  # fmt: skip


# ── Data ──────────────────────────────────────────────────────────────────
def cumulative(levels: dict[str, pd.Series]) -> Path:
    """Value of 100 invested in each group portfolio (log scale)."""
    fig, ax = plt.subplots(figsize=(FULL_W, 2.7))
    for label, lv in levels.items():
        ax.plot(lv.index, lv, color=COLORS[label], lw=1.1, label=label)
    ax.set_yscale("log")
    ax.set_yticks([50, 100, 200, 400, 800])
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}"))
    ax.yaxis.set_minor_formatter(plt.NullFormatter())
    ax.tick_params(axis="y", which="minor", length=0)
    ax.set_ylim(60, 900)
    ax.set_ylabel("Value of 100 invested in Jan 2021\n(log scale)")
    event_lines(ax)
    date_axis(ax)
    end_labels(
        ax, [(lv.index[-1], lv.iloc[-1], f"{k}  {lv.iloc[-1]:.0f}") for k, lv in levels.items()]
    )
    ax.legend(loc="upper left", bbox_to_anchor=(0, 0.9))
    return save(fig, "cumulative_returns")


# ── Event study ───────────────────────────────────────────────────────────
def deepseek_firms(ps: pd.DataFrame, col: str = "DeepSeek AR day 0 (%)") -> Path:
    """DeepSeek-day abnormal return of every European firm, by subsector."""
    groups = [C.EU_AI, C.EU_CTRL, C.EU_CYC]
    fig, axes = plt.subplots(1, 3, figsize=(FULL_W, 3.6), sharex=True)
    for ax, label in zip(axes, groups):
        g = ps[ps["Group"] == label]
        # subsector blocks ordered by their average reaction, firms sorted within
        order = list(g.groupby("Subsector")[col].mean().sort_values().index)
        ticks, names, y = [], [], 0.0
        for k, sub in enumerate(order):
            if k:
                ax.axhline(y - 0.7, color=GRID, lw=0.5)
            ticks.append(y)
            names.append(sub)
            for v, firm in g[g["Subsector"] == sub].sort_values(col)[[col, "Firm"]].values:
                y += 1
                ax.barh(y, v, height=0.62, color=COLORS[label], lw=0)
                ticks.append(y)
                names.append(firm)
            y += 1.4
        ax.set_yticks(ticks, names)
        for tick, name in zip(ax.get_yticklabels(), names):
            if name in order:
                tick.set_fontweight("bold")
                tick.set_color(INK)
        ax.set_ylim(y - 0.6, -0.8)
        ax.axvline(0, color=AXIS, lw=0.6)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        ax.set_title(label.removeprefix("EU "))
        ax.tick_params(axis="y", labelsize=6.5)
    fig.supxlabel("Abnormal return on DeepSeek day, 27 Jan 2025 (%)", fontsize=8, color=INK2)
    return save(fig, "deepseek_firms")


# ── H1: AI crash and rally days ───────────────────────────────────────────
def shock_paths(paths: dict[str, pd.DataFrame], summ: pd.DataFrame) -> Path:
    """H1 in two pictures.

    (a) Average abnormal return of the three European groups around the AI
    crash days, set to zero the day before, so the gap opens on day 0 and stays.
    (b) The US AI-specific move and the two-day AI spread on crash and rally
    days side by side: Europe follows the US down more than up.
    """
    fig, (a, b) = plt.subplots(1, 2, figsize=(FULL_W, 2.7), gridspec_kw={"width_ratios": [1.45, 1]})
    g = paths["AI crash"]
    g = g - g.loc[-1]  # cumulate from the shock day
    g = g.loc[-1:]
    a.axvspan(-0.5, 1.5, color="#f3f3f3", lw=0, zorder=0)
    a.annotate("shock day and the day after", (0.5, 1.0), xycoords=("data", "axes fraction"),
               xytext=(0, -2), textcoords="offset points", ha="center", va="top", fontsize=6.5,
               color=INK2)  # fmt: skip
    for c, lab in [("EU_CTRL", C.EU_CTRL), ("EU_CYC", C.EU_CYC), ("EU_AI", C.EU_AI)]:
        a.plot(g.index, g[c], color=COLORS[lab], lw=1.4, marker="o", ms=2.8, label=lab)
    a.axhline(0, color=AXIS, lw=0.6)
    a.set_xticks(range(-1, 6), ["day\nbefore", "0", "1", "2", "3", "4", "5"])
    a.set_xlim(-1.2, 6.6)
    a.set_ylim(min(g["EU_AI"].min(), -4.5) - 0.4, 2.2)
    for c, lab in [("EU_CTRL", C.EU_CTRL), ("EU_CYC", C.EU_CYC), ("EU_AI", C.EU_AI)]:
        v = g[c].iloc[-1]
        a.annotate(f"{lab.removeprefix('EU ')} {num(v, 1)} %", (5, v), xytext=(4, 0),
                   textcoords="offset points", va="center", fontsize=7)  # fmt: skip
    a.set_xlabel("European trading days after a US AI crash")
    a.set_ylabel("Abnormal return since the day before (%)")
    a.set_title("(a) AI suppliers fall, defensive stocks rise")
    a.legend(loc="center right", bbox_to_anchor=(1.0, 0.42), fontsize=7)

    rows = {n: summ[(summ["Days"] == n) & (summ["Portfolio"] == SPREAD_LABEL)].iloc[0]
            for n in ("AI crash days", "AI rally days")}  # fmt: skip
    xs = np.arange(2)
    us = [rows[n]["US AI-specific (%)"] for n in rows]
    eu = [rows[n]["_car"] for n in rows]
    w = 0.36
    b.bar(xs - w / 2 - 0.02, us, w, color=COLORS[C.US_AI], label="US AI stocks (AI-specific)")
    b.bar(xs + w / 2 + 0.02, eu, w, color=SPREAD, label="Europe: AI spread")
    for x, v in [*zip(xs - w / 2 - 0.02, us), *zip(xs + w / 2 + 0.02, eu)]:
        b.annotate(f"{'+' if v > 0 else ''}{num(v, 1)}", (x, v), xytext=(0, 3 if v > 0 else -3),
                   textcoords="offset points", ha="center", va="bottom" if v > 0 else "top",
                   fontsize=7)  # fmt: skip
    b.axhline(0, color=AXIS, lw=0.6)
    b.set_xticks(xs, [f"{rows[n]['N']} {n}" for n in rows])
    b.set_ylim(min(eu + us) - 1.6, max(eu + us) + 2.4)
    b.set_ylabel("Two-day move (%)")
    b.set_title("(b) Europe follows down more than up")
    b.legend(loc="upper left", fontsize=7)
    return save(fig, "h1_shock_paths")


# ── H2: co-movement over time ─────────────────────────────────────────────
def did_h2(levels: pd.DataFrame, dyn: pd.DataFrame, gap: pd.Series, brk: dict) -> Path:
    """H2: beta of each European group on US AI by half-year, with the average
    before and after ChatGPT (dashed). The AI suppliers' line stays flat; the
    other groups drift down. ``dyn``, ``gap`` and ``brk`` are kept for callers;
    the break test is reported in the text and the appendix table."""

    # half-years smooth the noisy quarterly betas; ChatGPT (30 Nov 2022) falls
    # at the end of 2022H2, so the halves split cleanly into before and after
    key = pd.Index([q.year + 0.5 * (q.quarter > 2) for q in levels.index])
    half = levels.groupby(key).mean()
    x = pd.DatetimeIndex([pd.Timestamp(int(k), 4 if k == int(k) else 10, 1) for k in half.index])
    post = x >= C.CHATGPT
    fig, ax = plt.subplots(figsize=(FULL_W, 2.9))
    ax.axvspan(C.SAMPLE_START, C.CHATGPT, color="#f3f3f3", lw=0, zorder=0)
    labels = []
    for c, lab in [("ai", C.EU_AI), ("cyc", C.EU_CYC), ("ctrl", C.EU_CTRL)]:
        ax.plot(x, half[c], color=COLORS[lab], lw=1.4, marker="o", ms=3, label=lab)
        pre_m, post_m = half[c][~post].mean(), half[c][post].mean()
        ax.hlines(pre_m, C.SAMPLE_START, C.CHATGPT, color=COLORS[lab], lw=0.9, ls=(0, (4, 2)))
        ax.hlines(post_m, C.CHATGPT, C.SAMPLE_END, color=COLORS[lab], lw=0.9, ls=(0, (4, 2)))
        labels.append((C.SAMPLE_END, post_m,
                       f"{lab.removeprefix('EU ')}: {num(pre_m, 2)} → {num(post_m, 2)}"))  # fmt: skip
    ax.axhline(0, color=AXIS, lw=0.6)
    ax.axvline(C.CHATGPT, color=MARK, lw=0.6)
    ax.annotate("before ChatGPT", (C.SAMPLE_START, 1.0), xycoords=("data", "axes fraction"),
                xytext=(4, -2), textcoords="offset points", va="top", fontsize=7, color=INK2)  # fmt: skip
    ax.annotate("after ChatGPT", (C.CHATGPT, 1.0), xycoords=("data", "axes fraction"),
                xytext=(4, -2), textcoords="offset points", va="top", fontsize=7, color=INK2)  # fmt: skip
    ax.set_ylim(-0.25, 1.0)
    date_axis(ax)
    end_labels(ax, labels, min_gap=0.09)
    ax.set_ylabel("Move per 1 % move of US AI\n(beta, firm average)")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.93), ncols=3, fontsize=7)
    return save(fig, "h2_comovement")


# ── H3: AI news or any US shock? ──────────────────────────────────────────
REG_ROWS = [("x0", "AI-specific, t"), ("x1", "AI-specific, t−1"),
            ("m0", "Market-driven, t"), ("m1", "Market-driven, t−1")]  # fmt: skip


def ai_or_market(long: pd.DataFrame, reg: dict) -> Path:
    """(a) Two-day AI spread on each AI crash day and US market crash day.
    (b) Slopes of the spreads on the AI-specific US return vs the S&P 500."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(FULL_W, 2.9), gridspec_kw={"width_ratios": [1, 1]})
    g = long[long["Portfolio"] == SPREAD_LABEL]
    rng = np.random.default_rng(3)
    named = {
        C.EVENTS["deepseek"].us_day0: "DeepSeek",
        C.EVENTS["liberation"].us_day0: "Liberation Day",
    }
    for i, typ in enumerate(["AI crash", "US market crash"]):
        v = g[g["type"] == typ]
        xs = i + rng.uniform(-0.16, 0.16, len(v))
        a.scatter(xs, 100 * v["car"], s=14, facecolor="white", edgecolor=INK2, lw=0.7, zorder=2)
        m, se = 100 * v["car"].mean(), 100 * v["car"].sem()
        a.hlines(m, i - 0.3, i + 0.3, color=SPREAD, lw=2.0, zorder=3)
        a.vlines(i + 0.34, m - 1.96 * se, m + 1.96 * se, color=SPREAD, lw=1.2)
        a.annotate(f"mean {num(m, 1)} %", (i + 0.36, m), xytext=(3, 0), textcoords="offset points",
                   va="center", fontsize=7)  # fmt: skip
        for x_, (dt, car) in zip(xs, zip(v["date"], v["car"])):
            if dt in named:
                a.annotate(named[dt], (x_, 100 * car), xytext=(-0.24, 100 * car) if i == 0 else (1.3, 100 * car - 1.5), textcoords="data",
                           ha="right" if i == 0 else "left", va="center", fontsize=7, color=INK2,
                           arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.5, "shrinkB": 3})  # fmt: skip
    a.set_xticks([0, 1], ["AI crash\ndays", "US market\ncrash days"])
    a.set_xlim(-0.5, 1.95)
    a.axhline(0, color=AXIS, lw=0.6)
    a.set_ylabel(f"{SPREAD_LABEL},\ntwo-day abnormal return (%)")
    a.set_title("(a) AI crashes hurt, market crashes do not")

    r = reg["SPREAD"]
    parts = [("AI-specific\nmove", "x0", "x1"), ("Whole-market\nmove", "m0", "m1")]
    xs = np.arange(len(parts))
    same = np.array([r[k0]["coef"] for _, k0, _ in parts])
    nxt = np.array([r[k1]["coef"] for _, _, k1 in parts])
    b.bar(xs, same, 0.5, color=SPREAD, label="same day")
    b.bar(xs, nxt, 0.5, bottom=same, color=MARK, label="next day")
    for x, s_, n_ in zip(xs, same, nxt):
        b.annotate(num(s_ + n_, 2), (x, s_ + n_), xytext=(0, 3), textcoords="offset points",
                   ha="center", va="bottom", fontsize=7.5, fontweight="bold")  # fmt: skip
    b.set_xticks(xs, [p[0] for p in parts])
    b.set_xlim(-0.6, 1.6)
    b.set_ylim(0, 0.95)
    b.axhline(0, color=AXIS, lw=0.6)
    b.set_ylabel("Move of the AI spread (%)\nper 1 % US AI move")
    b.set_title("(b) AI news passes on twice as much")
    b.legend(loc="upper right", fontsize=7)
    return save(fig, "h3_ai_or_market")


# ── H4: timing ────────────────────────────────────────────────────────────
def timing(split: pd.DataFrame, two_days: float) -> Path:
    """H4 on a clock: the cumulative reaction of the AI spread to a 1 % AI-specific
    US move, step by step through European opening hours (CET).

    The US day runs from the previous US close (22:00) to 22:00. Europe can
    react overnight (priced at its 9:00 open), during its session (9:00-17:30),
    at the next open, and in the next session. ``two_days`` is the slope two
    days later from the lead-lag regression.
    """
    c = {(r.part.split(" ")[0], r.us_day): r.coef for r in split.itertuples()}
    steps = [c[("Overnight", "t")], c[("Trading", "t")], c[("Overnight", "t−1")],
             c[("Trading", "t−1")], two_days]  # fmt: skip
    cum = np.cumsum(steps)
    # x is hours from midnight of the US day: Europe trades 9-17.5, 33-41.5 and 57-65.5
    ys = [0, cum[0], cum[1], cum[2], cum[3], cum[4]]
    fig, ax = plt.subplots(figsize=(FULL_W, 2.6))
    for d0 in (0, 24, 48):
        ax.axvspan(d0 + 9, d0 + 17.5, color="#ececec", lw=0, zorder=0)
    ax.axvspan(15.5, 22, color=COLORS[C.US_AI], alpha=0.13, lw=0, zorder=0)
    ax.annotate("US\ntrades", (18.75, 0.03), xycoords=("data", "axes fraction"), ha="center",
                va="bottom", fontsize=6.5, color=INK2)  # fmt: skip
    # overnight jumps are flat until the open, the session moves are drawn as ramps
    px = [-6.5, 9, 9, 17.5, 33, 33, 41.5, 65.5]
    py = [0, 0, ys[1], ys[2], ys[2], ys[3], ys[4], ys[5]]
    ax.plot(px, py, color=SPREAD, lw=1.8)
    total = cum[-1]
    notes = [(9, ys[1], f"overnight\n+{num(steps[0], 2)}", (-4, 6), "right"),
             (17.5, ys[2], f"European session\n+{num(steps[1], 2)}", (-4, 4), "right"),
             (33, ys[3], f"next open +{num(steps[2], 2)}", (-4, 4), "right"),
             (41.5, ys[4], f"next session +{num(steps[3], 2)}", (0, 6), "left"),
             (65.5, ys[5], f"two days later\n{'+' if steps[4] >= 0 else ''}{num(steps[4], 2)}",
              (0, -16), "right")]  # fmt: skip
    for x, y, t, off, ha in notes:
        ax.scatter([x], [y], s=16, color=SPREAD, zorder=3)
        ax.annotate(t, (x, y), xytext=off, textcoords="offset points", ha=ha, fontsize=7)
    for d0, name in [(0, "Day of the US move"), (24, "Next day"), (48, "Two days later")]:
        ax.annotate(name, (d0 + 13.25, 1.0), xycoords=("data", "axes fraction"), ha="center",
                    va="top", fontsize=7, color=INK2, xytext=(0, -2), textcoords="offset points")  # fmt: skip
    ax.set_xticks([9, 17.5, 33, 41.5, 57, 65.5],
                  ["9:00", "17:30", "9:00", "17:30", "9:00", "17:30"])  # fmt: skip
    ax.set_xlim(-6.5, 68)
    ax.set_ylim(-0.08, total * 1.25)
    ax.axhline(0, color=AXIS, lw=0.6)
    ax.set_ylabel("Cumulative move of the AI\nspread per 1 % US move (%)")
    ax.set_xlabel("European time (CET); grey: Europe trades, blue: US trades")
    return save(fig, "h4_timing")


# ── Robustness ────────────────────────────────────────────────────────────
def placebo(pl: pd.DataFrame, events: dict[str, tuple[float, str]]) -> Path:
    """Placebo distribution of the spread's CAR with the events marked.

    ``events`` maps a label to (CAR in %, kind). DeepSeek sits alone in the
    left tail; the two tariff events are close together, so their labels go
    either side and the second one lower.
    """
    fig, ax = plt.subplots(figsize=(FULL_W, 2.2))
    sns.histplot(100 * pl["car"], bins=70, ax=ax, color=BAND, edgecolor="white", lw=0.3,
                 alpha=1)  # fmt: skip
    for (label, (v, kind)), (dy, side) in zip(
        events.items(), [(0.95, "right"), (0.95, "right"), (0.75, "right")]
    ):
        ax.axvline(v, color=SPREAD if kind == "AI" else INK2, lw=1.2)
        ax.annotate(f"{label}\n{num(v, 1)}%", (v, dy), xycoords=("data", "axes fraction"),
                    xytext=(4 if side == "left" else -4, 0), textcoords="offset points",
                    ha=side, va="top", fontsize=7.5,
                    bbox={"boxstyle": "square,pad=0.15", "fc": "white", "ec": "none"})  # fmt: skip
    ax.set_xlabel(f"Two-day abnormal return of the AI spread ({SPREAD_LABEL}, %)")
    ax.set_ylabel("Number of days")
    return save(fig, "placebo_distribution")


def forest(
    panels: dict[str, pd.DataFrame], name: str, xlabel: str, ranges=None, width: float = 1.0
) -> Path:
    """Estimates across specifications, one row each, main specification filled.

    ``panels`` maps a title to a frame with Specification, est and se;
    ``ranges`` optionally maps a title to a (low, high) range drawn as an
    extra last row (leave-one-out).
    """
    first = next(iter(panels.values()))
    labels = list(first["Specification"]) + (["Leaving out one firm (range)"] if ranges else [])
    fig, axes = plt.subplots(1, len(panels), figsize=(FULL_W * width, 0.45 + 0.22 * len(labels)),
                             sharey=True, squeeze=False)  # fmt: skip
    for ax, (title, g) in zip(axes[0], panels.items()):
        ys = np.arange(len(g))
        ok = g["est"].notna().to_numpy()
        for row, filled in [(ys == 0, True), (ys > 0, False)]:
            m = ok & row
            point_ranges(ax, ys[m], g["est"][m], g["se"][m], filled=filled, horizontal=True)
        if ranges:
            ax.hlines(len(g), *ranges[title], color=INK2, lw=3.0, capstyle="round")
        ax.axvline(0, color=AXIS, lw=0.6)
        ax.set_yticks(range(len(labels)), labels)
        ax.set_ylim(len(labels) - 0.5, -0.5)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", visible=True)
        ax.set_title(title)
    fig.supxlabel(xlabel, fontsize=8, color=INK2)
    return save(fig, name)
