# RQ1: monthly adoption of SDD tools

Observed new repository–tool pairs increased from 665 in September 2025 to a peak of 3,349 in May 2026, then declined to 3,125 in June. Across the ten months there were 21,693 new pairs in 21,495 repositories. These are first observed spec-file commits, not installation counts or active users. All primary numbers use the full pinned SpecMine release, with caffeine excluded.

Spec Kit accounts for 10,271 window pairs (47.35%) and OpenSpec for 8,406 (38.75%). Together they account for 86.10%. OpenSpec overtook Spec Kit in monthly new pairs in March 2026 (1,260 versus 1,179), while Spec Kit retains the larger cumulative window total through June. OpenSpec's monthly share increased from 1.05% in September to 52.58% in June; Spec Kit's decreased from 90.53% to 32.74%. OpenSpec's share does not increase monotonically: it fell in December before increasing in each remaining month. This describes the captured corpus and does not establish displacement within repositories or a causal effect of tool changes.

| Month | All new pairs | Spec Kit | OpenSpec | Spec Kit share | OpenSpec share |
|---|---:|---:|---:|---:|---:|
| 2025-09 | 665 | 602 | 7 | 90.53% | 1.05% |
| 2025-10 | 1,172 | 943 | 182 | 80.46% | 15.53% |
| 2025-11 | 1,201 | 834 | 298 | 69.44% | 24.81% |
| 2025-12 | 1,733 | 1,167 | 379 | 67.34% | 21.87% |
| 2026-01 | 1,983 | 1,045 | 578 | 52.70% | 29.15% |
| 2026-02 | 2,270 | 1,084 | 805 | 47.75% | 35.46% |
| 2026-03 | 2,933 | 1,179 | 1,260 | 40.20% | 42.96% |
| 2026-04 | 3,262 | 1,188 | 1,554 | 36.42% | 47.64% |
| 2026-05 | 3,349 | 1,206 | 1,700 | 36.01% | 50.76% |
| 2026-06 | 3,125 | 1,023 | 1,643 | 32.74% | 52.58% |

## Definitions and reproducibility

The unit is a unique `(repo_name, spec_tool)` pair. Adoption is its earliest retained `file_first_commit_at` in UTC. The pipeline applies the project plan's generic-path, caffeine, template, missing-date, crawl-end, and cross-tool identical-content exclusions before aggregating pairs. The analysis uses September 1, 2025 inclusive through July 1, 2026 exclusive. All 16 retained primary tool labels have all ten months represented, including zero cells. Monthly share divides a tool's new pairs by all primary new pairs that month; it is not share of active tools or mutually exclusive repositories.

`monthly_primary.csv` distinguishes window-only cumulative pairs from all-history cumulative pairs. The latter starts from 98 pre-window pairs and reaches 21,791 at June's end. The prepared all-date total of 22,604 additionally includes 813 July adoptions and must not be used as the June endpoint. Cumulative totals never subtract inactive or abandoned pairs. Caffeine and tie-exclusion prepared pair inputs are window-only, so their all-history baseline and cumulative fields are blank rather than an assumed zero.

From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-rq1.txt
.venv/bin/python scripts/analyze_rq1.py
```

Prepared outputs remain unchanged. The script records prepared input SHA-256 hashes, pinned Kiro source URLs/hashes, and Python/DuckDB/matplotlib versions under `data/rq1/`. It validates unique pairs, equality of the primary window against the all-date subset, agreement with all three prepared monthly summaries, and monthly count reconciliation. The baseline is pinned full-release revision `ca682c69725fd476cd8a44bf39f1a4ba6969e67c`.

## Sensitivities

Including caffeine yields 35,442 window pairs, adding 13,749 caffeine pairs. Non-caffeine absolute counts are unchanged. Caffeine contributes 6,589 pairs in February and 6,336 in March (94.01% of its window total), materially changing the aggregate time shape and denominator of shares. The OpenSpec/Spec Kit monthly ordering and March crossover remain unchanged because both tools use the same larger denominator.

Dropping all content groups with tied earliest timestamps instead of choosing an alphabetical tool winner yields 21,681 window pairs, 12 fewer than primary. `sensitivity_differences.csv` reports exact count and percentage-point differences for every month and primary tool. This tie rule does not alter the main crossover finding.

The prepared retained files contain 13 reversed first/last timestamps. The primary analysis preserves the agreed preparation rules. An additional quality check removes these files and rebuilds pair adoption; its complete grid is `monthly_reversed_dates_excluded.csv`, and the audit is `quality_checks.json`. Only April Spec Kit changes, from 1,188 to 1,187 new pairs; the main result remains unchanged.

### Claude Code command, agent, and template files

The primary analysis keeps the project plan's path-based definition. For the sensitivity check we applied RQ3's exact path rule to Claude Code files across all dates. It removes files under `.claude/commands/`, `.claude/agents/`, and directories named `template` or `templates`. We rebuilt each repository–tool pair using the earliest surviving first commit and latest surviving last commit, then selected the ten adoption months. This excluded **563 of 1,323** all-date Claude Code files. [Monthly sensitivity results](../data/rq1/monthly_claude_code_cleaned.csv) · [Changes by month and tool](../data/rq1/sensitivity_differences.csv)

| September 2025–June 2026 measure | Primary | Excluding those files |
|---|---:|---:|
| All new repository–tool pairs | 21,693 | 21,229 |
| New Claude Code pairs | 749 | 285 |
| March new pairs, all tools | 2,933 | 2,879 |
| March OpenSpec pairs (share) | 1,260 (42.96%) | 1,260 (43.77%) |
| March Spec Kit pairs (share) | 1,179 (40.20%) | 1,179 (40.95%) |

The narrower rule reduces Claude Code window adoptions by **62%**. Every other tool retains its monthly counts. OpenSpec first passes Spec Kit in March in both runs, and its share increases under the narrower rule because the monthly denominator falls.

## Why fewer new Spec Kit files contained Success Criteria

Here the unit is a **new Spec Kit file**. RQ3 found that the share with the Success Criteria marker rose from **5.7% in September** to **62.5% in October** and **88.6% in November 2025**. It reached **89.6% in February 2026**, then fell to **60.6% in June**. Spec Kit added the mandatory section on October 6, 2025. The recorded upstream template history retains it through June. The heading audit found eight custom documents among 20 inspected Spec Kit files, illustrating how a project can use the folder convention with its own headings. RQ3 traced a separate change in Kitty Specs to its agent prompt. That evidence applies to Kitty Specs. [Monthly RQ3 profiles](../data/rq3/monthly_profiles.csv) · [Template history](../data/rq3/template_changes.csv) · [Heading audit and Kitty Specs investigation](rq3.md) · [Template-check figure](figures/rq3-speckit-template-check.png)

Repository volume explains part of the size of the decline. In June, the two repositories with the most new Spec Kit files supplied **1,429 of 8,531** files. All 1,429 lacked the marker. The remaining files had a **72.8%** marker share (5,171 of 7,102). Giving each contributing repository equal weight within each month yields **91.5% in February and 79.4% in June**, a 12.1 percentage-point decline compared with 29.0 points when weighting by file. Both comparisons include the repositories contributing in each month. Neither identifies the prompt, template version, or motivation behind an individual file. [Monthly weighting and concentration check](../data/rq1/speckit_success_criteria.csv)

An editable [RQ1 section for the team report](report/rq1.tex) includes the methodology, results, figure, and limitations.

## Kiro: separate curated sample

The project plan's Kiro requirement is feasible. The official sample is pinned at GitHub commit `da606c822ea8428d09d7e4321856c34672a4723a`. The source README, exact sample repository list, and Kiro files, repository objects, and commit histories are downloaded to `data/rq1/kiro-source/` (git-ignored; the script fetches them when absent); `kiro_source_manifest.csv` gives immutable URLs and SHA-256 hashes. The official sample has 100 Kiro repositories. Four have no usable dated artifact histories; 96 supply dated pairs and 17,365 retained files. Three repository objects have unknown template flags; these remain included under the same `coalesce(flag,0)` convention as preparation.

Kiro files lack broad-census first/last commit fields. Here the proxy is minimum/maximum `committed_at` from each artifact's released commit history, joined by file ID and repository, then minimum retained artifact date per repository. Missing dates, template repositories, and post-crawl artifact endpoints are excluded. No cross-population identical-content deduplication is performed, and Kiro is never pooled into full-release shares. Truncated or missing histories may shift observed adoption later than actual adoption.

There are 91 new sample Kiro pairs in the analysis window: 3, 9, 8, 16, 12, 2, 15, 13, 7, and 6 respectively. Two pairs predate the window and three fall in July. The June all-history sample cumulative is therefore 93. `monthly_kiro_sample_only.csv` and `kiro_sample_pairs.csv` provide the monthly grid and pair audit. The Kiro-only share column is mechanically 100% in months with adoptions and has no comparative market interpretation.

The official sample is deliberately curated, not representative: it covers tool families, PR-rich repositories, and highly starred projects. Its Kiro time profile is descriptive of these 100 repositories and cannot estimate the full Kiro census or be compared as population growth against full-release Spec Kit/OpenSpec counts. See the [pinned official README](https://github.com/shyamagarwal13/specmine-official/blob/da606c822ea8428d09d7e4321856c34672a4723a/README.md).

## Figures and scope

The three plots are committed as 200-dpi PNGs: [monthly adoption](figures/rq1-monthly-adoption.png), [cumulative adoption and shares](figures/rq1-cumulative-and-share.png), and [sensitivities and separate Kiro sample](figures/rq1-sensitivity-and-kiro.png). `scripts/analyze_rq1.py` also writes SVG versions and a self-contained `figures/rq1-overview.html` locally; those are git-ignored. The primary CSVs preserve individual values for low-frequency tools that are difficult to distinguish at the overview's scale.

This is a ten-month early snapshot of public repositories captured by SpecMine's path-based tool attribution. Deleted or undiscovered artifacts and repositories without captured specs are absent. First captured file commits may reflect imports, copies, or incomplete histories rather than the first use of a tool. Repository–tool pairs can count one repository more than once. Exclusions change the target population; caffeine is particularly consequential. The corpus has no denominator of all eligible GitHub repositories, no randomized exposure, and no direct usage telemetry. Accordingly, these results describe observed adoption timing and composition without forecasting, population adoption rates, abandonment claims, or causal explanations.
