#!/usr/bin/env python3
"""RQ2: coexistence and switching between SDD tools in multi-tool repositories.

Input:  data/processed/repository_tool_pairs_all_dates.parquet (all dates, not
        the analysis window, as the plan's RQ2 counts use all-date pairs)
        data/processed/cleaned_spec_files_all_time.parquet (example file paths)
Output: data/rq2/*.csv, data/rq2/summary.json, docs/figures/rq2-*.png

Rules (from the project plan, Exp 2). For every unordered pair of tools A, B
used in the same repository, each tool has an active interval
[adoption_at, last_activity_at]:
  - coexist: the two intervals overlap.
  - otherwise the earlier tool is the one whose interval ends first. The gap is
    later.adoption_at - earlier.last_activity_at in days.
  - switch candidate: gap >= 30 days.
  - censored: the earlier tool's last activity is within 90 days of the crawl
    end, so we cannot tell whether it was abandoned.
Run from the repository root: python scripts/analyze_rq2.py
"""
import csv
import json
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
PAIRS = ROOT / "data/processed/repository_tool_pairs_all_dates.parquet"
FILES = ROOT / "data/processed/cleaned_spec_files_all_time.parquet"
OUT = ROOT / "data/rq2"
FIG = ROOT / "docs/figures"

CRAWL_END = date(2026, 7, 11)  # inclusive, same as prepare_specmine.py
SWITCH_GAP_DAYS = 30
CENSOR_DAYS = 90
SENSITIVITY_GAPS = [1, 7, 14, 30, 60, 90, 180]
EXAMPLE_PATHS = 3
CATEGORIES = ["coexist", "short_gap", "switch_censored", "switch_candidate"]


def write_csv(name, rows, fields=None):
    with (OUT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields or list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def days(delta):
    return delta.total_seconds() / 86400


def iso(ts):
    return ts.astimezone(timezone.utc).isoformat()


def load_pairs(con):
    rows = con.execute(
        f"""
        SELECT repo_name, spec_tool, adoption_at, last_activity_at, n_spec_files
        FROM read_parquet('{PAIRS}')
        WHERE repo_name IN (
            SELECT repo_name FROM read_parquet('{PAIRS}')
            GROUP BY repo_name HAVING count(*) >= 2)
        ORDER BY repo_name, spec_tool
        """
    ).fetchall()
    by_repo = {}
    for repo, tool, start, end, n in rows:
        by_repo.setdefault(repo, []).append(dict(tool=tool, start=start, end=end, n_files=n))
    return by_repo


def classify(a, b):
    """Return one row for the unordered tool pair (a, b); a.tool < b.tool."""
    # Two pairs in the full data have adoption after last activity (file-level
    # reversed dates). Use the interval's true bounds for the overlap test.
    a_lo, a_hi = min(a["start"], a["end"]), max(a["start"], a["end"])
    b_lo, b_hi = min(b["start"], b["end"]), max(b["start"], b["end"])
    row = dict(
        tool_a=a["tool"], tool_b=b["tool"],
        a_adoption_at=iso(a["start"]), a_last_activity_at=iso(a["end"]), a_spec_files=a["n_files"],
        b_adoption_at=iso(b["start"]), b_last_activity_at=iso(b["end"]), b_spec_files=b["n_files"],
        reversed_interval=int(a["start"] > a["end"] or b["start"] > b["end"]),
    )
    if max(a_lo, b_lo) <= min(a_hi, b_hi):
        row.update(category="coexist", overlap_days=round(days(min(a_hi, b_hi) - max(a_lo, b_lo)), 2),
                   earlier_tool="", later_tool="", gap_days="", earlier_days_before_crawl_end="")
        return row
    first, second, f_hi, s_lo = (a, b, a_hi, b_lo) if a_hi < b_lo else (b, a, b_hi, a_lo)
    gap = days(s_lo - f_hi)
    to_end = (CRAWL_END - f_hi.astimezone(timezone.utc).date()).days
    if gap < SWITCH_GAP_DAYS:
        category = "short_gap"
    elif to_end <= CENSOR_DAYS:
        category = "switch_censored"
    else:
        category = "switch_candidate"
    row.update(category=category, overlap_days="", earlier_tool=first["tool"], later_tool=second["tool"],
               gap_days=round(gap, 2), earlier_days_before_crawl_end=to_end)
    return row


def example_paths(con, wanted):
    """Up to EXAMPLE_PATHS file paths per (repo, tool), for the labeling sheet."""
    con.execute("CREATE TEMP TABLE wanted(repo_name VARCHAR, spec_tool VARCHAR)")
    con.executemany("INSERT INTO wanted VALUES (?, ?)", sorted(wanted))
    rows = con.execute(
        f"""
        SELECT repo_name, spec_tool, string_agg(file_path, ' ; ' ORDER BY file_path) FROM (
            SELECT f.repo_name, f.spec_tool, f.file_path,
                   row_number() OVER (PARTITION BY f.repo_name, f.spec_tool ORDER BY f.adoption_at, f.file_path) rn
            FROM read_parquet('{FILES}') f JOIN wanted USING (repo_name, spec_tool))
        WHERE rn <= {EXAMPLE_PATHS}
        GROUP BY ALL
        """
    ).fetchall()
    return {(r, t): p for r, t, p in rows}


OVERLAP_BINS = [("0 d", 0, 0), ("< 1 d", 0, 1), ("1-29 d", 1, 30), ("30+ d", 30, float("inf"))]


def overlap_bins(overlaps):
    out = {}
    for name, lo, hi in OVERLAP_BINS:
        out[name] = sum(v == 0 for v in overlaps) if hi == 0 else sum(lo < v < hi if lo == 0 else lo <= v < hi for v in overlaps)
    assert sum(out.values()) == len(overlaps)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("SET TimeZone='UTC'")

    all_pairs, all_repos = con.execute(
        f"SELECT count(*), count(DISTINCT repo_name) FROM read_parquet('{PAIRS}')").fetchone()
    by_repo = load_pairs(con)
    tools_per_repo = Counter(len(v) for v in by_repo.values())

    rows = []
    for repo, tools in by_repo.items():
        for i, a in enumerate(tools):
            for b in tools[i + 1:]:
                rows.append(dict(repo_name=repo, repo_url=f"https://github.com/{repo}", **classify(a, b)))
    write_csv("tool_pairs.csv", rows)
    cat = Counter(r["category"] for r in rows)

    # Combination summary: which tools appear together and how they relate.
    combos = Counter((r["tool_a"], r["tool_b"], r["category"]) for r in rows)
    combo_rows = []
    for ta, tb in sorted({(r["tool_a"], r["tool_b"]) for r in rows}):
        counts = {c: combos[ta, tb, c] for c in CATEGORIES}
        combo_rows.append(dict(tool_a=ta, tool_b=tb, repositories=sum(counts.values()), **counts))
    combo_rows.sort(key=lambda r: (-r["repositories"], r["tool_a"], r["tool_b"]))
    write_csv("combination_summary.csv", combo_rows)

    # Direction of switch candidates (earlier tool -> later tool).
    switches = [r for r in rows if r["category"] in ("switch_candidate", "switch_censored")]
    direction = Counter((r["earlier_tool"], r["later_tool"], r["category"]) for r in switches)
    dir_rows = []
    for e, l in sorted({(r["earlier_tool"], r["later_tool"]) for r in switches}):
        u, c = direction[e, l, "switch_candidate"], direction[e, l, "switch_censored"]
        dir_rows.append(dict(from_tool=e, to_tool=l, uncensored=u, censored=c, total=u + c))
    dir_rows.sort(key=lambda r: (-r["total"], r["from_tool"], r["to_tool"]))
    write_csv("switch_directions.csv", dir_rows)

    # Sensitivity of the switch count to the gap threshold.
    sequential = [r for r in rows if r["category"] != "coexist"]
    sens = []
    for g in SENSITIVITY_GAPS:
        hit = [r for r in sequential if r["gap_days"] >= g]
        cens = sum(r["earlier_days_before_crawl_end"] <= CENSOR_DAYS for r in hit)
        sens.append(dict(min_gap_days=g, candidates=len(hit), censored=cens, uncensored=len(hit) - cens))
    write_csv("gap_threshold_sensitivity.csv", sens)

    # Labeling sheet: every candidate, censored ones marked; raters fill the
    # last columns independently (see docs/rq2-labeling-guide.md).
    paths = example_paths(con, {(r["repo_name"], t) for r in switches for t in (r["earlier_tool"], r["later_tool"])})
    sheet = []
    for i, r in enumerate(sorted(switches, key=lambda r: (r["category"] != "switch_candidate", r["repo_name"]))):
        e_is_a = r["earlier_tool"] == r["tool_a"]
        sheet.append(dict(
            candidate_id=f"S{i + 1:02d}", repo_url=r["repo_url"], censored=int(r["category"] == "switch_censored"),
            from_tool=r["earlier_tool"], from_adoption_at=r["a_adoption_at" if e_is_a else "b_adoption_at"],
            from_last_activity_at=r["a_last_activity_at" if e_is_a else "b_last_activity_at"],
            to_tool=r["later_tool"], to_adoption_at=r["b_adoption_at" if e_is_a else "a_adoption_at"],
            gap_days=r["gap_days"],
            from_example_paths=paths.get((r["repo_name"], r["earlier_tool"]), ""),
            to_example_paths=paths.get((r["repo_name"], r["later_tool"]), ""),
            rater1_label="", rater1_evidence="", rater2_label="", rater2_evidence="", final_label="",
        ))
    # Keep labels already entered: rerunning must not wipe the raters' work.
    label_cols = ["rater1_label", "rater1_evidence", "rater2_label", "rater2_evidence", "final_label"]
    old_sheet = OUT / "switch_candidates_labeling.csv"
    if old_sheet.exists():
        done = {(r["repo_url"], r["from_tool"], r["to_tool"]): r for r in csv.DictReader(old_sheet.open())}
        for row in sheet:
            prev = done.get((row["repo_url"], row["from_tool"], row["to_tool"]))
            if prev:
                row.update({c: prev[c] for c in label_cols})
    write_csv("switch_candidates_labeling.csv", sheet)

    # Pairs active near the crawl end (plan risk 2), over all-date pairs.
    near_end = con.execute(
        f"SELECT count(*) FILTER (WHERE date_diff('day', CAST(last_activity_at AS DATE), DATE '{CRAWL_END}') <= {CENSOR_DAYS}) "
        f"FROM read_parquet('{PAIRS}')").fetchone()[0]

    overlaps = sorted(r["overlap_days"] for r in rows if r["category"] == "coexist")
    summary = dict(
        input=str(PAIRS.relative_to(ROOT)),
        crawl_end=CRAWL_END.isoformat(), switch_gap_days=SWITCH_GAP_DAYS, censor_days=CENSOR_DAYS,
        all_pairs=all_pairs, all_repositories=all_repos,
        multi_tool_repositories=len(by_repo),
        repositories_by_tool_count={str(k): v for k, v in sorted(tools_per_repo.items())},
        tool_pairs=len(rows),
        coexist=cat["coexist"], non_overlapping=len(sequential), short_gap=cat["short_gap"],
        switch_candidates_total=len(switches),
        switch_candidates_censored=cat["switch_censored"],
        switch_candidates_uncensored=cat["switch_candidate"],
        switch_candidates_gap_ge_90d=sum(r["gap_days"] >= 90 for r in switches),
        coexist_overlap_days_median=overlaps[len(overlaps) // 2] if overlaps else None,
        # Descriptive split of "coexist": zero-length overlap means the intervals
        # only touch at one instant (often both tools added in the same commit).
        coexist_overlap_bins=overlap_bins(overlaps),
        coexist_same_adoption_timestamp=sum(
            r["category"] == "coexist" and r["a_adoption_at"] == r["b_adoption_at"] for r in rows),
        pairs_with_reversed_interval=sum(r["reversed_interval"] for r in rows),
        all_pairs_active_within_censor_days_of_crawl_end=near_end,
        all_pairs_active_within_censor_days_share=round(near_end / all_pairs, 4),
        python=sys.version.split()[0], duckdb=duckdb.__version__, matplotlib=matplotlib.__version__,
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    # Checks: every multi-tool repo contributes C(k, 2) pairs; categories add up.
    assert len(rows) == sum(v * k * (k - 1) // 2 for k, v in tools_per_repo.items())
    assert sum(cat.values()) == len(rows) == cat["coexist"] + len(sequential)
    assert len(sheet) == len(switches) and all(r["gap_days"] >= SWITCH_GAP_DAYS for r in switches)

    plot(combo_rows, sens, summary["coexist_overlap_bins"])
    print(json.dumps(summary, indent=2))


def plot(combo_rows, sens, bins):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    colors = {"coexist": "#2563eb", "short_gap": "#94a3b8", "switch_censored": "#f59e0b", "switch_candidate": "#dc2626"}
    labels = {"coexist": "Coexist (overlap)", "short_gap": "Sequential, gap < 30 d",
              "switch_censored": "Switch, censored", "switch_candidate": "Switch candidate"}
    top = [r for r in combo_rows if r["repositories"] >= 3][:10][::-1]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), gridspec_kw={"width_ratios": [1.5, 1, 0.8]})
    ax = axes[0]
    y = [f"{r['tool_a']} + {r['tool_b']}" for r in top]
    left = [0] * len(top)
    for c in CATEGORIES:
        vals = [r[c] for r in top]
        ax.barh(y, vals, left=left, color=colors[c], label=labels[c])
        left = [a + b for a, b in zip(left, vals)]
    ax.set(title="Tool combinations in multi-tool repositories (3+ repos)", xlabel="Repositories")
    ax.legend(fontsize=8, loc="lower right")
    ax = axes[1]
    x = [s["min_gap_days"] for s in sens]
    ax.plot(x, [s["candidates"] for s in sens], marker="o", color="#64748b", label="All candidates")
    ax.plot(x, [s["uncensored"] for s in sens], marker="o", color="#dc2626", label="Uncensored")
    ax.axvline(SWITCH_GAP_DAYS, ls="--", color="#94a3b8", lw=1)
    ax.set(title="Switch candidates by minimum gap", xlabel="Minimum gap (days, log scale)", ylabel="Tool pairs",
           xscale="log")
    ax.set_xticks(x, [str(v) for v in x])
    ax.legend(fontsize=8)
    ax = axes[2]
    bars = ax.bar(list(bins), list(bins.values()), color=colors["coexist"])
    ax.bar_label(bars, fontsize=9)
    ax.set(title="Coexisting pairs by overlap length", xlabel="Overlap of active periods", ylabel="Tool pairs")
    fig.tight_layout()
    fig.savefig(FIG / "rq2-coexistence-and-switching.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    # Slide version: two panels, larger text, 16:9 friendly.
    plt.rcParams.update({"font.size": 14})
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.6, 1]})
    ax = axes[0]
    top5 = top[-5:]
    y = [f"{r['tool_a']} + {r['tool_b']}" for r in top5]
    left = [0] * len(top5)
    for c in CATEGORIES:
        vals = [r[c] for r in top5]
        ax.barh(y, vals, left=left, color=colors[c], label=labels[c])
        left = [a + b for a, b in zip(left, vals)]
    ax.set(title="Top 5 tool combinations", xlabel="Repositories")
    ax.legend(fontsize=11, loc="lower right")
    ax = axes[1]
    bars = ax.bar(list(bins), list(bins.values()), color=colors["coexist"])
    ax.bar_label(bars, fontsize=13)
    ax.set(title="Overlap of the 108 coexisting pairs", ylabel="Tool pairs")
    fig.tight_layout()
    fig.savefig(FIG / "rq2-slide.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
