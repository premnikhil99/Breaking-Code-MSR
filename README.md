# Breaking-Code-MSR

Team Breaking Code (CS 520), MSR 2027 Mining Challenge (SpecMine): *How do the
competing tool families grow, coexist, or displace one another, and do their
document templates converge toward a shared structure?*

## Experiments

All experiments read the prepared files in `data/processed/` (see Data preparation below).

| Part | Scripts | Results | Write-up |
| --- | --- | --- | --- |
| Data preparation | `scripts/prepare_specmine.py` | `data/processed/` | this README |
| RQ1 adoption growth | `scripts/analyze_rq1.py` | `data/rq1/`, `docs/figures/rq1-*.png` | `docs/rq1-results.md` (plus `docs/rq1-synthesis.md`) |
| RQ2 coexistence and switching | `scripts/analyze_rq2.py`, `scripts/rq2_kappa.py`, `scripts/rq2_claude_code_sensitivity.py`, `scripts/rq2_report_figure.py` | `data/rq2/`, `docs/figures/rq2-*.png` | `docs/rq2.md` |
| RQ3 template convergence | `scripts/rq3_template_convergence.py`, `scripts/rq3_kiro_sample.py`, `scripts/rq3_kitty_specs_check.py`, `scripts/rq3_heading_inspection.py` | `data/rq3/`, `docs/figures/rq3-*.png` | `docs/rq3.md` |

Rerun everything from the repository root:

```bash
python -m pip install -r requirements.txt -r requirements-rq1.txt -r requirements-rq2.txt -r requirements-rq3.txt
python scripts/prepare_specmine.py           # optional: rebuilds data/processed/ (network)
python scripts/analyze_rq1.py                # downloads the pinned Kiro sample once (network)
python scripts/analyze_rq2.py               # keeps the labels already in the labeling sheet
python scripts/rq2_claude_code_sensitivity.py
python scripts/rq2_report_figure.py
python scripts/rq3_template_convergence.py
python scripts/rq3_kiro_sample.py            # downloads the pinned Kiro sample once (network)
python scripts/rq3_kitty_specs_check.py
python scripts/rq3_heading_inspection.py     # needs the Zenodo specmine.zip at the repository root
```

`scripts/rq2_kappa.py` computes Cohen's kappa from the two raters' labels in
`data/rq2/switch_candidates_labeling.csv` (result in `data/rq2/kappa.json`).

## Data preparation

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
