# RQ2: coexistence and switching

RQ2 asks whether repositories that use more than one SDD tool run them in
parallel or replace one with another.

## Run

```bash
python -m pip install -r requirements-rq2.txt
python scripts/analyze_rq2.py
python scripts/rq2_kappa.py   # after both raters fill the labeling sheet
```

`analyze_rq2.py` reads only `data/processed/repository_tool_pairs_all_dates.parquet`
(and `cleaned_spec_files_all_time.parquet` for example paths), so it needs no
network access.

## Rules (plan, Exp 2)

For each unordered pair of tools in one repository, each tool's active period
is `[adoption_at, last_activity_at]` of its repository-tool pair.

| Category | Rule |
| --- | --- |
| `coexist` | The two active periods overlap. |
| `short_gap` | No overlap, later tool adopted less than 30 days after the earlier tool's last activity. |
| `switch_candidate` | No overlap, gap of 30 days or more. |
| `switch_censored` | Switch candidate whose earlier tool was active within 90 days of the crawl end (2026-07-11). |

## Results (full release, all dates)

| Measure | Value |
| --- | --- |
| Repositories with 2 or more tools | 203 of 22,393 (196 with 2, 6 with 3, 1 with 4) |
| Tool pairs | 220 (29 distinct tool combinations) |
| Coexist | 108 |
| Short gap | 77 |
| Switch candidates (30+ days) | 35: 30 uncensored, 5 censored; 13 with a gap of 90+ days |
| Most common combination | openspec + speckit, 93 repositories (37 coexist, 40 short gap, 16 switch candidates) |
| Most common direction | speckit to openspec, 16 of 35 candidates |

These match the plan's feasibility counts (203, 220, 108, 35, 13, 5).

Coexistence is mostly short. Of the 108 overlapping pairs, 57 overlap for
0 days (the periods only touch at one instant) and 35 have the same adoption
timestamp, which usually means both tools were added in one commit. Only 19
overlap for 30 days or more.

The switch count depends on the gap threshold
(`gap_threshold_sensitivity.csv`): 69 uncensored candidates at 1 day, 30 at
30 days, 13 at 90 days.

Figures: `docs/figures/rq2-coexistence-and-switching.png` (full) and
`docs/figures/rq2-slide.png` (two panels, larger text, for slides).

## Outputs in `data/rq2/`

- `tool_pairs.csv`: one row per tool pair with both periods, category,
  overlap or gap in days.
- `combination_summary.csv`: categories per tool combination.
- `switch_directions.csv`: earlier tool and later tool for each candidate.
- `gap_threshold_sensitivity.csv`: candidates at gaps of 1 to 180 days.
- `switch_candidates_labeling.csv`: the 35 candidates (censored ones marked)
  with example spec paths and empty rater columns. Guide:
  `docs/rq2-labeling-guide.md`.
- `summary.json`: counts, parameters, versions.

## Remaining work

- Two raters label the 30 uncensored candidates, then `rq2_kappa.py` reports
  Cohen's kappa before disagreements are resolved.
- Decide whether to report "sustained coexistence" (overlap of 30+ days)
  separately from same-commit additions. This is a definition change from the
  plan, so the report should state it.
