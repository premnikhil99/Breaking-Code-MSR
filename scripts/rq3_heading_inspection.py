#!/usr/bin/env python3
"""RQ3: raw-spec heading inspection (validation of the section markers).

Reads the headings of 20 random new specs per eligible tool and compares each
SpecMine marker with a simple keyword check on the headings / body text. The
automatic agreement is only a helper: a person reads the generated
data/rq3/heading_inspection.md and confirms (or corrects) the notes in docs/rq3.md.

Input:  data/processed/cleaned_spec_files_all_time.parquet (markers, sampling pool)
        specmine.zip at the repository root (full Zenodo release; raw Markdown in
        specmine-zenodo/specs.jsonl.gz). Not in Git because it is ~5 GB.
        data/rq3/heading_sample.csv: the 120 sampled specs. If it is missing, a
        new sample is drawn (seed 520) and saved, so the reviewed sample stays fixed.
Output: data/rq3/heading_inspection.{csv,md}, data/rq3/heading_agreement*.csv

Run from the repository root: python scripts/rq3_heading_inspection.py
"""
import gzip
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rq3_template_convergence import MARKERS, OUT, PLAN_TOOLS, ROOT, load_specs, window_specs  # noqa: E402

N_PER_TOOL = 20
SEED = 520
SAMPLE = OUT / "heading_sample.csv"
ZIP = ROOT / "specmine.zip"
MEMBER = "specmine-zenodo/specs.jsonl.gz"

# keyword checks: (where to look, regex). Headings = Markdown lines starting with '#'.
CHECKS = {
    "has_overview":            ("headings", r"overview|summary"),
    "has_purpose":             ("headings", r"purpose"),
    "has_requirements":        ("headings", r"requirement"),
    "has_acceptance_criteria": ("headings", r"acceptance"),
    "has_user_story":          ("headings", r"user stor"),
    "has_user_scenarios":      ("headings", r"user scenario"),
    "has_success_criteria":    ("headings", r"success (criteria|metric)"),
    "has_edge_cases":          ("headings", r"edge case"),
    "has_non_goals":           ("headings", r"non[- ]?goal"),
    "has_out_of_scope":        ("headings", r"out of scope"),
    "has_open_questions":      ("headings", r"open question"),
    "has_dependencies":        ("headings", r"dependenc"),
    "has_ears":                ("body", r"\bshall\b"),
    "has_gherkin":             ("body", r"^\s*(?:[-*]\s*)?(?:\*\*)?(?:given|when|then)\b"),
    "has_mandatory_marker":    ("body", r"\(mandatory\)"),
}


def draw_sample(pool):
    rng = np.random.default_rng(SEED)
    pool = pool.sort_values("file_url_sha16")          # order-independent draw
    parts = [g.sample(min(N_PER_TOOL, len(g)), random_state=int(rng.integers(1e9)))
             for _, g in pool.groupby("spec_tool")]
    return pd.concat(parts)[["spec_tool", "repo_name", "file_url_sha16"]]


def main():
    if not ZIP.exists():
        sys.exit(f"{ZIP.name} not found at the repository root; download the Zenodo release (see docs/rq3.md).")
    sf, _ = load_specs()
    pool = window_specs(sf)
    pool = pool[pool.spec_tool.isin(PLAN_TOOLS)]

    if SAMPLE.exists():
        ids = pd.read_csv(SAMPLE)
        print(f"using the fixed sample in {SAMPLE.relative_to(ROOT)} ({len(ids)} specs)")
    else:
        ids = draw_sample(pool)
        ids.to_csv(SAMPLE, index=False)
        print(f"drew a new sample of {len(ids)} specs -> {SAMPLE.relative_to(ROOT)}")
    sample = ids[["file_url_sha16"]].merge(pool, on="file_url_sha16", how="left", validate="1:1")
    assert sample.spec_tool.notna().all(), "sampled spec missing from the cleaned data"

    wanted = set(sample.file_url_sha16)
    print(f"reading raw text for {len(wanted)} specs from {ZIP.name} ...")
    content = {}
    with zipfile.ZipFile(ZIP) as z, z.open(MEMBER) as raw, gzip.open(raw, "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["file_url_sha16"] in wanted:
                content[r["file_url_sha16"]] = r.get("content") or ""
                if len(content) == len(wanted):
                    break
    print(f"found raw text for {len(content)} / {len(wanted)}")

    rows, md = [], ["# RQ3 heading inspection (20 random specs per tool)\n",
                    "Each entry: tool, repo, path, headings (up to 12), and markers where the SpecMine flag and the keyword check disagree.\n"]
    for tool in PLAN_TOOLS:
        md.append(f"\n## {tool}\n")
        for _, s in sample[sample.spec_tool == tool].iterrows():
            text = content.get(s.file_url_sha16, "")
            heads = [h.strip() for h in re.findall(r"^#{1,4} .+$", text, re.M)]
            htxt, btxt = "\n".join(heads).lower(), text.lower()
            row = {"spec_tool": tool, "repo_name": s.repo_name, "file_url_sha16": s.file_url_sha16,
                   "month": str(s.month), "n_headings": len(heads), "headings": " | ".join(heads[:20])}
            disagree = []
            for m, (where, pat) in CHECKS.items():
                kw = bool(re.search(pat, htxt if where == "headings" else btxt, re.M))
                row[m] = int(s[m]); row[f"kw_{m}"] = int(kw)
                if kw != bool(s[m]):
                    disagree.append(f"{m.replace('has_', '')} (flag={int(s[m])}, keyword={int(kw)})")
            rows.append(row)
            md.append(f"- **{s.repo_name}** ({row['month']}, {len(heads)} headings)  \n"
                      f"  headings: {' · '.join(heads[:12]) or '(none)'}  \n"
                      f"  disagreements: {', '.join(disagree) or 'none'}")
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "heading_inspection.csv", index=False)

    agree = pd.DataFrame([{"marker": m, "where_checked": CHECKS[m][0],
                           "agreement": (df[m] == df[f"kw_{m}"]).mean(),
                           "flag_1_keyword_0": int(((df[m] == 1) & (df[f"kw_{m}"] == 0)).sum()),
                           "flag_0_keyword_1": int(((df[m] == 0) & (df[f"kw_{m}"] == 1)).sum()),
                           "flag_share": df[m].mean()} for m in MARKERS])
    agree.round(3).to_csv(OUT / "heading_agreement.csv", index=False)
    by_tool = df.assign(n_disagree=sum((df[m] != df[f"kw_{m}"]).astype(int) for m in MARKERS)) \
                .groupby("spec_tool").agg(specs=("n_disagree", "size"), mean_headings=("n_headings", "mean"),
                                          specs_with_no_disagreement=("n_disagree", lambda s: int((s == 0).sum())))
    by_tool.round(1).to_csv(OUT / "heading_agreement_by_tool.csv")
    (OUT / "heading_inspection.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(agree.round(3).to_string(index=False))
    print(by_tool.round(1).to_string())


if __name__ == "__main__":
    main()
