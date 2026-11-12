# RQ1: interpretation and research parallels

## Answer supported by the prepared main dataset

From September 2025 through June 2026, the filtered SpecMine snapshot contains
**21,693 first observed repository–tool adoptions in 21,495 repositories**.
Monthly new pairs rise from **665** in September to **3,349** in May, before
falling to **3,125** in June. This describes the captured, eligible artifacts;
it is not an estimate of the fraction of all repositories adopting SDD.

Spec Kit leads monthly new adoption through February. OpenSpec first overtakes
it in **March 2026 (1,260 versus 1,179 new pairs)** and remains ahead through
June. Spec Kit contributes **10,271** window adoptions versus OpenSpec's
**8,406**, so the monthly crossover does not mean OpenSpec leads cumulative
window adoption. In September, Spec Kit accounts for **90.53%** of new pairs
and OpenSpec **1.05%**; in June their shares are **32.74%** and **52.58%**.
Spec Kit's September-to-June absolute count nevertheless increases from
602 to 1,023. Falling relative share is not equivalent to falling absolute
adoption.

These counts come from the committed pair data, independently reconciled to
`data/processed/summary_by_month.csv`. See [the generated results](rq1-results.md)
for complete tool-by-month tables, cumulative curves, and reproduction commands.

## Connecting prior work to the evidence

The parallels below provide interpretation and measurement guidance. None is
a causal test of why a particular tool gained adoption. Sources were accessed
November 10, 2026; fuller provenance and qualifications are in the
[background review](rq1-background.md).

| Prior work or documented practice | Connection to our data | Supported inference and boundary |
| --- | --- | --- |
| [Spec Kit](https://github.com/github/spec-kit) and [OpenSpec](https://github.com/Fission-AI/OpenSpec) prescribe persistent requirements/planning artifacts around agent implementation. | Their path-attributed artifact families dominate observed new pairs (18,677 of 21,693; 86.10%). OpenSpec gains monthly share. | Structured artifact workflows are prominent among this census's observed adopters. The dataset does not establish that one workflow is easier, better, or responsible for the share change. Current documentation is not historical release evidence. |
| [Cucumber's Gherkin reference](https://cucumber.io/docs/gherkin/reference/) links behavior examples to executable steps. | SDD specs also express intended behavior, but RQ1 uses commit dates and tool labels, not executable acceptance checks. | SDD has a conceptual connection to established behavior specification. Adoption counts cannot demonstrate executable coverage, formal correctness, or improved requirements quality. |
| [Agarwal et al., *Spec-Driven Development as Prescribed and as Practiced*, v4](https://arxiv.org/abs/2608.25202v4) studies selective use and spec maintenance challenges. | Our earliest-commit measure records entry; cumulative adoption never subtracts inactivity. | First adoption and sustained practice need separate measures. This same-author research supplies context, not independent confirmation of our corpus counts or evidence of abandonment. |
| [Chatlatanagulchai et al., *Agent READMEs*](https://arxiv.org/abs/2511.12884) examines evolving agent context files. | Spec files are another persistent agent-facing artifact, but feature specs and general repository instructions serve different purposes. | A future lifecycle analysis could examine updates after entry. The studies' prevalence numbers and file categories must not be pooled. |
| [Gloaguen et al., *Evaluating AGENTS.md*, v3](https://arxiv.org/abs/2602.11988v3) evaluates context files on task outcomes and costs. | Our dataset measures artifact adoption, without task success, development time, or inference cost outcomes. | Popularity is distinct from effectiveness. This adjacent experiment does not evaluate the SDD tools in RQ1. |
| [Kalliamvakou et al., *The Promises and Perils of Mining GitHub*](https://kblincoe.github.io/publications/2014_MSR_Promises_Perils.pdf) explains limitations of repository traces as representations of development. | Caffeine inclusion adds 13,749 pairs and changes the aggregate temporal pattern; template and path rules also define eligibility. | What counts as a repository/tool adoption materially affects the answer. Explicit eligibility and sensitivity analyses are necessary; a filtered public snapshot is not a population survey. |

## Robustness changes the wording of the answer

Including caffeine yields **35,442** window pairs. Its **6,589 February** and
**6,336 March** adoptions account for 12,925 of its 13,749 window pairs
(**94.01%**). The inclusive monthly total peaks in **March (9,269)** rather
than May. Thus, the overall temporal shape depends strongly on whether this
artifact family belongs in the target population. All non-caffeine monthly
counts are unchanged in the supplied sensitivity data, preserving the
OpenSpec-versus-Spec-Kit crossover, although shares use a different denominator.
The report's reason for excluding caffeine is a design choice; these counts do
not independently prove that every caffeine repository is an auto-generated app.

Excluding ambiguous cross-tool content ties reduces window pairs by **12**
(**0.055%**), from 21,693 to 21,681. The Spec Kit and OpenSpec counts are
unchanged. The leading-tool comparison is robust to this particular tie rule;
this does not validate every tool attribution or eliminate copying bias.

Only **98** eligible pairs precede September 2025. Adding them to the window
cohort gives **21,791** observed adoptions through June. The all-date prepared
file contains **22,604**, including **813 July pairs** that must not enter the
June cumulative endpoint. None of these cumulative measures counts active use.

An additional [timestamp quality audit](rq1-verification.md) found 13 files
whose first timestamp is later than their last timestamp. Excluding those files
and rebuilding pairs removes one April Spec Kit adoption within the window;
the crossover, monthly leadership, and peak month remain unchanged. This is an
exploratory sensitivity check, not a change to the primary filtering rules.

## Remaining limits and follow-up

The main analysis uses the full prepared release, while Kiro must remain a
separate selected-sample result. See the results document for its extraction,
coverage, and limitations. Differences between the Kiro sample and the main
corpus are not comparable estimates of popularity.

The first retained spec commit can differ from actual tool installation because
of imported history, copied artifacts, or missing/deleted files. The census is
conditioned on public discoverable paths and does not supply a denominator of
all possible adopters. Tool labels identify artifact conventions rather than
which agent executed work. June's decline is an observed monthly difference,
not a forecast or proof of an ecosystem slowdown.

A stronger explanation for the crossover would require dated releases or
workflow changes, repository-level inspection, and a design capable of
separating those effects from exposure and changing corpus composition. Actual
replacement requires the project's separate RQ2 analysis. Template convergence
requires RQ3's content analysis. Neither should be inferred from these curves.
