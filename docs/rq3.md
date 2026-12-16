# RQ3: template convergence

RQ3 asks whether the section structures of specs from different SDD tools
become more similar over time. Owner: Prem Nikhil Balla (Person 4).

## Run

```bash
python -m pip install -r requirements-rq3.txt
python scripts/rq3_template_convergence.py   # ~1 min (4 x 1,000 bootstrap replicates)
python scripts/rq3_kiro_sample.py            # ~30 s; downloads the pinned Kiro sample once
python scripts/rq3_kitty_specs_check.py      # ~10 s; why Kitty Specs moves away from Spec Kit
python scripts/rq3_heading_inspection.py     # ~1 min; needs specmine.zip (see below)
```

- `rq3_template_convergence.py` reads only `data/processed/cleaned_spec_files_all_time.parquet`
  from `prepare_specmine.py` (the 15 section markers are already joined), so it needs no network.
- `rq3_kiro_sample.py` downloads four Kiro tables of the official 500-repository sample
  (`shyamagarwal13/specmine-official`, same pinned commit as `analyze_rq1.py`) into
  `.cache/rq3-kiro-source/` (git-ignored) and records their SHA-256 in `kiro_summary.json`.
- `rq3_heading_inspection.py` needs the raw Markdown, which is only in the full Zenodo release
  (DOI 10.5281/zenodo.22102780, `specmine-zenodo/specs.jsonl.gz` inside the ~5 GB zip). Put
  `specmine.zip` at the repository root; it is not in Git. Its outputs are committed, so the
  others can read the results without the zip. The 120 sampled specs are fixed in
  `data/rq3/heading_sample.csv`.

All scripts are deterministic (seed 520).

## Method (plan, Exp 3)

| Step | Rule |
| --- | --- |
| New specs | Cleaned spec files whose first commit falls in Sep 2025 – Jun 2026 (247 files without a feature record are dropped) |
| Eligible tools | ≥30 new specs in ≥6 of the 10 months → exactly the plan's 6 tools: `speckit`, `openspec`, `claude_code`, `agent_os`, `kitty_specs`, `conductor` (315,259 new specs) |
| Template profile | Share of a tool's new specs with each of the 15 section markers, per month (tool-months with ≥30 specs) |
| Similarity | Cosine similarity for every pair of tools present in a month; monthly mean over pairs |
| Trend | Linear fit over the 10 months; 95% CI from 1,000 bootstrap replicates that resample specs within each tool-month |
| Agreement | Each pair's own trend and CI: up / down / unclear (CI includes 0) |
| Composition check | Mean over a **fixed set of 10 pairs** (5 tools) observed in every month from Dec 2025 |
| Convergence rule | Only if the CI is above zero **and** the per-pair trends agree |
| Sensitivity | Never-edited specs (`file_total_commits = 1`, plan failure mode 4); 14 markers without `has_user_scenarios`; Claude Code without slash-command, agent and template files (found in the heading check) |
| Kiro | Same comparison on the Kiro sample, sample-only and never pooled; rerun without the largest repositories (see below) |

## Results

**Preliminary answer: no template convergence.** The tools keep distinct structures. The main
evidence is that the per-pair trends point in different directions in every analysis (at least
5 pairs move apart). The average over a fixed set of pairs is flat in the main run but rises
slightly in two sensitivity runs (see below), so the honest summary is "no field-wide
convergence, with small mixed movements between individual tools".

### Template profiles (`docs/figures/rq3-profile-heatmap.png`)

| Tool | Typical sections (share of new specs) |
| --- | --- |
| OpenSpec | requirements 0.98, Gherkin-style scenarios 0.97, EARS "SHALL" 0.87; almost nothing else |
| Spec Kit | requirements 0.86, user stories 0.80, success criteria 0.73, edge cases 0.71, "(mandatory)" marker 0.58 |
| Kitty Specs | close to Spec Kit (requirements 0.87, success criteria 0.82, user scenarios 0.78) plus out of scope 0.49 |
| Agent OS | requirements 0.93, user stories 0.91, out of scope 0.89, overview 0.41 |
| Conductor | requirements 0.66, overview 0.64, acceptance criteria 0.60, out of scope 0.44 |
| Claude Code | low on every marker (max 0.25): free-form specs without a shared template; 506 of its 1,219 new files (42%) are slash commands, agent definitions or templates, not specs (heading check) |

### Trend in similarity (`docs/figures/rq3-mean-similarity.png`, `data/rq3/trend_summary.csv`)

| Analysis | Slope / month | 95% CI | Fixed-set slope | Fixed-set CI | Pairs up / down / unclear |
| --- | --- | --- | --- | --- | --- |
| Main (15 markers) | +0.0075 | [+0.0055, +0.0094] | +0.0029 (10 pairs) | [−0.0009, +0.0119] | 3 / 5 / 7 |
| Never-edited specs only | +0.0075 | [+0.0050, +0.0087] | +0.0030 (3 pairs) | [+0.0014, +0.0046] | 3 / 5 / 7 |
| 14 markers (no `has_user_scenarios`) | +0.0080 | [+0.0060, +0.0100] | +0.0029 (10 pairs) | [−0.0015, +0.0113] | 3 / 6 / 6 |
| Claude Code without command/agent/template files | +0.0073 | [+0.0047, +0.0087] | +0.0054 (6 pairs) | [+0.0034, +0.0072] | 2 / 5 / 8 |

The mean pairwise similarity rises from 0.475 (Sep 2025) to 0.555 (Jun 2026), but almost all of
the rise is one step between Nov 2025 (0.478, 3 tools) and Dec 2025 (0.555, 6 tools), exactly
when Conductor, Kitty Specs and Claude Code first reach 30 new specs per month. After that the
mean is flat (0.547–0.592). Over the fixed set of 10 pairs the CI includes zero.

Two sensitivity runs give a positive fixed-set CI, but over a smaller set of pairs, so they are not
directly comparable with the main fixed set:
- *Never-edited specs:* only 3 pairs stay in the fixed set (fewer tool-months reach 30 specs).
- *Claude Code cleaned:* without its 506 non-spec files, Claude Code drops below 30 new specs in
  some months, so the fixed set becomes the 6 pairs among Spec Kit, OpenSpec, Kitty Specs and
  Conductor. Their mean rises slightly (+0.0054/month), but within those 6 pairs two move closer
  (Kitty Specs–Conductor, OpenSpec–Kitty Specs), two move apart (Spec Kit–Kitty Specs,
  OpenSpec–Conductor) and two are unclear, including Spec Kit–OpenSpec. Only Spec Kit–Conductor
  changes verdict (up → unclear) compared with the main run.

So no analysis meets the plan's rule (CI above zero *and* per-pair trends agree).

### Per-pair trends (`docs/figures/rq3-pairwise-similarity.png`, `data/rq3/pair_trends.csv`)

- **Up (CI > 0):** Kitty Specs–Conductor (+0.0295), OpenSpec–Kitty Specs (+0.0264), Spec Kit–Conductor (+0.0030).
- **Down (CI < 0):** Spec Kit–Kitty Specs (−0.0323), Agent OS–Kitty Specs (−0.0236), OpenSpec–Agent OS (−0.0151),
  OpenSpec–Conductor (−0.0075), Spec Kit–Agent OS (−0.0069).
- **Unclear:** the other 7 pairs, including Spec Kit–OpenSpec, the two largest tools: they stay far apart
  (cosine 0.31–0.43) with no trend (−0.0006, CI [−0.0012, +0.0001]).

The most visible movement is **Kitty Specs drifting away from Spec Kit** (cosine 0.97–0.99 until
Mar 2026, then 0.83 from Apr 2026) and towards OpenSpec (0.32 → 0.43). It comes from a change in how
Spec Kitty writes specs (next section). Two of the three pairs that move closer and two of the five
that move apart involve Kitty Specs; without it, only Spec Kit–Conductor (+0.0030) moves closer.

### Kitty Specs drift (`data/rq3/kitty_specs_check*.csv`)

Kitty Specs is the Spec Kitty tool, which is derived from Spec Kit (its CLI is still called
`specify_cli`) and used Spec Kit's spec layout. The markers that move are the ones it shares with
Spec Kit:

| New Kitty Specs specs | Nov 2025 – Feb 2026 | Apr – Jun 2026 |
| --- | --- | --- |
| Specs (repositories) | 236 (24) | 391 (30) |
| User story headings | 92% | 14% |
| "(mandatory)" labels | 62% | 8% |
| Edge cases | 86% | 41% |
| User scenarios / requirements / success criteria | 96% / 97% / 97% | 76% / 90% / 81% |
| Cosine with Spec Kit (same months) | 0.99 | 0.84 |

Spec Kitty's template file (`spec-template.md`) kept all of these sections during the window
(`template_changes.csv`). What changed is the prompt that tells the AI agent how to write the spec.
Up to v2.1.3 (2026-03-27) the `specify` prompt says to write the spec "using the template structure"
of `spec-template.md`. From **v3.0.0 (2026-03-30)** it says "Do NOT try to read a template file. The
spec structure is defined in this prompt", and that prompt does not mention User Story headings.
The change shows up in April, right after the release, and in many repositories:
- the 274 Apr–Jun specs in the new mission-ID folders (`kitty-specs/<slug>-01KS8J32/`, 18
  repositories of 12 owners) have user stories in 9%;
- specs in the older numbered folders (`kitty-specs/055-<slug>/`) also drop, from 92% to 26%;
- one developer (`kentonium3`) goes from 98% user stories (102 specs before April) to 0% (75 after).

Caveats: Kitty Specs is small and concentrated. Spec Kitty's own repository (`Priivacy-ai/spec-kitty`)
writes 170 of the 391 Apr–Jun specs (43%), and the 3 largest repositories write 72%. The March dip
(user stories 50%) comes before the release, from one developer's three repositories (`KooshaPari`,
73 of 155 March specs) with their own structure. So the prompt change is the most likely
explanation, not a proven one.

For RQ3 this is a vendor effect inside one tool: Kitty Specs moves away from Spec Kit and, as a side
effect, closer to tools that do not use user stories (OpenSpec, Conductor). It is not tools moving
towards each other, so it does not count as convergence.

### Kiro sample (`docs/figures/rq3-kiro-sample.png`, `data/rq3/kiro_trend.csv`)

The plan runs Exp 3 on the 100 Kiro repositories of the official sample, reported as sample-only.
Kiro writes a spec as three files (`requirements.md`, `design.md`, `tasks.md`); `requirements.md`
is the counterpart of a `spec.md`, so only it is profiled. Dates come from each file's commit
history, as in RQ1 (96 repositories keep dated files; 5,373 new `requirements.md` files from
92 repositories fall in the window, 83–903 per month). The CI resamples Kiro *repositories*,
because files in one repository are alike; tool profiles are kept fixed.

- Kiro's profile: requirements 0.84, EARS "SHALL" 0.76, acceptance criteria 0.69, user stories 0.59;
  almost nothing else. It is most similar to **OpenSpec (0.65)** and Conductor (0.62), least to
  Kitty Specs (0.49) and Spec Kit (0.50).
- Against the fixed set of 5 tools (Dec 2025 – Jun 2026) Kiro's mean similarity rises
  (+0.0090/month, CI [+0.0032, +0.0126]). Per tool, only Claude Code is clearly up (+0.0129);
  the other 5 are unclear and none is down. The mean over all tools present, which mixes 3 and
  6 tools, shows no trend (+0.0027, CI [−0.0034, +0.0065]).
- Kiro's monthly profile jumps around (e.g. Gherkin 0.04 → 0.17 in Jun 2026) because a few
  repositories dominate some months (Sep 2025 has only 4; the 5 largest write 46% of Jan 2026).
- **Without the largest repositories** (`kiro_sensitivity_largest_repos.csv`): dropping the 1, 3, 5
  or 10 largest repositories, or leaving each of the 10 largest out in turn, the fixed-set rise holds
  in all 14 runs (+0.0075 to +0.0100/month, CI above zero in every run). The per-tool picture stays
  the same: Claude Code up (plus OpenSpec in one run), none down.
- So the rise is not caused by a few large repositories, but it rests on one tool (Claude Code,
  whose label is noisy, see the heading check). By our rule (per-tool trends must agree) it is not
  convergence, and it does not change the main answer.

## Official template changes (`data/rq3/template_changes.csv`)

**Spec Kit** (`github/spec-kit`, `templates/spec-template.md`, 8 commits). Changes inside the window
that touch section structure:
- 2025-10-04: guideline and checklist sections removed (no effect on the 15 markers);
- 2025-10-06: **"Success Criteria (mandatory)" added** → affects `has_success_criteria`;
- 2025-10-07: "Primary User Story / Acceptance Scenarios" replaced by "User Story 1..n (Priority)";
- 2026-03-23: "Assumptions" added (there is no marker for it).

**OpenSpec** (`Fission-AI/OpenSpec`). The spec format (ADDED/MODIFIED Requirements, `### Requirement:`,
`#### Scenario:` with WHEN/THEN) did not change during the window. On 2025-12-28 it moved from the
agent instructions into its own template file (`schemas/spec-driven/templates/spec.md`) without
changing structure. "Purpose" was added on 2026-07-23, after the crawl ended.

**Spec Kitty** (`spec-kitty/spec-kitty`, software-dev `spec-template.md` and the `specify` prompt).
The template uses Spec Kit's layout throughout the window; it adds sections without markers
(2026-02-26: Non-Functional Requirements, Constraints) and, on 2026-04-21, Domain Language and
Assumptions & Open Questions (`has_open_questions`). The change that matters is v3.0.0 (2026-03-30):
the `specify` prompt stops pointing the agent to the template file (see "Kitty Specs drift" above).

**Vendor effect** (`docs/figures/rq3-speckit-template-check.png`): Spec Kit's success-criteria share
goes 5.7% → 62.5% → 88.6% (Sep → Oct → Nov 2025), so users pick up template changes within about a
month. The share later falls to 60.6% by Jun 2026 (see the RQ1 write-up). Template changes can therefore move a tool's profile on their own,
which is why they are marked on the trend plot. None of them produced a jump in the cross-tool
mean: the Dec 2025 jump is explained by tools entering the average.

## Raw-spec heading inspection (`data/rq3/heading_inspection.md`)

We read the headings of 20 random new specs per tool (120 specs, raw Markdown from the full
release) and compared each marker with a keyword check on the headings or body. All 120 entries
in `heading_inspection.md` were read one by one, together with each file's path; the notes below
are the result (checked 2026-11-10).

**Markers**

- **Markers mostly match the headings:** 14 of 15 markers agree on ≥95% of the 120 specs
  (`heading_agreement.csv`).
- **`has_user_scenarios` also fires on "User Stories" headings** (agreement 83%). All 20 mismatches
  are specs with a "User Stories" heading and no "User Scenarios" heading: 16 Agent OS, 2 Spec Kit,
  1 Claude Code, 1 Kitty Specs. The marker equals `has_user_story` in 99.0% of all RQ3 specs, so the
  two markers count the same thing twice. Dropping it (14-marker run) does not change the conclusion.
- **`has_overview` is strict:** all 6 mismatches are "Summary" or "Executive Summary" headings,
  which the marker does not count.
- **`has_acceptance_criteria` is strict:** the 6 mismatches are "Acceptance Scenarios" (3, the
  older Spec Kit and Spec Kitty wording), a plain "Acceptance" heading (2) and "User Stories &
  Acceptance" (1). These are narrow definitions, not errors, but Spec Kit's own "Acceptance
  Scenarios" section is not counted as acceptance criteria.
- **`has_mandatory_marker`:** of the 3 mismatches, 2 are the `_(mandatory)_` form of the template
  marker (the official template writes `*(mandatory)*`; the underscore form most likely comes from a
  Markdown formatter), which the flag misses. The third is the word "(mandatory)" in ordinary text in
  a Conductor spec, where the flag is right and the keyword check is wrong.

**Tool labels** (rule used for "follows the template" in brackets)

- **OpenSpec 20/20** follow the format (`Requirement:` and `Scenario:` headings).
- **Kitty Specs 14/20** use the Spec Kit layout ("User Scenarios & Testing" section); the other 6
  are custom specs (for example Problem / Goal / Acceptance Criteria).
- **Agent OS 15/20** follow one of its two templates ("User Stories" and "Out of Scope"); one more
  is very close. The other 4 are free-form specs saved in the Agent OS folder.
- **Conductor 15/20** follow its template (Overview, Requirements, and Acceptance Criteria or Out of
  Scope); the other 5 use custom headings (Goal, Requirements, Success Criteria, ...).
- **Spec Kit 9/20** follow the template ("User Scenarios & Testing"); 3 more keep only the "Feature
  Specification" title. The other 8 are custom specs in Spec Kit's `specs/NNN-name/` folders, so the
  `speckit` label means "uses the Spec Kit folder layout" more than "uses the Spec Kit template".
- **Claude Code: 9 of 20 files are not specs.** 6 are `.claude/commands/spec.md` (the definition of a
  `/spec` slash command), 1 is an agent definition (`.claude/agents/spec.md`), 1 is an unfilled spec
  template and 1 is a skill configuration. The other 11 are free-form specs. Over all RQ3 data,
  506 of the 1,219 new `claude_code` files (42%) sit under `.claude/commands/`, `.claude/agents/` or
  a `templates/` folder. Removing them (sensitivity run above) leaves the per-pair picture almost
  unchanged, but the label is clearly noisy. This also affects the RQ1 and RQ2 counts for Claude Code.

## Limitations

- Ten months only, and the tool set changes over time (3 tools before Dec 2025), which is why the
  fixed-set check is needed.
- Markers are binary presence flags. They ignore section order, wording and content, and two of them
  (`has_user_story`, `has_user_scenarios`) are near duplicates.
- Profiles are weighted by the number of specs: OpenSpec has very large monthly counts (up to 65,611),
  but each tool counts once in the pairwise mean.
- Template changes are known only for Spec Kit, OpenSpec and Spec Kitty, not for Claude Code,
  Agent OS and Conductor. A tool's format can also change through its agent prompt, not only its
  template file (Spec Kitty 3.0).
- Kitty Specs is small and concentrated (3 repositories write 72% of its Apr–Jun 2026 specs).
- Kiro: 100 curated repositories, few per month, one file type (`requirements.md`); sample-only.
- Tool labels come from file paths: 42% of `claude_code` files are not specs, and 8 of 20 sampled
  `speckit` specs use their own structure inside Spec Kit's folder layout.

## Outputs

`data/rq3/`:

| File | Contents |
| --- | --- |
| `summary.json` | Input counts, eligible tools, main trend results, versions |
| `eligibility.csv` | Months with ≥30 new specs per tool, eligibility flag |
| `new_specs_per_tool_month.csv` | New specs per tool and month |
| `monthly_profiles.csv` | **Monthly template profiles** (15 marker shares per tool-month) |
| `pairwise_similarity.csv` | **Cosine similarity** per month and tool pair |
| `mean_similarity*.csv` | Monthly mean similarity + bootstrap bands (main, never-edited, 14 markers, Claude Code cleaned) |
| `trend_summary.csv` | **Slopes and 95% bootstrap CIs** (all tools and fixed set) for each analysis |
| `pair_trends.csv` | Per-pair slopes, CIs and direction |
| `template_changes.csv` | **Official Spec Kit / OpenSpec / Spec Kitty template changes** from Git history (hand-curated) |
| `kitty_specs_check.csv`, `kitty_specs_check_summary.csv` | Kitty Specs by month and folder format: moved markers, repository concentration, cosine with Spec Kit |
| `heading_sample.csv` | The 120 specs sampled for the heading check |
| `heading_inspection.md/.csv` | **Headings of the 20 raw specs per tool** + marker flags |
| `heading_agreement*.csv` | Marker vs. heading keyword agreement |
| `kiro_summary.json` | Kiro sample counts, source hashes, main results |
| `kiro_files_per_kind_month.csv`, `kiro_monthly_profiles.csv` | Kiro files and profiles per month |
| `kiro_similarity.csv`, `kiro_trend.csv` | Kiro vs. each tool: monthly cosine, trends and CIs |
| `kiro_sensitivity_largest_repos.csv` | Kiro trends without the largest repositories (14 runs) |

`docs/figures/`: `rq3-mean-similarity.png` (trend plot), `rq3-pairwise-similarity.png`,
`rq3-profile-heatmap.png`, `rq3-speckit-template-check.png`, `rq3-kiro-sample.png`.

Report section for the team report (methodology, results, figure, sensitivity table, RQ3
threats): [`docs/report/rq3.tex`](report/rq3.tex).

## Next steps for the final report

1. Use the fixed-set and per-pair results as the main RQ3 evidence; report the all-tools slope only
   with the composition caveat.
2. Done: Spec Kitty template and prompt history ("Kitty Specs drift" above). The 2026 drop in
   Spec Kit's success-criteria share is explained in the RQ1 write-up (team decision 2026-12-09),
   using the template-check evidence here.
3. Optional: each pair's slope before and after the Spec Kit Oct 2025 changes.
4. Done: the Kiro rise survives dropping the largest repositories (above).
5. Decided 2026-12-09: keep the plan's path-based `claude_code` definition for the main results and
   report the run without `.claude/commands/`, `.claude/agents/` and `templates/` files as a
   sensitivity analysis in all three RQs (RQ3 already has it; RQ1 and RQ2 rerun by their owners).

---

## Draft text for the midterm report

**Methodology – RQ3.** For each of the six tools with at least 30 new specs in at least 6 of the
10 months, we build a monthly *template profile*: the share of that tool's new specs (first commit
in the month) containing each of SpecMine's 15 binary section markers. We compute the cosine
similarity between every pair of tool profiles in each month (tool-months with ≥30 specs) and fit a
linear trend to the monthly mean. A 95% confidence interval comes from 1,000 bootstrap replicates
that resample specs within each tool-month. Because the set of qualifying tools changes over time,
we also fit the trend over a fixed set of 10 pairs observed in every month from December 2025, and
report each pair's own trend. We call the templates converging only if the interval is above zero
and the per-pair trends agree. Official template-change dates for Spec Kit and OpenSpec come from
their Git histories, and we validated the markers by reading the headings of 20 random specs per
tool. We repeat the comparison for the 100 Kiro repositories of the official sample
(`requirements.md` files, repository bootstrap), reported separately.

**Preliminary results – RQ3.** The mean pairwise similarity rises from 0.475 in September 2025 to
0.555 in June 2026 (slope +0.0075/month, 95% CI [+0.0055, +0.0094]). However, the increase occurs in
a single step in December 2025, when three more tools first reach 30 new specs per month. Over a
fixed set of 10 tool pairs the slope is +0.0029/month with a CI of [−0.0009, +0.0119], and the
per-pair trends disagree (3 increasing, 5 decreasing, 7 unclear). Spec Kit and OpenSpec, the two
largest tools, remain dissimilar (cosine 0.31–0.43) with no trend. Under our criterion we therefore
find no evidence that tool templates converge within the window; the tools keep distinct structures.
Vendor changes do shape individual tools: after Spec Kit added a Success Criteria section on
6 October 2025, the share of new Spec Kit specs with that section rose from 5.7% to 88.6% within two
months. The heading check confirmed 14 of the 15 markers (≥95% agreement); `has_user_scenarios`
duplicates `has_user_story` in 99% of specs, and 42% of the files labeled `claude_code` are slash
commands, agent definitions or templates rather than specs. In sensitivity runs (never-edited specs,
14 markers, Claude Code without those files) the per-pair trends still disagree, although the
average over a smaller fixed set of pairs rises slightly in two of them, so the conclusion is
unchanged under our criterion. In the Kiro sample,
`requirements.md` files are closest to OpenSpec (cosine 0.65); their similarity to a fixed set of
five tools rises slightly (+0.0090/month, CI [+0.0032, +0.0126]), but only one of six per-tool trends
is clearly positive, so this sample-only result does not indicate convergence either.
