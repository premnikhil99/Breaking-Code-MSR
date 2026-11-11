# RQ1 — four-slide presentation draft

**How does monthly adoption of each SDD tool change over time?**

Each image below is one 16:9 slide, ready to insert into PowerPoint. The text inside the images is the proposed slide content.

## Slide 1 · What are we measuring?

![Study scope: 21,693 repository–tool adoptions across 21,495 repositories and 16 tool labels. One repository can adopt multiple tools.](figures/rq1-slides/01-question-and-measure.png)

## Slide 2 · How does adoption change over time?

![Monthly adoption by Spec Kit, OpenSpec, and the other 14 tool labels combined; total adoption peaks in May.](figures/rq1-slides/02-monthly-growth.png)

## Slide 3 · Which tools gain share?

![OpenSpec overtakes Spec Kit in monthly new-adoption share in March, but Spec Kit retains the larger ten-month cumulative total.](figures/rq1-slides/03-changing-leadership.png)

## Slide 4 · How robust is the finding?

![Including Caffeine changes the overall peak to March, but preserves the OpenSpec versus Spec Kit crossover. Kiro is kept separate, and adoption does not establish effectiveness.](figures/rq1-slides/04-robustness-and-limits.png)

---

### Supporting material — not an extra slide

- **Data:** full pinned SpecMine release, September 2025–June 2026; prepared and verified locally. [Dataset source](https://huggingface.co/datasets/ShyAgarwal/specmine/tree/ca682c69725fd476cd8a44bf39f1a4ba6969e67c).
- **Scope:** the main analysis follows the PDF's caffeine exclusion and other preparation rules. Kiro's selected sample has 100 repositories, 96 with dated histories, and 91 first observed adoptions during the study period.
- **All-tool detail:** [monthly counts and shares](../data/rq1/monthly_primary.csv), [tool totals](../data/rq1/tool_summary.csv). “Other 14” is only a chart grouping; every tool is measured separately.
- **Methods and checks:** [results](rq1-results.md), [independent verification](rq1-verification.md).
- **Background:** [SDD explanation and citations](rq1-background.md), [research parallels](rq1-synthesis.md).
- **Editable graphics:** matching SVG files are in [the slide image folder](figures/rq1-slides/). PNGs are 2400 × 1350 pixels.
- **Rebuild:** after installing `requirements-rq1.txt`, run `.venv/bin/python scripts/plot_rq1_slides.py`. Run `scripts/analyze_rq1.py` first only if regenerating the underlying analysis tables.
