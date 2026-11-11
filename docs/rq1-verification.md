# Independent RQ1 verification

Audited November 10, 2026 against `CS_520_Report.pdf` (extracted with
`pdftotext -layout`), README, preparation script and metadata, prepared Parquet
files, official sample README, and `scripts/analyze_rq1.py`. Calculations below
were separate DuckDB SQL queries rather than calls to the analysis script's
aggregation functions. The audit did not rerun the remote full-release filtering
pipeline, so it verifies the committed prepared data and implementation against
the stated rules, not completeness of the original GitHub crawl.

## Preparation and measurement

- Cleaned file rows: **346,406**, with **346,406 distinct file IDs**. No missing
  first/last timestamp; latest last commit is `2026-07-10 05:13:22+00`.
- No retained rows have an excluded generic tool label, caffeine, or
  `repo_is_template = 1`. No non-null `(repo_name, file_content_sha)` group
  remains attributed to multiple tools.
- Independently grouping cleaned files by `(repo_name, spec_tool)` and computing
  `min(adoption_at)`, `max(last_activity_at)`, and `count(*)` exactly reproduces
  all **22,604 pairs** in **22,393 repositories** (zero full-join mismatches).
- Restricting those pairs to UTC `2025-09-01 <= adoption_at < 2026-07-01`
  reproduces the prepared window exactly: **21,693 pairs**, **21,495 repos**.
- All-date pairs contain **98 before September** and **813 in July**. June's
  cumulative observed count is consequently **21,791**, not 22,604. The script
  correctly adds the 98-pair baseline and excludes July from June curves.
- There are **13 source file rows with first commit later than last commit**
  (OpenSpec 6, Spec Kit 4, agent_os 2, trae 1), affecting 12 repositories;
  **2 aggregate pairs** retain the inverted interval. The preparation rules do
  not exclude these rows. RQ1 uses the stated first-commit proxy and retains
  them; interval-based RQ2 work should inspect them separately. This audit did
  not silently change the fixed preparation rules.

The report requests monthly new repository–tool pairs, cumulative adoption, and
shares, not numbers of files or active users. The script uses that unit, UTC
months, all eligible tool labels, and monthly new-pair denominators. A repository
can contribute multiple tool pairs. Cumulative adoption means ever observed,
not active or retained use. RQ1 cannot establish switching or abandonment.

## Independent monthly reproduction

| Month | All new pairs | Spec Kit | OpenSpec |
|---|---:|---:|---:|
| 2025-09 | 665 | 602 | 7 |
| 2025-10 | 1,172 | 943 | 182 |
| 2025-11 | 1,201 | 834 | 298 |
| 2025-12 | 1,733 | 1,167 | 379 |
| 2026-01 | 1,983 | 1,045 | 578 |
| 2026-02 | 2,270 | 1,084 | 805 |
| 2026-03 | 2,933 | 1,179 | 1,260 |
| 2026-04 | 3,262 | 1,188 | 1,554 |
| 2026-05 | 3,349 | 1,206 | 1,700 |
| 2026-06 | 3,125 | 1,023 | 1,643 |

SQL `GROUP BY strftime(adoption_at, '%Y-%m'), spec_tool` independently matches
every generated CSV cell, including zero cells: **160 primary**, **170 caffeine
inclusive**, and **160 tie-exclusion** cells. Every nonempty month has shares
summing to one within `1e-12`. Totals are **21,693**, **35,442**, and **21,681**,
respectively. Spec Kit/OpenSpec window totals are **10,271/8,406**. OpenSpec
first exceeds Spec Kit's monthly count in March. With caffeine included,
caffeine leads February and March; OpenSpec leads April–June. Excluding tied
content groups leaves the primary monthly leadership sequence unchanged.

The prepared sensitivity pair files are window-only. Their all-history
cumulative baseline is unavailable from those files; a zero pre-window baseline
must not be interpreted as an observed absence. The final script writes these baseline and all-history fields as blank for
both sensitivities, while retaining valid window cumulative counts. This
resolves the review finding.

## Kiro scope and coverage

The report explicitly permits Exp 1 on the **100 Kiro repositories of the
sample**, reported separately. The official README at the pinned sample commit
states this is a deliberately nonrepresentative curated sample and that its
commit-history enrichment is not in the full v1.0 Zenodo archive. Using its
file and commit tables to derive repository first observed dates is consistent
with that limited report scope; pooling it into full-release shares would not
be justified.

Independent joins of `kiro_files.id = kiro_file_commits.kiro_file_id`, grouping
committed timestamps first by file and then repository, reproduce:

- **18,585 source artifacts / 100 repositories**;
- **25,435 commit records**, covering **17,365 artifacts / 96 repositories**;
- **1,220 artifacts** with `commit_history_status = 'empty'`, so four repositories
  have no dated artifact and do not enter adoption counts;
- no flagged template repositories, but **3 unknown template flags**, treated
  as retained under the main pipeline's `coalesce(flag, 0)` policy;
- August baseline **2**, September–June **91**, July **3** dated repositories;
- monthly September–June counts **3, 9, 8, 16, 12, 2, 15, 13, 7, 6**.

The final script explicitly uses `committed_at`, not `authored_at`; **1,884 commit records**
differ between these fields. The choice is explicit and results should be
interpreted as committed-history dates. The sample's separate timestamp
reconstruction and missing-history coverage are limitations, not estimates of
the 12,910-repository full Kiro population.

## Reproduction commands

Run from the repository root after installing the analysis dependencies:

```sh
pdftotext -layout CS_520_Report.pdf /tmp/rq1-report.txt
.venv/bin/python scripts/analyze_rq1.py
```

The independent core queries used DuckDB with `SET TimeZone='UTC'`:

```sql
SELECT strftime(adoption_at, '%Y-%m') AS month, spec_tool, count(*)
FROM read_parquet('data/processed/repository_tool_pairs.parquet')
GROUP BY 1, 2 ORDER BY 1, 2;

SELECT count(*) FILTER (WHERE adoption_at < '2025-09-01') AS baseline,
       count(*) FILTER (WHERE adoption_at >= '2026-07-01') AS july
FROM read_parquet('data/processed/repository_tool_pairs_all_dates.parquet');

SELECT repo_name, spec_tool, min(adoption_at), max(last_activity_at), count(*)
FROM read_parquet('data/processed/cleaned_spec_files_all_time.parquet')
GROUP BY 1, 2;
```

The final query's results were full-joined against the all-date prepared pairs
on all five fields, producing **zero unmatched rows**. The CSV checks independently
loaded each generated grid with `csv.DictReader`, compared each new-pair cell to
SQL counts, summed monthly shares, and reconciled the June cumulative total.

## Exploratory timestamp quality check

As a quality audit only, I dropped the 13 file rows with
`adoption_at > last_activity_at` and rebuilt pairs from all remaining files.
This is **not a replacement for the report's fixed filtering rules**. It removes
only two pairs: a July trae pair and an April Spec Kit pair. All-date pairs
become **22,602**; window pairs become **21,692**. The sole changed window
cell is **April Spec Kit: 1,188 → 1,187**, making April's total
**3,262 → 3,261**. No surviving pair's adoption date shifts. The monthly peak,
March crossover, and monthly leading tools are unchanged. The result supports
retaining the descriptive conclusions while documenting the timestamp anomaly.

I also reviewed `rq1-background.md` and `rq1-synthesis.md` for consistency with
these calculations. Their main totals, shares, crossover, cumulative baseline,
and sensitivity interpretation agree with the independent calculations. Their
claims distinguish counts from shares and initial adoption from sustained use;
the separate Kiro sample and public path-based coverage caveats are appropriate.
This is a consistency review, not an independent re-review of every cited paper.

Final local execution of `.venv/bin/python scripts/analyze_rq1.py` exited **0**,
reproducing all ten monthly totals and the 91 Kiro window pairs. The final
code includes the timestamp quality sensitivity and blanks unavailable
sensitivity baselines. No blocking discrepancy remains in the reviewed
calculation code or generated count tables.
