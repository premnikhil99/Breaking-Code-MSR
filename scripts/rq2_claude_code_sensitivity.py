#!/usr/bin/env python3
"""RQ2 sensitivity check: drop Claude Code files that are not specs.

Same rule as RQ3 (scripts/rq3_template_convergence.py, NON_SPEC_PATHS):
claude_code files under .claude/commands/, .claude/agents/ or a templates/
folder are instructions for Claude (slash commands, agent definitions,
templates), not specs. Only claude_code rows change.

The repository-tool pairs are rebuilt from the file data the same way
prepare_specmine.py builds all-date pairs (adoption = earliest first commit,
last activity = latest last commit, n_spec_files = file count). Without the
filter the rebuild matches repository_tool_pairs_all_dates.parquet exactly;
the script checks this before applying the filter.

Pairs are then classified with analyze_rq2.classify (30-day gap, 90-day
censoring), and the remaining switch candidates are matched to the labeled
sheet by (repository, from tool, to tool), so no relabeling is needed if no
new candidate appears.

Does not touch the primary outputs. Writes:
  data/rq2/sensitivity_claude_code_cleaned.json
  data/rq2/tool_pairs_claude_code_cleaned.csv
Run from the repository root: python scripts/rq2_claude_code_sensitivity.py
"""
import csv
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_rq2 as rq2  # noqa: E402

ROOT = rq2.ROOT
FILES, PAIRS, OUT = rq2.FILES, rq2.PAIRS, rq2.OUT
LABELS = OUT / "switch_candidates_labeling.csv"
NON_SPEC_PATHS = r"\.claude/(?:commands|agents)/|(?:^|/)templates?/"
NOISE = f"spec_tool = 'claude_code' AND regexp_matches(file_path, '{NON_SPEC_PATHS}')"


def rebuild_pairs(con, where):
    return con.execute(
        f"""
        SELECT repo_name, spec_tool, min(adoption_at) AS adoption_at,
               max(last_activity_at) AS last_activity_at, count(*) AS n_spec_files
        FROM read_parquet('{FILES}') WHERE {where}
        GROUP BY repo_name, spec_tool
        """
    ).df()


def classify_all(pairs):
    by_repo = {}
    for p in pairs.sort_values(["repo_name", "spec_tool"]).itertuples():
        by_repo.setdefault(p.repo_name, []).append(
            dict(tool=p.spec_tool, start=p.adoption_at, end=p.last_activity_at, n_files=p.n_spec_files))
    by_repo = {k: v for k, v in by_repo.items() if len(v) >= 2}
    rows = []
    for repo, tools in by_repo.items():
        for i, a in enumerate(tools):
            for b in tools[i + 1:]:
                rows.append(dict(repo_name=repo, repo_url=f"https://github.com/{repo}", **rq2.classify(a, b)))
    return by_repo, rows


def counts(by_repo, rows):
    cat = Counter(r["category"] for r in rows)
    overlaps = [r["overlap_days"] for r in rows if r["category"] == "coexist"]
    return dict(
        multi_tool_repositories=len(by_repo), tool_pairs=len(rows),
        coexist=cat["coexist"], short_gap=cat["short_gap"],
        switch_candidates_uncensored=cat["switch_candidate"],
        switch_candidates_censored=cat["switch_censored"],
        coexist_overlap_bins=rq2.overlap_bins(overlaps),
    )


def key(r):
    return (r["repo_url"], r["earlier_tool"], r["later_tool"])


def main():
    con = duckdb.connect()
    con.execute("SET TimeZone='UTC'")

    # 1. The rebuild reproduces the primary pairs.
    full = rebuild_pairs(con, "TRUE")
    primary = con.execute(f"SELECT * FROM read_parquet('{PAIRS}')").df()
    merged = full.merge(primary, on=["repo_name", "spec_tool"], how="outer", indicator=True)
    assert (merged["_merge"] == "both").all() and len(merged) == len(primary)
    for c in ("adoption_at", "last_activity_at", "n_spec_files"):
        assert (merged[f"{c}_x"] == merged[f"{c}_y"]).all(), c

    cc_files, cc_noise = con.execute(
        f"SELECT count(*), count(*) FILTER (WHERE {NOISE}) FROM read_parquet('{FILES}') "
        "WHERE spec_tool = 'claude_code'").fetchone()

    # 2. Classify with and without the non-spec Claude Code files.
    base_repos, base_rows = classify_all(full)
    clean = rebuild_pairs(con, f"NOT ({NOISE})")
    clean_repos, clean_rows = classify_all(clean)
    rq2.write_csv("tool_pairs_claude_code_cleaned.csv", clean_rows)

    # 3. Match switch candidates to the labeled sheet.
    sheet = {(r["repo_url"], r["from_tool"], r["to_tool"]): r for r in csv.DictReader(LABELS.open())}
    switch = ("switch_candidate", "switch_censored")
    base_c = {key(r): r for r in base_rows if r["category"] in switch}
    clean_c = {key(r): r for r in clean_rows if r["category"] in switch}
    assert set(base_c) == set(sheet), "primary candidates no longer match the labeling sheet"
    dropped = sorted(sheet[k]["candidate_id"] for k in set(base_c) - set(clean_c))
    new = sorted(f"{k[0]} {k[1]}->{k[2]}" for k in set(clean_c) - set(base_c))
    moved = sorted(sheet[k]["candidate_id"] for k in set(clean_c) & set(base_c)
                   if clean_c[k]["category"] != base_c[k]["category"])
    kept = [sheet[k] for k, r in clean_c.items() if r["category"] == "switch_candidate" and k in sheet]
    final_labels = Counter(r["final_label"] for r in kept)

    summary = dict(
        rule=NON_SPEC_PATHS, input=str(FILES.relative_to(ROOT)),
        claude_code_files=cc_files, claude_code_files_dropped=cc_noise,
        all_pairs=dict(primary=len(full), cleaned=len(clean)),
        claude_code_pairs=dict(primary=int((full.spec_tool == "claude_code").sum()),
                               cleaned=int((clean.spec_tool == "claude_code").sum())),
        primary=counts(base_repos, base_rows), cleaned=counts(clean_repos, clean_rows),
        dropped_candidates=dropped,
        dropped_candidate_labels={c: next(r["final_label"] or "censored" for r in sheet.values()
                                          if r["candidate_id"] == c) for c in dropped},
        new_candidates=new, candidates_changing_category=moved,
        cleaned_final_labels=dict(sorted(final_labels.items())),
        python=sys.version.split()[0], duckdb=duckdb.__version__,
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    (OUT / "sensitivity_claude_code_cleaned.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
