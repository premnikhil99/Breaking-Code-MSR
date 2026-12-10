#!/usr/bin/env python3
"""RQ2 figure for the final report.

Reads the outputs of analyze_rq2.py (data/rq2/tool_pairs.csv) and the labeled
sheet (data/rq2/switch_candidates_labeling.csv); does not rerun the analysis,
so the labels are never overwritten.
Writes docs/figures/rq2-report.png, rq2-report.pdf (report) and rq2-report-slide.png.
  (a) the 220 tool pairs by category, with coexistence split at 30 days of overlap
  (b) final labels of the 30 uncensored switch candidates by direction
Run from the repository root: python scripts/rq2_report_figure.py
"""
import csv
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
PAIRS = ROOT / "data/rq2/tool_pairs.csv"
LABELS = ROOT / "data/rq2/switch_candidates_labeling.csv"
FIG = ROOT / "docs/figures"
SUSTAINED_DAYS = 30
NAMES = {"speckit": "Spec Kit", "openspec": "OpenSpec", "agent_os": "Agent OS", "conductor": "Conductor",
         "claude_code": "Claude Code", "cursor": "Cursor", "trae": "Trae", "kitty_specs": "Kitty Specs"}
LABEL_ORDER = [("switch", "Switch"), ("not_switch", "Not a switch"), ("unclear", "Unclear")]

# reference palette (dataviz skill), light mode; first three categorical slots
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK_2, GRID = "#191919", "#666666", "#e6e5e1"


def pair_categories():
    rows = list(csv.DictReader(PAIRS.open()))
    co = [float(r["overlap_days"]) for r in rows if r["category"] == "coexist"]
    cat = Counter(r["category"] for r in rows)
    sustained = sum(d >= SUSTAINED_DAYS for d in co)
    out = [
        (f"Coexist, overlap {SUSTAINED_DAYS}+ days", sustained),
        (f"Coexist, overlap under {SUSTAINED_DAYS} days", len(co) - sustained),
        ("Sequential, gap under 30 days", cat["short_gap"]),
        ("Switch candidate, censored", cat["switch_censored"]),
        ("Switch candidate, uncensored", cat["switch_candidate"]),
    ]
    assert sum(v for _, v in out) == len(rows)
    return out, len(rows), len({r["repo_name"] for r in rows})


def label_directions():
    rows = [r for r in csv.DictReader(LABELS.open()) if r["censored"] == "0"]
    per = Counter((r["from_tool"], r["to_tool"]) for r in rows)
    main = [d for d, n in per.most_common() if n >= 2]
    groups = {}
    for r in rows:
        d = (r["from_tool"], r["to_tool"])
        name = f"{NAMES[d[0]]} to {NAMES[d[1]]}" if d in main else f"Other directions ({sum(per[x] == 1 for x in per)})"
        groups.setdefault(name, Counter())[r["final_label"]] += 1
    order = sorted(groups, key=lambda g: (g.startswith("Other"), -sum(groups[g].values()), g))
    return [(g, groups[g]) for g in order], len(rows)


def main():
    plt.rcParams.update({
        "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": INK_2, "xtick.color": INK_2,
        "ytick.color": INK, "axes.titlecolor": INK, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "x", "grid.color": GRID,
        "grid.linewidth": 0.8, "axes.axisbelow": True, "savefig.dpi": 300,
    })
    cats, n_pairs, n_repos = pair_categories()
    dirs, n_cand = label_directions()
    draw(cats, n_pairs, n_repos, dirs, n_cand, (7.2, 2.6), 9, "rq2-report", ("png", "pdf"))
    # slide version: same content, larger text, 16:9 friendly
    draw(cats, n_pairs, n_repos, dirs, n_cand, (13, 4.6), 15, "rq2-report-slide", ("png",))
    print(cats, dirs)


def draw(cats, n_pairs, n_repos, dirs, n_cand, figsize, fs, name, exts):
    small = fs - 1
    fig, (a, b) = plt.subplots(1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1, 1]})

    names = [c for c, _ in cats][::-1]
    vals = [v for _, v in cats][::-1]
    bars = a.barh(names, vals, color=BLUE, height=0.6)
    a.bar_label(bars, padding=3, fontsize=small, color=INK)
    a.set_xlim(0, max(vals) * 1.15)
    a.set_title(f"(a) {n_pairs} tool pairs in {n_repos} multi-tool repositories", fontsize=fs, loc="left")
    a.set_xlabel("Tool pairs", fontsize=small)
    a.tick_params(axis="y", length=0, labelsize=fs)
    a.tick_params(axis="x", labelsize=small)

    y = [g for g, _ in dirs][::-1]
    left = [0] * len(y)
    for (key, label), color in zip(LABEL_ORDER, (BLUE, ORANGE, AQUA)):
        vals = [c[key] for _, c in dirs][::-1]
        segs = b.barh(y, vals, left=left, color=color, height=0.6, label=label,
                      edgecolor="white", linewidth=1)
        b.bar_label(segs, labels=[str(v) if v else "" for v in vals], label_type="center",
                    fontsize=small, color="white" if color == BLUE else INK)
        left = [l + v for l, v in zip(left, vals)]
    b.set_title(f"(b) Final labels of the {n_cand} uncensored candidates", fontsize=fs, loc="left")
    b.set_xlabel("Switch candidates", fontsize=small)
    b.tick_params(axis="y", length=0, labelsize=fs)
    b.tick_params(axis="x", labelsize=small)
    b.legend(fontsize=small, frameon=False, loc="center right")

    fig.tight_layout(w_pad=1.5)
    for ext in exts:
        fig.savefig(FIG / f"{name}.{ext}", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
