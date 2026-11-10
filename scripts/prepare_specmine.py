#!/usr/bin/env python3
"""Prepare the SpecMine repository-tool data for the CS 520 midterm.

Reads the full SpecMine v1.0 Parquet mirror directly from Hugging Face using
DuckDB. Source files stay remote; only the filtered outputs are written locally.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "data" / "processed"
REVISION = "ca682c69725fd476cd8a44bf39f1a4ba6969e67c"
BASE = f"https://huggingface.co/datasets/ShyAgarwal/specmine/resolve/{REVISION}/data"
SPEC_FILES_URL = f"{BASE}/spec_files.parquet"
FEATURES_URL = f"{BASE}/spec_content_features.parquet"

GENERIC_PATH_BUCKETS = ("adhoc_other", "specs_generic", "docs_embedded", "root_bare")
CRAWL_END = "2026-07-11"
WINDOW_START = "2025-09-01"
WINDOW_END_EXCLUSIVE = "2026-07-01"

# The plan calls for these 15 section markers. The table contains additional
# measures and quality flags; those are deliberately not substituted here.
SECTION_MARKERS = (
    "has_ears",
    "has_gherkin",
    "has_user_story",
    "has_requirements",
    "has_acceptance_criteria",
    "has_user_scenarios",
    "has_non_goals",
    "has_out_of_scope",
    "has_overview",
    "has_success_criteria",
    "has_edge_cases",
    "has_open_questions",
    "has_dependencies",
    "has_purpose",
    "has_mandatory_marker",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_DIR,
        help="Directory for cleaned Parquet/CSV outputs and run metadata.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out = args.output_dir.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    cache = ROOT / ".cache" / "duckdb"
    (cache / "extensions").mkdir(parents=True, exist_ok=True)
    (cache / "tmp").mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(
        config={
            "extension_directory": str(cache / "extensions"),
            "temp_directory": str(cache / "tmp"),
        }
    )
    con.execute("INSTALL httpfs")
    con.execute("LOAD httpfs")
    # SpecMine timestamps are ISO-8601 UTC strings. Fix DuckDB's session zone so
    # month and date boundaries are applied in UTC on every host.
    con.execute("SET TimeZone = 'UTC'")
    con.execute("SET enable_progress_bar = true")

    # Only columns needed for the agreed analysis are read from the 124-column
    # source table. Timestamp casts are explicit because the Parquet columns are
    # strings in this release.
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE source AS
        SELECT
            file_url_sha16,
            repo_name,
            spec_tool,
            file_path,
            file_content_sha,
            file_first_commit_at,
            file_last_commit_at,
            try_cast(file_first_commit_at AS TIMESTAMPTZ) AS adoption_at,
            try_cast(file_last_commit_at AS TIMESTAMPTZ) AS last_activity_at,
            file_total_commits,
            repo_is_template
        FROM read_parquet(?)
        """,
        [SPEC_FILES_URL],
    )

    filtering: list[dict[str, int | str]] = []

    def add_stage(name: str, before_table: str, after_table: str) -> None:
        before = con.execute(f"SELECT count(*) FROM {before_table}").fetchone()[0]
        after = con.execute(f"SELECT count(*) FROM {after_table}").fetchone()[0]
        filtering.append(
            {
                "stage": name,
                "rows_before": before,
                "rows_removed": before - after,
                "rows_after": after,
            }
        )

    filtering.append(
        {
            "stage": "source_spec_files",
            "rows_before": 0,
            "rows_removed": 0,
            "rows_after": con.execute("SELECT count(*) FROM source").fetchone()[0],
        }
    )

    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE no_path_buckets AS
        SELECT * FROM source WHERE spec_tool NOT IN (?, ?, ?, ?)
        """,
        list(GENERIC_PATH_BUCKETS),
    )
    add_stage("drop_four_generic_path_buckets", "source", "no_path_buckets")

    con.execute(
        "CREATE OR REPLACE TEMP TABLE no_caffeine AS "
        "SELECT * FROM no_path_buckets WHERE spec_tool <> 'caffeine'"
    )
    add_stage("drop_caffeine", "no_path_buckets", "no_caffeine")

    con.execute(
        "CREATE OR REPLACE TEMP TABLE no_templates AS "
        "SELECT * FROM no_caffeine WHERE coalesce(repo_is_template, 0) <> 1"
    )
    add_stage("drop_template_repositories", "no_caffeine", "no_templates")

    # A row without either date cannot supply both planned pair-level times:
    # adoption (earliest first commit) and last activity (latest last commit).
    # The filtering-count file records how many rows meet this condition after
    # the preceding exclusions.
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE dated AS
        SELECT * FROM no_templates
        WHERE adoption_at IS NOT NULL AND last_activity_at IS NOT NULL
        """
    )
    add_stage("drop_rows_missing_either_commit_date", "no_templates", "dated")

    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE within_crawl AS
        SELECT * FROM dated
        WHERE CAST(adoption_at AS DATE) <= CAST(? AS DATE)
          AND CAST(last_activity_at AS DATE) <= CAST(? AS DATE)
        """,
        [CRAWL_END, CRAWL_END],
    )
    add_stage("drop_rows_after_crawl_end", "dated", "within_crawl")

    # Find only same-repository, same-content groups represented under more
    # than one tool and keep exactly one copy: the earliest by first-commit
    # time, as the plan specifies. When copies under different tools share the
    # earliest timestamp, the plan does not name a winner, so the primary rule
    # breaks the tie by spec_tool (alphabetical), then file_url_sha16. This
    # reproduces the plan's feasibility counts. Excluding tied groups entirely
    # is kept as a sensitivity comparison.
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE cross_tool_duplicate_keys AS
        SELECT repo_name, file_content_sha
        FROM within_crawl
        WHERE file_content_sha IS NOT NULL
        GROUP BY repo_name, file_content_sha
        HAVING count(DISTINCT spec_tool) > 1
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE duplicate_candidates AS
        SELECT
            w.repo_name,
            w.file_content_sha,
            w.spec_tool,
            w.file_url_sha16,
            w.adoption_at,
            dense_rank() OVER (
                PARTITION BY w.repo_name, w.file_content_sha
                ORDER BY w.adoption_at
            ) AS earliest_rank
        FROM within_crawl w
        JOIN cross_tool_duplicate_keys d USING (repo_name, file_content_sha)
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE ambiguous_tie_keys AS
        SELECT repo_name, file_content_sha
        FROM duplicate_candidates
        WHERE earliest_rank = 1
        GROUP BY repo_name, file_content_sha
        HAVING count(DISTINCT spec_tool) > 1
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE ranked_duplicate_candidates AS
        SELECT
            w.*,
            row_number() OVER (
                PARTITION BY w.repo_name, w.file_content_sha
                ORDER BY w.adoption_at, w.spec_tool, w.file_url_sha16
            ) AS copy_rank
        FROM within_crawl w
        JOIN cross_tool_duplicate_keys d USING (repo_name, file_content_sha)
        """
    )
    # Audit every tied earliest copy and show which one the primary rule kept.
    con.execute(
        """
        COPY (
            SELECT d.*, (r.copy_rank = 1) AS kept_in_primary
            FROM duplicate_candidates d
            JOIN ambiguous_tie_keys t USING (repo_name, file_content_sha)
            JOIN ranked_duplicate_candidates r USING (file_url_sha16)
            WHERE d.earliest_rank = 1
            ORDER BY d.repo_name, d.file_content_sha, d.spec_tool, d.file_url_sha16
        ) TO ? (HEADER, DELIMITER ',')
        """,
        [str(out / "dedupe_tie_audit.csv")],
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE deduplicated AS
        SELECT w.*
        FROM within_crawl w
        WHERE w.file_content_sha IS NULL
           OR NOT EXISTS (
               SELECT 1 FROM cross_tool_duplicate_keys d
               WHERE d.repo_name = w.repo_name
                 AND d.file_content_sha = w.file_content_sha
           )
        UNION ALL
        SELECT * EXCLUDE (copy_rank)
        FROM ranked_duplicate_candidates
        WHERE copy_rank = 1
        """
    )
    add_stage("keep_earliest_copy_across_tools", "within_crawl", "deduplicated")

    # Sensitivity: drop content groups whose earliest timestamp is tied across
    # tools instead of attributing them to one tool.
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE deduplicated_tie_exclusion AS
        SELECT d.*
        FROM deduplicated d
        WHERE NOT EXISTS (
            SELECT 1 FROM ambiguous_tie_keys t
            WHERE t.repo_name = d.repo_name
              AND t.file_content_sha = d.file_content_sha
        )
        """
    )

    # Join the 15 planned section markers by SpecMine's documented file key.
    marker_columns = ",\n            ".join(f"f.{name}" for name in SECTION_MARKERS)
    con.execute(
        f"""
        CREATE OR REPLACE TEMP TABLE cleaned_specs_all_time AS
        SELECT d.*, {marker_columns}
        FROM deduplicated d
        LEFT JOIN read_parquet(?) f USING (file_url_sha16)
        """,
        [FEATURES_URL],
    )

    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE analysis_window_specs AS
        SELECT * FROM cleaned_specs_all_time
        WHERE adoption_at >= CAST(? AS TIMESTAMPTZ)
          AND adoption_at < CAST(? AS TIMESTAMPTZ)
        """,
        [WINDOW_START, WINDOW_END_EXCLUSIVE],
    )

    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE all_pairs AS
        SELECT
            repo_name,
            spec_tool,
            min(adoption_at) AS adoption_at,
            max(last_activity_at) AS last_activity_at,
            count(*) AS n_spec_files,
            count(DISTINCT file_content_sha) AS n_distinct_content_hashes,
            sum(file_total_commits) AS total_file_commits,
            avg(file_total_commits) AS mean_file_commits,
            """
        + ",\n            ".join(
            f"avg({name}) AS share_{name}"
            for name in SECTION_MARKERS
        )
        + """
        FROM cleaned_specs_all_time
        GROUP BY repo_name, spec_tool
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE analysis_window_pairs AS
        SELECT * FROM all_pairs
        WHERE adoption_at >= CAST(? AS TIMESTAMPTZ)
          AND adoption_at < CAST(? AS TIMESTAMPTZ)
        """,
        [WINDOW_START, WINDOW_END_EXCLUSIVE],
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE all_pairs_tie_exclusion AS
        SELECT
            repo_name,
            spec_tool,
            min(adoption_at) AS adoption_at,
            max(last_activity_at) AS last_activity_at,
            count(*) AS n_spec_files,
            count(DISTINCT file_content_sha) AS n_distinct_content_hashes,
            sum(file_total_commits) AS total_file_commits,
            avg(file_total_commits) AS mean_file_commits
        FROM deduplicated_tie_exclusion
        GROUP BY repo_name, spec_tool
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE analysis_window_pairs_tie_exclusion AS
        SELECT * FROM all_pairs_tie_exclusion
        WHERE adoption_at >= CAST(? AS TIMESTAMPTZ)
          AND adoption_at < CAST(? AS TIMESTAMPTZ)
        """,
        [WINDOW_START, WINDOW_END_EXCLUSIVE],
    )

    # The plan says caffeine is excluded from the primary analysis but retained
    # for an RQ1 sensitivity check. Build that alternative from the same source
    # while omitting only the caffeine exclusion.
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE sensitivity_dated AS
        SELECT * FROM no_path_buckets
        WHERE coalesce(repo_is_template, 0) <> 1
          AND adoption_at IS NOT NULL AND last_activity_at IS NOT NULL
          AND CAST(adoption_at AS DATE) <= CAST(? AS DATE)
          AND CAST(last_activity_at AS DATE) <= CAST(? AS DATE)
        """,
        [CRAWL_END, CRAWL_END],
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE sensitivity_duplicate_keys AS
        SELECT repo_name, file_content_sha
        FROM sensitivity_dated
        WHERE file_content_sha IS NOT NULL
        GROUP BY repo_name, file_content_sha
        HAVING count(DISTINCT spec_tool) > 1
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE sensitivity_ranked AS
        SELECT
            s.*,
            row_number() OVER (
                PARTITION BY s.repo_name, s.file_content_sha
                ORDER BY s.adoption_at, s.spec_tool, s.file_url_sha16
            ) AS copy_rank
        FROM sensitivity_dated s
        JOIN sensitivity_duplicate_keys d USING (repo_name, file_content_sha)
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE sensitivity_clean AS
        SELECT s.*
        FROM sensitivity_dated s
        WHERE s.file_content_sha IS NULL
           OR NOT EXISTS (
               SELECT 1 FROM sensitivity_duplicate_keys d
               WHERE d.repo_name = s.repo_name
                 AND d.file_content_sha = s.file_content_sha
           )
        UNION ALL
        SELECT * EXCLUDE (copy_rank)
        FROM sensitivity_ranked
        WHERE copy_rank = 1
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE sensitivity_all_pairs AS
        SELECT
            repo_name,
            spec_tool,
            min(adoption_at) AS adoption_at,
            max(last_activity_at) AS last_activity_at,
            count(*) AS n_spec_files,
            count(DISTINCT file_content_sha) AS n_distinct_content_hashes,
            sum(file_total_commits) AS total_file_commits,
            avg(file_total_commits) AS mean_file_commits
        FROM sensitivity_clean
        GROUP BY repo_name, spec_tool
        """
    )
    con.execute(
        """
        CREATE OR REPLACE TEMP TABLE sensitivity_window_pairs AS
        SELECT * FROM sensitivity_all_pairs
        WHERE adoption_at >= CAST(? AS TIMESTAMPTZ)
          AND adoption_at < CAST(? AS TIMESTAMPTZ)
        """,
        [WINDOW_START, WINDOW_END_EXCLUSIVE],
    )

    window_spec_count = con.execute("SELECT count(*) FROM analysis_window_specs").fetchone()[0]
    window_pair_count = con.execute("SELECT count(*) FROM analysis_window_pairs").fetchone()[0]
    sensitivity_pair_count = con.execute("SELECT count(*) FROM sensitivity_window_pairs").fetchone()[0]
    tie_exclusion_pair_count = con.execute(
        "SELECT count(*) FROM analysis_window_pairs_tie_exclusion"
    ).fetchone()[0]
    all_date_pair_count, all_date_repo_count = con.execute(
        "SELECT count(*), count(DISTINCT repo_name) FROM all_pairs"
    ).fetchone()
    # Rows with no spec_content_features record carry NULL markers; averages
    # skip them, so the count is reported rather than silently absorbed.
    rows_missing_markers, window_rows_missing_markers = con.execute(
        f"""
        SELECT
            (SELECT count(*) FROM cleaned_specs_all_time WHERE {SECTION_MARKERS[0]} IS NULL),
            (SELECT count(*) FROM analysis_window_specs WHERE {SECTION_MARKERS[0]} IS NULL)
        """
    ).fetchone()
    window_repo_count = con.execute(
        "SELECT count(DISTINCT repo_name) FROM analysis_window_pairs"
    ).fetchone()[0]
    filtering.extend(
        [
            {
                "stage": "spec_rows_adopted_in_analysis_window",
                "rows_before": con.execute("SELECT count(*) FROM cleaned_specs_all_time").fetchone()[0],
                "rows_removed": con.execute("SELECT count(*) FROM cleaned_specs_all_time").fetchone()[0]
                - window_spec_count,
                "rows_after": window_spec_count,
            },
            {
                "stage": "repository_tool_pairs_before_analysis_window",
                "rows_before": 0,
                "rows_removed": 0,
                "rows_after": con.execute("SELECT count(*) FROM all_pairs").fetchone()[0],
            },
            {
                "stage": "repository_tool_pairs_in_analysis_window",
                "rows_before": con.execute("SELECT count(*) FROM all_pairs").fetchone()[0],
                "rows_removed": con.execute("SELECT count(*) FROM all_pairs").fetchone()[0]
                - window_pair_count,
                "rows_after": window_pair_count,
            },
        ]
    )

    # Save full cleaned file rows for follow-on RQ3 work and pair-level rows for
    # the midterm dataset. The latter is restricted by pair adoption date.
    con.execute(
        "COPY cleaned_specs_all_time TO ? (FORMAT PARQUET, COMPRESSION ZSTD)",
        [str(out / "cleaned_spec_files_all_time.parquet")],
    )
    con.execute(
        "COPY analysis_window_specs TO ? (FORMAT PARQUET, COMPRESSION ZSTD)",
        [str(out / "analysis_window_spec_files.parquet")],
    )
    con.execute(
        "COPY analysis_window_pairs TO ? (FORMAT PARQUET, COMPRESSION ZSTD)",
        [str(out / "repository_tool_pairs.parquet")],
    )
    con.execute(
        "COPY analysis_window_pairs TO ? (HEADER, DELIMITER ',')",
        [str(out / "repository_tool_pairs.csv")],
    )
    # All-date pairs (no analysis-window restriction) for RQ2, where a tool
    # adopted before September 2025 can still coexist with or precede another.
    con.execute(
        "COPY all_pairs TO ? (FORMAT PARQUET, COMPRESSION ZSTD)",
        [str(out / "repository_tool_pairs_all_dates.parquet")],
    )
    con.execute(
        "COPY all_pairs TO ? (HEADER, DELIMITER ',')",
        [str(out / "repository_tool_pairs_all_dates.csv")],
    )
    con.execute(
        "COPY analysis_window_pairs_tie_exclusion TO ? (FORMAT PARQUET, COMPRESSION ZSTD)",
        [str(out / "repository_tool_pairs_tie_exclusion_sensitivity.parquet")],
    )
    con.execute(
        "COPY sensitivity_window_pairs TO ? (FORMAT PARQUET, COMPRESSION ZSTD)",
        [str(out / "sensitivity_pairs_with_caffeine.parquet")],
    )
    con.execute(
        """
        COPY (
            SELECT
                date_trunc('month', adoption_at)::DATE AS adoption_month,
                spec_tool,
                count(*) AS new_repository_tool_pairs,
                count(DISTINCT repo_name) AS repositories
            FROM sensitivity_window_pairs
            GROUP BY adoption_month, spec_tool
            ORDER BY adoption_month, spec_tool
        ) TO ? (HEADER, DELIMITER ',')
        """,
        [str(out / "summary_by_month_with_caffeine.csv")],
    )

    con.execute(
        "CREATE TEMP TABLE filtering_frame (stage VARCHAR, rows_before BIGINT, rows_removed BIGINT, rows_after BIGINT)"
    )
    con.executemany(
        "INSERT INTO filtering_frame VALUES (?, ?, ?, ?)",
        [
            (row["stage"], row["rows_before"], row["rows_removed"], row["rows_after"])
            for row in filtering
        ],
    )
    con.execute(
        "COPY (SELECT * FROM filtering_frame) TO ? (HEADER, DELIMITER ',')",
        [str(out / "filtering_counts.csv")],
    )
    con.execute(
        """
        COPY (
            SELECT
                spec_tool,
                count(*) AS repository_tool_pairs,
                count(DISTINCT repo_name) AS repositories,
                sum(n_spec_files) AS spec_files,
                min(adoption_at) AS earliest_adoption,
                max(adoption_at) AS latest_adoption,
                avg(n_spec_files) AS mean_specs_per_pair,
                avg(total_file_commits) AS mean_file_commits_per_pair
            FROM analysis_window_pairs
            GROUP BY spec_tool
            ORDER BY repository_tool_pairs DESC, spec_tool
        ) TO ? (HEADER, DELIMITER ',')
        """,
        [str(out / "summary_by_tool.csv")],
    )
    con.execute(
        """
        COPY (
            SELECT
                date_trunc('month', adoption_at)::DATE AS adoption_month,
                spec_tool,
                count(*) AS new_repository_tool_pairs,
                count(DISTINCT repo_name) AS repositories
            FROM analysis_window_pairs
            GROUP BY adoption_month, spec_tool
            ORDER BY adoption_month, spec_tool
        ) TO ? (HEADER, DELIMITER ',')
        """,
        [str(out / "summary_by_month.csv")],
    )
    con.execute(
        """
        COPY (
            SELECT
                date_trunc('month', adoption_at)::DATE AS adoption_month,
                spec_tool,
                count(*) AS new_repository_tool_pairs,
                count(DISTINCT repo_name) AS repositories
            FROM analysis_window_pairs_tie_exclusion
            GROUP BY adoption_month, spec_tool
            ORDER BY adoption_month, spec_tool
        ) TO ? (HEADER, DELIMITER ',')
        """,
        [str(out / "summary_by_month_tie_exclusion_sensitivity.csv")],
    )

    # A compact human-readable reconciliation against the plan's feasibility
    # run; any difference remains visible rather than being forced to match.
    tie_groups = con.execute("SELECT count(*) FROM ambiguous_tie_keys").fetchone()[0]
    sensitivity_all_date_pair_count, sensitivity_caffeine_pair_count = con.execute(
        "SELECT count(*), count(*) FILTER (WHERE spec_tool = 'caffeine') FROM sensitivity_all_pairs"
    ).fetchone()
    metadata = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "duckdb_version": duckdb.__version__,
        "dataset": "ShyAgarwal/specmine spec_files + spec_content_features",
        "dataset_revision": REVISION,
        "source_spec_file_rows": filtering[0]["rows_after"],
        "analysis_window": {
            "start_inclusive": WINDOW_START,
            "end_exclusive": WINDOW_END_EXCLUSIVE,
        },
        "crawl_end_inclusive": CRAWL_END,
        "timestamp_timezone": "UTC",
        "generic_path_buckets_dropped": list(GENERIC_PATH_BUCKETS),
        "caffeine_dropped": True,
        "template_repositories_dropped": True,
        "undated_policy": "drop row if either first-commit or last-commit timestamp is missing",
        "cross_tool_deduplication": {
            "key": ["repo_name", "file_content_sha"],
            "primary_rule": "keep one copy per content group: earliest file_first_commit_at",
            "primary_tie_break": "spec_tool (alphabetical), then file_url_sha16",
            "tie_audit_file": "dedupe_tie_audit.csv",
            "tie_groups": tie_groups,
            "tie_candidate_copy_count": con.execute(
                "SELECT count(*) FROM duplicate_candidates d JOIN ambiguous_tie_keys t USING (repo_name, file_content_sha) WHERE d.earliest_rank=1"
            ).fetchone()[0],
            "sensitivity": "tie exclusion: drop content groups whose earliest timestamp is tied across tools",
        },
        "pair_counts": {
            "plan_feasibility_pair_count": 22604,
            "plan_feasibility_repository_count": 22393,
            "all_date_pair_count": all_date_pair_count,
            "all_date_repository_count": all_date_repo_count,
            "analysis_window_pair_count": window_pair_count,
            "analysis_window_repository_count": window_repo_count,
            "tie_exclusion_all_date_pair_count": con.execute(
                "SELECT count(*) FROM all_pairs_tie_exclusion"
            ).fetchone()[0],
            "tie_exclusion_analysis_window_pair_count": tie_exclusion_pair_count,
        },
        "section_marker_coverage": {
            "all_time_rows_without_feature_record": rows_missing_markers,
            "analysis_window_rows_without_feature_record": window_rows_missing_markers,
            "note": "markers are NULL for these rows; per-pair and per-month shares exclude them",
        },
        "caffeine_sensitivity": {
            "included": True,
            "all_date_pair_count": sensitivity_all_date_pair_count,
            "all_date_caffeine_pair_count": sensitivity_caffeine_pair_count,
            "analysis_window_pair_count": sensitivity_pair_count,
            "outputs": [
                "sensitivity_pairs_with_caffeine.parquet",
                "summary_by_month_with_caffeine.csv",
            ],
        },
        "section_markers": list(SECTION_MARKERS),
        "outputs": [
            "cleaned_spec_files_all_time.parquet",
            "analysis_window_spec_files.parquet",
            "repository_tool_pairs.parquet",
            "repository_tool_pairs.csv",
            "repository_tool_pairs_all_dates.parquet",
            "repository_tool_pairs_all_dates.csv",
            "filtering_counts.csv",
            "summary_by_tool.csv",
            "summary_by_month.csv",
            "repository_tool_pairs_tie_exclusion_sensitivity.parquet",
            "summary_by_month_tie_exclusion_sensitivity.csv",
            "sensitivity_pairs_with_caffeine.parquet",
            "summary_by_month_with_caffeine.csv",
            "dedupe_tie_audit.csv",
        ],
    }
    (out / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")

    print(f"Source rows: {metadata['source_spec_file_rows']:,}")
    print(f"All-date repository-tool pairs: {all_date_pair_count:,} in {all_date_repo_count:,} repositories")
    print(f"Analysis-window pairs: {window_pair_count:,} in {window_repo_count:,} repositories")
    print(f"Caffeine sensitivity pairs (window): {sensitivity_pair_count:,}")
    print(f"Earliest-timestamp tie groups (broken by spec_tool): {tie_groups:,}")
    print(f"Tie-exclusion sensitivity pairs (window): {tie_exclusion_pair_count:,}")
    print(f"Spec rows without section markers: {rows_missing_markers:,}")
    print(f"Outputs: {out}")


if __name__ == "__main__":
    main()
