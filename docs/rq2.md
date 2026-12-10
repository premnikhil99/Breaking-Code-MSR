# RQ2: coexistence and switching

RQ2 asks whether repositories that use more than one SDD tool run them in
parallel or replace one with another.

## Run

```bash
python -m pip install -r requirements-rq2.txt
python scripts/analyze_rq2.py
python scripts/rq2_kappa.py   # after both raters fill the labeling sheet
python scripts/rq2_claude_code_sensitivity.py   # sensitivity check, leaves primary outputs alone
python scripts/rq2_report_figure.py   # report and slide figure from the outputs above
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

## Switch labels (two independent raters)

Two raters labeled the 30 uncensored candidates independently, following
`docs/rq2-labeling-guide.md` (`rater1_labels_manual_checker_2.csv`,
`rater2_labels_manual_checker_1.csv`; both copied into
`switch_candidates_labeling.csv`). `rq2_kappa.py` was run before any
disagreement was resolved (`kappa.json`).

| Measure | Value |
| --- | --- |
| Agreement | 24 of 30 candidates (80%) |
| Cohen's kappa | 0.62 (expected agreement 0.47), "substantial" on the Landis–Koch scale |
| Final labels | 19 switch, 7 not_switch, 4 unclear |

| Rater 1 \ Rater 2 | switch | not_switch | unclear |
| --- | --- | --- | --- |
| switch | 17 | 0 | 3 |
| not_switch | 1 | 5 | 0 |
| unclear | 0 | 2 | 2 |

**Resolving the 6 disagreements** (`final_label`). Rule: a switch needs either
repeated use of the new tool or an explicit setup/migration commit; a single
new-tool commit with no later spec work stays `unclear`; if the old tool's
folder is still being changed after the new tool arrives, it is `not_switch`.

- S06, S08 → `not_switch`: the old tool's folder (`.cursor/`, `.trae/` commands
  and skills) is still changed after the new tool arrived, so it stays in use.
- S13 → `switch`: Conductor is never touched again after 2026-07-02, and all
  later spec work (42 commits) uses Spec Kit.
- S19, S26 → `unclear`: exactly one OpenSpec commit and no later spec work in
  either tool.
- S28 → `switch`: explicit "add OpenSpec tooling" commit followed by 30 OpenSpec
  commits; the one later Spec Kit edit is a data-model note in an old feature folder.

**Confirmed switches by direction:** Spec Kit → OpenSpec 10 (of 15 such
candidates), Conductor → OpenSpec 2, and one each for Agent OS → Spec Kit,
Agent OS → OpenSpec, Agent OS → Conductor, Conductor → Spec Kit,
Spec Kit → Claude Code, Spec Kit → Conductor and OpenSpec → Conductor.

**Interpretation.** Switching is real but rare: 19 confirmed switches among
203 multi-tool repositories (22,393 repositories in total). As planned,
coexistence is the main RQ2 result and switching is reported as a labeled case
study. The most common confirmed switch, Spec Kit → OpenSpec, matches the shift
in new-adoption share in RQ1. `not_switch` cases mostly keep the old tool in
use (editor tooling or both spec tools maintained), use the tools for different
sub-projects, or the "spec" is not a spec (S10 is a slash-command definition).

## Sensitivity: without non-spec Claude Code files

Team decision: the results above stay the primary ones. As in RQ3, we rerun
after dropping `claude_code` files under `.claude/commands/`, `.claude/agents/`
or a `templates/` folder (563 of 1,323 Claude Code files), rebuild the
all-date repository-tool pairs from the file data, and classify them with the
same rules (`rq2_claude_code_sensitivity.py`). Without the filter the rebuild
reproduces `repository_tool_pairs_all_dates.parquet` exactly (22,604 pairs).

| Measure | Primary | Without non-spec Claude Code files |
| --- | --- | --- |
| All-date pairs | 22,604 | 22,089 |
| Claude Code pairs | 815 | 300 |
| Repositories with 2 or more tools | 203 | 172 |
| Tool pairs | 220 | 184 |
| Coexist | 108 | 85 |
| Coexist with 30+ days of overlap | 19 | 15 |
| Short gap | 77 | 68 |
| Switch candidates, uncensored | 30 | 29 |
| Switch candidates, censored | 5 | 2 |
| Final labels (uncensored) | 19 switch, 7 not_switch, 4 unclear | 19 switch, 6 not_switch, 4 unclear |

The candidates that drop out are S10 (labeled `not_switch`; its Claude Code
"spec" is a slash-command file) and the censored S32, S33 and S34. No new
candidate appears and no candidate changes category, so no relabeling is
needed. The 19 confirmed switches do not depend on the Claude Code files.

## Outputs in `data/rq2/`

- `tool_pairs.csv`: one row per tool pair with both periods, category,
  overlap or gap in days.
- `combination_summary.csv`: categories per tool combination.
- `switch_directions.csv`: earlier tool and later tool for each candidate.
- `gap_threshold_sensitivity.csv`: candidates at gaps of 1 to 180 days.
- `switch_candidates_labeling.csv`: the 35 candidates (censored ones marked)
  with example spec paths, both raters' labels and evidence, and `final_label`
  for the 30 uncensored ones. Guide: `docs/rq2-labeling-guide.md`.
- `rater1_labels_manual_checker_2.csv`, `rater2_labels_manual_checker_1.csv`:
  each rater's independent labels and evidence.
- `kappa.json`: agreement, Cohen's kappa and confusion table.
- `summary.json`: counts, parameters, versions.
- `sensitivity_claude_code_cleaned.json`, `tool_pairs_claude_code_cleaned.csv`:
  the sensitivity check above.

## Sustained coexistence

The report keeps the plan's definition (any overlap) as the main count and
also reports pairs that overlap for 30 days or more (19 of 108) as sustained
coexistence, because 57 coexisting pairs overlap for 0 days.

## Report figure and text

`python scripts/rq2_report_figure.py` reads `tool_pairs.csv` and the labeled
sheet (it does not rerun the analysis) and writes `docs/figures/rq2-report.pdf`
and `.png` (report) and `rq2-report-slide.png` (slides): (a) the 220 pairs by
category with coexistence split at 30 days, (b) final labels of the 30
uncensored candidates by direction. The RQ2 parts of the report are in
`docs/report/rq2.tex`.
