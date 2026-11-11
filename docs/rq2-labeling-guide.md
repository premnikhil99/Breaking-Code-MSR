# RQ2 switch labeling guide (draft)

Two raters label the 30 uncensored candidates in
`data/rq2/switch_candidates_labeling.csv` independently. Do not look at the
other rater's columns until both are done. Then run `python scripts/rq2_kappa.py`
and record Cohen's kappa before resolving disagreements in `final_label`.

## What a row means

The repository used `from_tool` until `from_last_activity_at`, then adopted
`to_tool` at least 30 days later (`gap_days`). The example paths show where
each tool's specs live.

## Labels

- `switch`: the repository stopped writing specs with `from_tool` and moved its
  spec work to `to_tool`.
- `not_switch`: the two tools serve different purposes, or the gap is not a
  change of tool (examples below).
- `unclear`: the evidence does not decide either way.

## Evidence to check, in order

1. Commits around `to_adoption_at`: a message such as "migrate to openspec",
   or one commit that deletes or archives the old spec folder and adds the new
   one.
2. README or docs that name the tool, and whether that text changed.
3. Whether `from_tool` specs are still updated after `to_adoption_at`. SpecMine
   only sees files present at the crawl, so the old files can still exist after
   a real switch.
4. Contributors: the same person writing both sets of specs supports `switch`;
   a different subproject or a vendored folder supports `not_switch`.

## Typical `not_switch` cases

- The old specs belong to a finished feature and the project simply had no
  spec work for a while, while both tools are kept as options.
- One tool's files were copied in from another repository or a template.
- The two tools cover different parts of a monorepo.

Write one short sentence of evidence per row (`raterN_evidence`), for example
the commit SHA or README line you relied on.
