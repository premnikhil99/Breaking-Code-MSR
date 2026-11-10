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
   the earliest copy by first-commit timestamp.
7. Build repository-tool pairs, then restrict the primary analysis outputs to
   pair adoption dates from September 1, 2025 through June 30, 2026.

The plan calls for 15 binary section markers. These are joined from
`spec_content_features` on `file_url_sha16` and retained in the cleaned file
rows. The broader feature table contains other measures and flags; this pipeline
does not substitute those for the planned markers.

The primary dataset excludes caffeine. The pipeline also writes a separate
RQ1 sensitivity dataset with caffeine included, as specified in the plan.

## Ambiguities and reconciliation

- When copies under different tools have exactly the same earliest timestamp,
  the plan does not identify a unique earliest tool. The primary dataset
  excludes those content groups rather than making an arbitrary attribution.
  Every tied candidate is listed in `dedupe_tie_audit.csv`; the separate
  tie-break sensitivity output uses the lexicographically smallest
  `file_url_sha16` to show the impact of assigning each tie deterministically.
  The current source has 32 such groups after the primary exclusions.
- The plan's feasibility run reports 22,604 pairs before applying the analysis
  window and 3,349 new pairs in May 2026. `run_metadata.json` records counts
  from this pinned source under both the conservative primary rule and the
  deterministic tie-break sensitivity; the script does not force results to
  match the feasibility run.

## Outputs

The script writes under `data/processed/`:

- `cleaned_spec_files_all_time.parquet`: retained file rows through the crawl
  cutoff, with the planned section markers.
- `analysis_window_spec_files.parquet`: retained spec rows adopted in the
  analysis window, for the monthly template-profile work.
- `repository_tool_pairs.parquet` and `.csv`: one row per repository-tool pair
  adopted in the analysis window.
- `filtering_counts.csv`: row counts through each sequential filtering step,
  plus analysis-window counts.
- `summary_by_tool.csv`: pair, repository, file, and commit summaries by tool.
- `summary_by_month.csv`: new repository-tool pairs by month and tool.
- `repository_tool_pairs_tie_break_sensitivity.parquet` and
  `summary_by_month_tie_break_sensitivity.csv`: comparison using the stable
  secondary order for tied earliest timestamps.
- `sensitivity_pairs_with_caffeine.parquet` and
  `summary_by_month_with_caffeine.csv`: RQ1 sensitivity version including
  caffeine.
- `dedupe_tie_audit.csv`: tied earliest copies that use the deterministic
  secondary ordering.
- `run_metadata.json`: source revision, rules, counts, and output names.

Processed outputs under `data/processed/` are included in Git so teammates can
use the same prepared dataset. `.cache/` holds DuckDB extension and temporary
files and remains excluded from Git.
