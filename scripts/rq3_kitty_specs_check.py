#!/usr/bin/env python3
"""RQ3 check: why Kitty Specs moves away from Spec Kit from April 2026.

Kitty Specs (the Spec Kitty tool) matches Spec Kit's profile almost exactly
until Mar 2026 (cosine 0.97-0.99) and then drops to about 0.83. That is the
largest per-pair trend in RQ3 (Spec Kit-Kitty Specs, -0.032/month).

Spec Kitty's spec template kept the affected sections ("User Story 1..n",
"(mandatory)" labels, Edge Cases) throughout the window. What changed is the
`specify` prompt: up to 2.1.3 it told the agent to write the spec "using the
template structure" of spec-template.md; from 3.0.0 (2026-03-30) it says "Do NOT
try to read a template file" (data/rq3/template_changes.csv). From April 2026
new specs also appear in folders named with a mission ID
(kitty-specs/<slug>-01KS8J32/) instead of numbered folders (kitty-specs/055-<slug>/).

This script splits Kitty Specs' new specs by folder format and month, reports
the markers that moved, how concentrated the specs are in a few repositories,
and the cosine of each part with Spec Kit's profile in the same months.

Input:  data/processed/cleaned_spec_files_all_time.parquet
Output: data/rq3/kitty_specs_check.csv (month x folder format) and
        data/rq3/kitty_specs_check_summary.csv (Apr-Jun 2026, by folder format)
Run from the repository root: python scripts/rq3_kitty_specs_check.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rq3_template_convergence import MARKERS, OUT, cosine, load_specs, window_specs  # noqa: E402

MISSION_ID = r"-01[0-9A-HJKMNP-TV-Z]{6,}/"        # ULID-style suffix on the mission folder
SHOW = ["has_user_story", "has_mandatory_marker", "has_edge_cases",
        "has_user_scenarios", "has_requirements", "has_success_criteria"]
LATE = (pd.Period("2026-04", "M"), pd.Period("2026-06", "M"))


def part_row(g, sk, label):
    """Counts, marker shares, repository concentration and cosine with Spec Kit."""
    sk_prof = sk[MARKERS].mean().to_numpy()
    top = g.repo_name.value_counts(normalize=True)
    return dict(**label, n_specs=len(g), repositories=int(g.repo_name.nunique()),
                largest_repo_share=float(top.iloc[0]), top3_repo_share=float(top.head(3).sum()),
                **{m: float(g[m].mean()) for m in SHOW},
                cosine_with_speckit=cosine(g[MARKERS].mean().to_numpy(), sk_prof))


def main():
    sf, _ = load_specs()
    specs = window_specs(sf)
    k = specs[specs.spec_tool == "kitty_specs"].copy()
    k["folder"] = np.where(k.file_path.str.contains(MISSION_ID, regex=True), "mission_id", "numbered")
    sk = specs[specs.spec_tool == "speckit"]

    rows = []
    for m, gm in k.groupby("month"):
        rows.append(part_row(gm, sk[sk.month == m], dict(month=str(m), folder="all")))
        for fmt, g in gm.groupby("folder"):
            rows.append(part_row(g, sk[sk.month == m], dict(month=str(m), folder=fmt)))
    by_month = pd.DataFrame(rows)
    by_month.round(4).to_csv(OUT / "kitty_specs_check.csv", index=False)

    late = k[(k.month >= LATE[0]) & (k.month <= LATE[1])]
    sk_late = sk[(sk.month >= LATE[0]) & (sk.month <= LATE[1])]
    early = k[k.month < pd.Period("2026-03", "M")]
    sk_early = sk[sk.month < pd.Period("2026-03", "M")]
    summ = [part_row(early, sk_early, dict(period="2025-11 to 2026-02", folder="all"))]
    summ += [part_row(late, sk_late, dict(period="2026-04 to 2026-06", folder="all"))]
    summ += [part_row(g, sk_late, dict(period="2026-04 to 2026-06", folder=fmt))
             for fmt, g in late.groupby("folder")]
    summ = pd.DataFrame(summ)
    summ.round(4).to_csv(OUT / "kitty_specs_check_summary.csv", index=False)

    pd.set_option("display.width", 200)
    print(by_month[by_month.folder == "all"].drop(columns="folder").round(2).to_string(index=False))
    print()
    print(summ.round(2).to_string(index=False))
    print("outputs written to", OUT.relative_to(OUT.parents[1]))


if __name__ == "__main__":
    main()
