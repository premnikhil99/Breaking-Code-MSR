# RQ1 analysis plan

## Question and deliverables

The [CS 520 project plan](../CS_520_Report.pdf), page 1, asks:
**“How does monthly adoption of each SDD tool change over time?”**
Exp 1 specifies monthly new repository–tool pairs, cumulative adoption, and each
tool's share of new adoption, with attention to Spec Kit and OpenSpec. The fixed
window is September 2025–June 2026 (ten complete months). This document records
the implementation plan on November 10, 2026; it is not a preregistration made
before seeing the existing feasibility results.

Deliver a reproducible analysis script, machine-readable tables, shareable
figures, a source-backed background review, and an RQ1 narrative distinguishing
observations from explanations. RQ2 switching and RQ3 template convergence are
outside this analysis. Their results cannot be inferred from changing adoption
shares.

## Execution steps

1. **Audit the inputs.** Read the report, preparation code, README, filtering
   counts, and pinned-source metadata. Confirm pair uniqueness, dates, and
   earliest retained file timestamps. Recompute monthly aggregates from pairs
   and compare with the collaborator's summaries. Use the committed prepared
   data; rerun remote preparation only if a material discrepancy requires it.
2. **Research what SDD means.** Read primary documentation for Spec Kit,
   OpenSpec, and Kiro, plus relevant requirements-engineering and agent research.
   Explain how requirements, designs, tasks, implementation, and verification
   relate; distinguish tool workflows from instruction files and mere file
   presence. Record citations, access dates, and which claims each source
   supports. Current documentation need not describe historical versions.
3. **Compute the primary measures.** Construct a zero-filled tool × month grid.
   Count each repository once per tool at its earliest retained first-commit
   date. Compute monthly shares using all eligible new pairs that month. Report
   cumulative adoption within the window separately from cumulative observed
   adoption including a pre-window baseline. Report all tools, not only leaders.
4. **Assess robustness and coverage.** Repeat monthly comparisons using the
   prepared caffeine-inclusive and ambiguous-tie-exclusion datasets. Quantify
   changes in totals, shares, and leadership. Check the PDF's separate Kiro
   sample requirement against available authoritative inputs; analyze it only
   as a separate sample, or document the missing input and remaining step.
5. **Verify independently.** A separate code reviewer checks denominators,
   cumulative baselines, calendar boundaries, zero filling, sensitivity
   interpretations, and agreement between files, prose, and plots. Resolve
   material findings and rerun affected checks.
6. **Synthesize.** Connect observed patterns to the literature through an
   explicit evidence chain: source claim → measurable implication → observed
   result → limits. Distinguish descriptive parallels from tested mechanisms.
   Include a concise answer suitable for the final report and a list of
   unresolved work.

## Measurement contract

- Unit: `(repo_name, spec_tool)`, not files, developers, organizations, or active
  installations. A repository can contribute more than one tool adoption.
- Proxy: earliest first-commit timestamp among retained, tool-attributed specs.
  Imported histories, copied templates, deleted files, and discovery coverage
  may affect this proxy.
- Retain the preparation pipeline's filters and deduplication rules. Do not
  change them to produce a preferred pattern. Treat caffeine inclusion and
  tie exclusion as explicit alternatives.
- Monthly share = new pairs for one tool / new pairs for all included tools.
  It is a within-snapshot share, not a population market share.
- Cumulative counts measure ever-observed adoption, not retained or active use.
- No forecasts, causal launch effects, abandonment estimates, or claims of
  switching based on these ten monthly bins. Confidence intervals would need
  a justified sampling model; descriptive counts alone do not supply one.
- Do not pool the Kiro sample with the full main release.

## Collaborative outputs

- [Background and sources](rq1-background.md)
- [Results and reproduction instructions](rq1-results.md)
- [Research parallels and interpretation](rq1-synthesis.md)
- [Verification notes](rq1-verification.md)
- Analysis: `scripts/analyze_rq1.py`; generated tables: `data/rq1/`;
  figures: `docs/figures/`.

## Completion criteria

All ten months and all eligible tool labels are represented; totals reconcile
with prepared pairs; shares sum to one for nonempty months; cumulative curves
reconcile to their stated baselines; sensitivity effects are quantified;
citations support the background claims; and limitations and any missing Kiro
sample work are explicit. No result is presented as evidence about all software
repositories or about developer productivity.
