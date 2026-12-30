"""Runs the whole project: load -> clean (SQL) -> check -> answer (SQL) -> intervals and charts (Python).

    python python/run.py data/GSS2018.dta data/GSS2022.dta
"""
import csv
import math
import sys
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ["year", "id", "usedup", "suphelp", "vstrat", "vpsu", "wtssnrps"]
LEVELS = {1: "Very true", 2: "Somewhat true", 3: "Not too true", 4: "Not at all true"}
INK, MUTED, GRID, MARK, PAPER = "#3b1d1a", "#7a5a52", "#eadfd8", "#8c3b3f", "#fffdfb"


def load(path, columns=COLUMNS):
    """Read a GSS Stata file as text, keeping the letter codes for missing answers."""
    with pd.read_stata(path, iterator=True, convert_categoricals=False, convert_missing=True) as reader:
        names = {name.lower(): name for name in reader.variable_labels()}
        frame = reader.read(columns=[names[c] for c in columns])
    frame.columns = columns
    return frame.astype(str).replace(r"\.0$", "", regex=True)


def standard_error(sample, scores):
    """Taylor-linearised standard error for a stratified, clustered survey."""
    totals = scores.groupby([sample.stratum, sample.cluster_id]).sum()
    variance = 0.0
    for _, clusters in totals.groupby(level=0):
        n = len(clusters)
        if n > 1:
            variance += ((clusters - clusters.mean()) ** 2).sum() * n / (n - 1)
        else:  # a stratum with one cluster is centred on the overall mean
            variance += (clusters.iloc[0] - totals.mean()) ** 2
    return math.sqrt(variance)


def share(sample, group):
    weight = sample.weight * group
    p = (weight * sample.exhausted).sum() / weight.sum()
    return p, weight * (sample.exhausted - p) / weight.sum()


def interval(value, error):
    return tuple(round(100 * x, 1) for x in (value, value - 1.96 * error, value + 1.96 * error))


def analyse(sample):
    rows = []
    for level, label in LEVELS.items():
        group = sample.suphelp == level
        p, scores = share(sample, group)
        rows.append(("level", label, int(group.sum()), *interval(p, standard_error(sample, scores))))
    kept = {}
    for name in ("helpful", "not helpful"):
        group = sample.supervisor == name
        kept[name] = share(sample, group)
        rows.append(("group", name, int(group.sum()), *interval(kept[name][0], standard_error(sample, kept[name][1]))))
    (low, low_scores), (high, high_scores) = kept["helpful"], kept["not helpful"]
    rows.append(("difference", "not helpful minus helpful", len(sample),
                 *interval(high - low, standard_error(sample, high_scores - low_scores))))
    return rows


def style(ax):
    ax.set_facecolor(PAPER)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, colors=MUTED, labelsize=11)


def chart_levels(results):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.9), sharey=True, facecolor=PAPER)
    for ax, (year, rows) in zip(axes, results.items()):
        levels = [r for r in rows if r[0] == "level"]
        for y, (_, label, n, pct, low, high) in enumerate(levels):
            ax.plot([low, high], [y, y], color=MARK, lw=2, alpha=.45, solid_capstyle="round")
            ax.plot(pct, y, "o", ms=10, color=MARK, mec=PAPER, mew=2)
            ax.text(pct, y - .22, f"{pct:.0f}%", ha="center", va="bottom", color=INK, fontsize=12, weight="bold")
            ax.text(98, y, f"n = {n:,}", ha="right", va="center", color=MUTED, fontsize=10)
        style(ax)
        ax.set_xlim(0, 100), ax.set_ylim(3.5, -.6)
        ax.set_xticks([0, 25, 50, 75], ["0", "25", "50", "75%"])
        ax.set_yticks(range(4), LEVELS.values())
        ax.grid(axis="x", color=GRID, lw=1), ax.set_axisbelow(True)
        ax.set_title(str(year), loc="left", color=INK, fontsize=13, weight="bold")
    axes[0].tick_params(axis="y", labelsize=12, labelcolor=INK)
    fig.text(.015, .945, "Workers with a less helpful supervisor report more exhaustion", color=INK, fontsize=16, weight="bold")
    fig.text(.015, .885, "“My supervisor is helpful to me in getting the job done”, and share who felt used up often or very often",
             color=MUTED, fontsize=11)
    fig.text(.015, .025, "Lines are 95% confidence intervals. Weighted. An association, not proof of cause. Source: General Social Survey (NORC).",
             color=MUTED, fontsize=9.5)
    fig.subplots_adjust(left=.15, right=.985, top=.78, bottom=.14, wspace=.08)
    fig.savefig(ROOT / "charts" / "exhaustion_by_supervisor.png", dpi=180)
    plt.close(fig)


def main(paths):
    raw_gss = pd.concat([load(p) for p in paths], ignore_index=True)
    db = duckdb.connect()
    db.register("raw_gss", raw_gss)
    db.execute((ROOT / "sql/01_clean.sql").read_text())

    for name, problems in db.execute((ROOT / "sql/02_checks.sql").read_text()).fetchall():
        print(f"check: {name}: {problems}")
        if problems:
            sys.exit("A data check failed. Nothing was written.")

    log = db.execute("SELECT year, row_status, COUNT(*) FROM labelled GROUP BY ALL ORDER BY ALL").fetchall()
    workers = db.execute("SELECT * FROM workers ORDER BY year, respondent_id").df()
    results = {int(year): analyse(sample) for year, sample in workers.groupby("year")}

    # The same percentages, reached by two routes: SQL and Python must agree.
    for year, supervisor, people, pct in db.execute((ROOT / "sql/03_answer.sql").read_text()).fetchall():
        match = next(r for r in results[year] if r[0] == "group" and r[1] == supervisor)
        assert people == match[2] and abs(pct - match[3]) < 0.06, (year, supervisor, pct, match)
        print(f"{year} | {supervisor:<11} | n={people:<5} | {pct}% | SQL and Python agree")

    with open(ROOT / "data/cleaning_log.csv", "w", newline="") as f:
        csv.writer(f).writerows([("year", "row_status", "rows"), *log])
    with open(ROOT / "data/results.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(("year", "kind", "label", "people", "percent", "ci_low", "ci_high"))
        out.writerows((year, *row) for year, rows in results.items() for row in rows)
    chart_levels(results)


if __name__ == "__main__":
    main(sys.argv[1:])
