# Breaking-Code-MSR: CS 520 data preparation

This repository contains the reproducible preprocessing pipeline for the CS 520
midterm report. It queries the **full SpecMine v1.0 Parquet mirror** with DuckDB;
it does not use the 500-repository sample or generate substitute records.

## Run the pipeline

From this directory, install the dependency and run:

```bash
python -m pip install -r requirements.txt
python scripts/prepare_specmine.py
```

The script reads the pinned Hugging Face revision
`ca682c69725fd476cd8a44bf39f1a4ba6969e67c` directly over HTTPS. It requires
network access the first time so DuckDB can install its `httpfs` extension and
read the remote Parquet files. Raw source tables are not copied into the repo.

## Rules taken from the project plan

The unit is a repository-tool pair. Adoption is the earliest
`file_first_commit_at`; last activity is the latest `file_last_commit_at`.
Filtering is applied in this order:

1. Drop `adhoc_other`, `specs_generic`, `docs_embedded`, and `root_bare`.
2. Drop `caffeine`.
3. Drop template repositories.
4. Drop rows missing either commit timestamp. This interpretation is needed to
   calculate both adoption and last activity. The exact count after preceding
   exclusions is recorded in `filtering_counts.csv`.
5. Drop rows whose first- or last-commit date is after the inclusive crawl end,
   July 11, 2026.
6. For identical content in one repository attributed to multiple tools, keep
   only the earliest copy by first-commit timestamp. Ties across tools are
   broken by `spec_tool` (alphabetical), then `file_url_sha16`.
7. Build repository-tool pairs, then restrict the primary analysis outputs to
   pair adoption dates from September 1, 2025 through June 30, 2026. The
   unrestricted all-date pairs are also saved for RQ2.

The plan calls for 15 binary section markers. These are joined from
`spec_content_features` on `file_url_sha16` and retained in the cleaned file
rows. The broader feature table contains other measures and flags; this pipeline
does not substitute those for the planned markers. A small number of retained
spec files (247 in the current source) have no feature record, so their markers
are NULL and averages skip them. `run_metadata.json` records the exact count.

The primary dataset excludes caffeine. The pipeline also writes a separate
RQ1 sensitivity dataset with caffeine included, as specified in the plan.

## Ambiguities and reconciliation

- When copies under different tools have exactly the same earliest timestamp,
  the plan does not identify a unique earliest tool. The primary dataset still
  keeps exactly one copy, as the plan states, choosing by `spec_tool`
  (alphabetical) and then `file_url_sha16`. The current source has 32 such
  groups. Every tied candidate is listed in `dedupe_tie_audit.csv`, with
  `kept_in_primary` marking the copy kept. The tie-exclusion sensitivity output
  instead drops those content groups entirely.
- With this rule the pinned source reproduces the plan's feasibility counts:
  22,604 all-date pairs in 22,393 repositories, 346,406 retained spec files,
  and 3,349 new pairs in May 2026. The plan's RQ2 counts (203 multi-tool
  repositories, 220 tool pairs) use the all-date pairs, not the
  analysis-window pairs.
- The plan's "13,749 of 36,502 pairs" for caffeine counts pairs before
  template repositories are dropped. After every filter, the caffeine-inclusive
  total is 36,353 all-date pairs, of which 13,749 are caffeine
  (`run_metadata.json`, `caffeine_sensitivity`).

## Outputs

The script writes under `data/processed/`:

- `cleaned_spec_files_all_time.parquet`: retained file rows through the crawl
  cutoff, with the planned section markers.
- `analysis_window_spec_files.parquet`: retained spec rows adopted in the
  analysis window, for the monthly template-profile work.
- `repository_tool_pairs.parquet` and `.csv`: one row per repository-tool pair
  adopted in the analysis window.
- `repository_tool_pairs_all_dates.parquet` and `.csv`: every repository-tool
  pair through the crawl cutoff, without the analysis-window restriction (for
  RQ2 coexistence and switching).
- `filtering_counts.csv`: row counts through each sequential filtering step,
  plus analysis-window counts.
- `summary_by_tool.csv`: pair, repository, file, and commit summaries by tool.
- `summary_by_month.csv`: new repository-tool pairs by month and tool.
- `repository_tool_pairs_tie_exclusion_sensitivity.parquet` and
  `summary_by_month_tie_exclusion_sensitivity.csv`: comparison that drops
  content groups whose earliest timestamp is tied across tools.
- `sensitivity_pairs_with_caffeine.parquet` and
  `summary_by_month_with_caffeine.csv`: RQ1 sensitivity version including
  caffeine.
- `dedupe_tie_audit.csv`: tied earliest copies across tools, with the copy kept
  by the primary rule marked in `kept_in_primary`.
- `run_metadata.json`: source revision, rules, counts, and output names.

Processed outputs under `data/processed/` are included in Git so teammates can
use the same prepared dataset. `.cache/` holds DuckDB extension and temporary
files and remains excluded from Git.

## RQ1: adoption analysis

**Start here: [Four-slide visual summary](docs/rq1-slides.md).**

The collaborative RQ1 documentation lives in [`docs/`](docs/rq1-plan.md):

- [Analysis plan and measurement contract](docs/rq1-plan.md)
- [SDD background and cited research](docs/rq1-background.md)
- [Results, plots, and reproduction commands](docs/rq1-results.md)
- [Research parallels and interpretation](docs/rq1-synthesis.md)
- [Independent verification](docs/rq1-verification.md)

The analysis uses the committed prepared data; a fresh full-source download is
not required. Kiro is treated separately because the report specifies a selected
100-repository sample rather than the main full-release population.
