#!/usr/bin/env python3
"""RQ2: inter-rater agreement on the switch candidate labels.

Reads data/rq2/switch_candidates_labeling.csv (or a path given as the first
argument) after both raters have filled rater1_label and rater2_label
independently. Only uncensored candidates are scored, as in the plan.
Labels: switch, not_switch, unclear (see docs/rq2-labeling-guide.md).
Writes data/rq2/kappa.json and prints the confusion table.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ["switch", "not_switch", "unclear"]


def cohen_kappa(pairs):
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    r1, r2 = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    expected = sum(r1[k] * r2[k] for k in LABELS) / (n * n)
    kappa = 1.0 if expected == 1 else (observed - expected) / (1 - expected)
    return observed, expected, kappa


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/rq2/switch_candidates_labeling.csv"
    rows = [r for r in csv.DictReader(path.open()) if r["censored"] == "0"]
    pairs, missing = [], []
    for r in rows:
        a, b = r["rater1_label"].strip().lower(), r["rater2_label"].strip().lower()
        if not a or not b:
            missing.append(r["candidate_id"])
            continue
        bad = {a, b} - set(LABELS)
        if bad:
            sys.exit(f"{r['candidate_id']}: unknown label(s) {sorted(bad)}; use one of {LABELS}")
        pairs.append((a, b))
    if missing:
        print(f"Not labeled by both raters yet: {len(missing)} of {len(rows)} ({', '.join(missing)})")
    if not pairs:
        sys.exit("No candidate has two labels yet.")
    observed, expected, kappa = cohen_kappa(pairs)
    table = Counter(pairs)
    print("rater1 \\ rater2".ljust(16) + "".join(k.rjust(12) for k in LABELS))
    for a in LABELS:
        print(a.ljust(16) + "".join(str(table[a, b]).rjust(12) for b in LABELS))
    result = dict(labeled_by_both=len(pairs), uncensored_candidates=len(rows),
                  percent_agreement=round(observed, 4), expected_agreement=round(expected, 4),
                  cohen_kappa=round(kappa, 4),
                  confusion={f"{a}|{b}": table[a, b] for a in LABELS for b in LABELS})
    print(json.dumps(result, indent=2))
    if path.resolve().parent == (ROOT / "data/rq2").resolve():
        (ROOT / "data/rq2/kappa.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
