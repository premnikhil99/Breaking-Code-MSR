# Final report (LaTeX)

| File | Contents | Owner |
| --- | --- | --- |
| `main.tex` | Title, abstract, introduction, background, discussion, conclusion; inputs the files below | all (first draft: Prem) |
| `data.tex` | Dataset and shared data preparation (filtering table) | Druthi (draft to revise) |
| `rq1.tex` | RQ1 approach, results, figure | Hetansh |
| `rq2.tex` | RQ2 approach, results, figure, sensitivity table, threats | Young |
| `rq3.tex` | RQ3 approach, results, figure, sensitivity table, threats | Prem |
| `threats.tex` | Threats shared by all RQs | Druthi (draft to revise) |
| `references.bib` | Bibliography | all |

Each RQ file is input under its own section (`\section{RQ1: ...}` in `main.tex`)
and uses `\subsection{Approach}` and `\subsection{Results}`.

## Compile

From this folder (needs a TeX distribution):

```bash
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

Figures are referenced as `figures/<name>` and found in `docs/figures/`.

## Overleaf

Upload `main.tex`, `data.tex`, `rq1.tex`, `rq2.tex`, `rq3.tex`, `threats.tex`
and `references.bib`, plus a `figures/` folder with `rq1-cumulative-and-share.png`,
`rq2-report.pdf` and `rq3-mean-similarity.png` from `docs/figures/`.
