#!/usr/bin/env python3
"""RQ3: template convergence. Do the section structures of specs from
different SDD tools become more similar over time?

Input:  data/processed/cleaned_spec_files_all_time.parquet (prepare_specmine.py;
        the 15 section markers are already joined)
Output: data/rq3/*.csv, data/rq3/summary.json, docs/figures/rq3-*.png

Steps (project plan, Exp 3):
  1. New specs = cleaned specs whose first commit falls in Sep 2025 - Jun 2026.
  2. Eligible tools: >= 30 new specs in >= 6 of the 10 months.
  3. Template profile = share of a tool's new specs with each of the 15 binary
     section markers, per month (only tool-months with >= 30 new specs).
  4. Cosine similarity between every pair of tool profiles each month, and the
     monthly mean over pairs.
  5. Linear trend of the monthly mean + 95% bootstrap CI (resampling specs
     within each tool-month). Per-pair trends with their own CIs, and the mean
     over a fixed set of pairs (composition check).
  6. Sensitivity: never-edited specs (plan failure mode 4), 14 markers
     (has_user_scenarios duplicates has_user_story, see the heading check), and
     claude_code without slash-command / agent / template files (heading check).

Run from the repository root: python scripts/rq3_template_convergence.py
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------- config
ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "data/processed/cleaned_spec_files_all_time.parquet"
OUT = ROOT / "data/rq3"
FIG = ROOT / "docs/figures"

CRAWL_END = pd.Timestamp("2026-07-11")       # inclusive, same as prepare_specmine.py
WINDOW = (pd.Period("2025-09", "M"), pd.Period("2026-06", "M"))
MIN_SPECS = 30          # tool-month included only with >= 30 new specs
MIN_MONTHS = 6          # tool eligible if >= 30 new specs in >= 6 of 10 months
PLAN_TOOLS = ["speckit", "openspec", "claude_code", "agent_os", "kitty_specs", "conductor"]
MARKERS = ["has_ears", "has_gherkin", "has_user_story", "has_requirements",
           "has_acceptance_criteria", "has_user_scenarios", "has_non_goals",
           "has_out_of_scope", "has_overview", "has_success_criteria",
           "has_edge_cases", "has_open_questions", "has_dependencies",
           "has_purpose", "has_mandatory_marker"]          # 15 markers (SpecMine paper, App. D)
FIXED_START = pd.Period("2025-12", "M")   # composition check: same pairs in every month from here on
# claude_code files that are instructions for Claude rather than specs (heading check):
# slash commands, agent definitions, and spec templates
NON_SPEC_PATHS = r"\.claude/(?:commands|agents)/|(?:^|/)templates?/"
B = 1000                # bootstrap replicates
SEED = 520

# official template changes (data/rq3/template_changes.csv); drawn on the plots
TEMPLATE_CHANGES = [
    ("2025-10-06", "Spec Kit: + Success Criteria"),
    ("2025-10-07", "Spec Kit: User Story 1..n"),
    ("2026-03-23", "Spec Kit: + Assumptions"),
]

# chart style (reference palette, light mode)
BLUE, BLUE_LIGHT, ORANGE = "#2a78d6", "#cde2fb", "#eb6834"
INK, INK_2, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK_2,
    "xtick.color": INK_2, "ytick.color": INK_2, "axes.titlecolor": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 200,
})


# ---------------------------------------------------------------- 1. input
def load_specs():
    """Cleaned spec files with the 15 markers, a naive-UTC `first` timestamp and `month`.

    Rows without a spec_content_features record (markers NULL, 247 in the
    current source) are dropped.
    """
    cols = ["file_url_sha16", "repo_name", "spec_tool", "file_path", "file_first_commit_at",
            "file_total_commits"] + MARKERS
    sf = pd.read_parquet(SPECS, columns=cols)
    counts = {"cleaned_spec_files": len(sf),
              "repository_tool_pairs": int(sf.groupby(["repo_name", "spec_tool"]).ngroups)}
    sf = sf.dropna(subset=MARKERS)
    sf[MARKERS] = sf[MARKERS].astype(int)
    counts["spec_files_with_markers"] = len(sf)
    sf["first"] = pd.to_datetime(sf.file_first_commit_at, utc=True).dt.tz_localize(None)
    sf["month"] = sf["first"].dt.to_period("M")
    return sf, counts


# ---------------------------------------------------------------- helpers
def tool_month_groups(specs, markers=MARKERS):
    """{(tool, month): (unique marker patterns k x 15, counts k, n)}.

    Storing unique 0/1 patterns with their counts makes resampling specs
    exactly equivalent to a multinomial draw over patterns (fast).
    """
    bits = 1 << np.arange(len(markers))
    groups = {}
    for (tool, month), g in specs.groupby(["spec_tool", "month"]):
        codes = g[markers].to_numpy(dtype=np.int64) @ bits
        uniq, cnt = np.unique(codes, return_counts=True)
        pat = ((uniq[:, None] >> np.arange(len(markers))) & 1).astype(float)
        groups[(tool, month)] = (pat, cnt, int(cnt.sum()))
    return groups


def cosine(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return float(a @ b / (na * nb)) if na and nb else np.nan


def similarity_tables(shares, ns, tools, months):
    """Pairwise cosine per month (tools with >= MIN_SPECS) and monthly mean."""
    rows = []
    for m in months:
        present = [t for t in tools if ns.get((t, m), 0) >= MIN_SPECS]
        for a, b in combinations(present, 2):
            rows.append((m, a, b, cosine(shares[(a, m)], shares[(b, m)])))
    pw = pd.DataFrame(rows, columns=["month", "tool_a", "tool_b", "cosine"])
    mean = pw.groupby("month").agg(n_pairs=("cosine", "size"), mean_cosine=("cosine", "mean"))
    mean["n_tools"] = [sum(ns.get((t, m), 0) >= MIN_SPECS for t in tools) for m in mean.index]
    return pw, mean.reindex(months)


def slope(x, y):
    ok = ~np.isnan(y)
    return np.polyfit(x[ok], y[ok], 1)[0] if ok.sum() >= 3 else np.nan


def analyse(specs, tools, months, label, rng, markers=MARKERS):
    groups = tool_month_groups(specs, markers)
    shares = {k: (cnt @ pat) / n for k, (pat, cnt, n) in groups.items()}
    ns = {k: n for k, (_, _, n) in groups.items()}
    pw, mean = similarity_tables(shares, ns, tools, months)
    x = np.arange(len(months), dtype=float)
    obs_slope = slope(x, mean.mean_cosine.to_numpy())

    pairs = sorted({(a, b) for a, b in zip(pw.tool_a, pw.tool_b)})

    def pair_series(table):
        """{pair: cosine per month (NaN where the pair is not observed)}."""
        wide = table.pivot_table(index="month", columns=["tool_a", "tool_b"], values="cosine").reindex(months)
        return {p: wide[p].to_numpy() if p in wide else np.full(len(months), np.nan) for p in pairs}

    obs_series = pair_series(pw)
    obs_pair = {p: slope(x, s) for p, s in obs_series.items()}

    # composition check: the mean over a FIXED set of pairs (observed in every
    # month from FIXED_START), so tools entering/leaving cannot move the mean
    fixed_idx = np.array([m >= FIXED_START for m in months])
    fixed_pairs = [p for p, s in obs_series.items() if not np.isnan(s[fixed_idx]).any()]
    xf = np.arange(fixed_idx.sum(), dtype=float)

    def fixed_mean(series):
        return np.nanmean(np.array([series[p][fixed_idx] for p in fixed_pairs]), axis=0)

    obs_fixed = fixed_mean(obs_series)

    boot_slope, boot_pair, boot_mean, boot_fixed, boot_fixed_mean = [], {p: [] for p in pairs}, [], [], []
    for _ in range(B):
        bs = {k: (rng.multinomial(n, cnt / n) @ pat) / n for k, (pat, cnt, n) in groups.items()}
        bpw, bmean = similarity_tables(bs, ns, tools, months)
        boot_slope.append(slope(x, bmean.mean_cosine.to_numpy()))
        boot_mean.append(bmean.mean_cosine.to_numpy())
        bseries = pair_series(bpw)
        for p, s in bseries.items():
            boot_pair[p].append(slope(x, s))
        bf = fixed_mean(bseries)
        boot_fixed.append(slope(xf, bf))
        boot_fixed_mean.append(bf)

    lo, hi = np.nanpercentile(boot_slope, [2.5, 97.5])
    flo, fhi = np.nanpercentile(boot_fixed, [2.5, 97.5])
    mean["fixed_set_mean"] = np.nan
    mean.loc[mean.index[fixed_idx], "fixed_set_mean"] = obs_fixed
    bfm = np.array(boot_fixed_mean)
    mean["fixed_lo"], mean["fixed_hi"] = np.nan, np.nan
    mean.loc[mean.index[fixed_idx], "fixed_lo"] = np.nanpercentile(bfm, 2.5, axis=0)
    mean.loc[mean.index[fixed_idx], "fixed_hi"] = np.nanpercentile(bfm, 97.5, axis=0)
    bm = np.array(boot_mean)
    mean["boot_lo"], mean["boot_hi"] = np.nanpercentile(bm, 2.5, axis=0), np.nanpercentile(bm, 97.5, axis=0)
    trend = dict(analysis=label, n_specs=len(specs), n_months=int(mean.mean_cosine.notna().sum()),
                 slope_per_month=obs_slope, ci_lo=lo, ci_hi=hi, bootstrap_reps=B,
                 first_month_mean=mean.mean_cosine.iloc[0], last_month_mean=mean.mean_cosine.iloc[-1],
                 fixed_set_from=str(FIXED_START), fixed_set_pairs=len(fixed_pairs),
                 fixed_set_slope=slope(xf, obs_fixed), fixed_ci_lo=flo, fixed_ci_hi=fhi,
                 pairs_up=0, pairs_down=0, pairs_unclear=0)
    pair_rows = []
    for p in pairs:
        plo, phi = np.nanpercentile(boot_pair[p], [2.5, 97.5])
        n_m = int(np.sum(~np.isnan(obs_series[p])))
        verdict = "up" if plo > 0 else ("down" if phi < 0 else "unclear")
        pair_rows.append((label, p[0], p[1], n_m, obs_pair[p], plo, phi, verdict))
    pair_df = pd.DataFrame(pair_rows, columns=["analysis", "tool_a", "tool_b", "n_months",
                                               "slope_per_month", "ci_lo", "ci_hi", "direction"])
    pair_df["in_fixed_set"] = [(a, b) in fixed_pairs for a, b in zip(pair_df.tool_a, pair_df.tool_b)]
    for d in ("up", "down", "unclear"):
        trend[f"pairs_{d}"] = int((pair_df.direction == d).sum())
    return groups, shares, ns, pw, mean, trend, pair_df


def window_specs(sf):
    """New specs: first commit in the analysis window."""
    return sf[(sf.month >= WINDOW[0]) & (sf.month <= WINDOW[1])]


def eligible_tools(specs, months):
    cnt = specs.groupby(["spec_tool", "month"]).size().unstack(fill_value=0).reindex(columns=months, fill_value=0)
    elig = pd.DataFrame({"specs_in_window": cnt.sum(axis=1),
                         "months_with_30plus": (cnt >= MIN_SPECS).sum(axis=1)})
    elig["eligible"] = elig.months_with_30plus >= MIN_MONTHS
    tools = elig.index[elig.eligible].tolist()
    tools = [t for t in PLAN_TOOLS if t in tools] + [t for t in tools if t not in PLAN_TOOLS]
    return tools, cnt, elig


# ---------------------------------------------------------------- 2-6. main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    sf, counts = load_specs()
    print("input:", counts)

    specs = window_specs(sf)
    months = list(pd.period_range(*WINDOW, freq="M"))
    tools, cnt, elig = eligible_tools(specs, months)
    elig.sort_values("months_with_30plus", ascending=False).to_csv(OUT / "eligibility.csv")
    print("eligible tools:", tools, "| matches plan:", sorted(tools) == sorted(PLAN_TOOLS))
    cnt.loc[tools].to_csv(OUT / "new_specs_per_tool_month.csv")

    rq3 = specs[specs.spec_tool.isin(tools)]
    groups, shares, ns, pw, mean, trend, pair_df = analyse(rq3, tools, months, "main", rng)

    # monthly template profiles (all tool-months, flag the ones used)
    prof = pd.DataFrame([{"tool": t, "month": str(m), "n_specs": ns[(t, m)],
                          "used_in_similarity": ns[(t, m)] >= MIN_SPECS,
                          **dict(zip(MARKERS, np.round(shares[(t, m)], 4)))}
                         for t in tools for m in months if (t, m) in ns])
    prof.to_csv(OUT / "monthly_profiles.csv", index=False)
    pw.assign(month=pw.month.astype(str), cosine=pw.cosine.round(4)).to_csv(OUT / "pairwise_similarity.csv", index=False)
    mean.round(4).rename_axis("month").to_csv(OUT / "mean_similarity.csv")

    # sensitivity: never-edited specs only
    ne = rq3[rq3.file_total_commits <= 1]
    _, _, _, _, mean_ne, trend_ne, pair_ne = analyse(ne, tools, months, "never_edited", rng)
    mean_ne.round(4).rename_axis("month").to_csv(OUT / "mean_similarity_never_edited.csv")

    # sensitivity: has_user_scenarios largely duplicates has_user_story (heading check)
    same = float((rq3.has_user_story == rq3.has_user_scenarios).mean())
    print(f"has_user_story == has_user_scenarios in {same:.1%} of RQ3 specs")
    m14 = [m for m in MARKERS if m != "has_user_scenarios"]
    _, _, _, _, mean_14, trend_14, pair_14 = analyse(rq3, tools, months, "14_markers_no_user_scenarios", rng, m14)
    mean_14.round(4).rename_axis("month").to_csv(OUT / "mean_similarity_14_markers.csv")

    # sensitivity: the heading check found that many claude_code "specs" are
    # instructions for Claude (slash commands, agent definitions, templates)
    is_cc = rq3.spec_tool == "claude_code"
    cc_noise = is_cc & rq3.file_path.str.contains(NON_SPEC_PATHS, regex=True)
    print(f"claude_code files under commands/agents/templates: {int(cc_noise.sum()):,} of {int(is_cc.sum()):,}")
    _, _, _, _, mean_cc, trend_cc, pair_cc = analyse(rq3[~cc_noise], tools, months,
                                                     "claude_code_without_commands_templates", rng)
    mean_cc.round(4).rename_axis("month").to_csv(OUT / "mean_similarity_claude_code_cleaned.csv")

    trends = pd.DataFrame([trend, trend_ne, trend_14, trend_cc])
    trends.round(6).to_csv(OUT / "trend_summary.csv", index=False)
    pairs_all = pd.concat([pair_df, pair_ne, pair_14, pair_cc])
    pairs_all.round(6).to_csv(OUT / "pair_trends.csv", index=False)
    print(trends.round(4).to_string(index=False))
    print(pair_df.round(4).to_string(index=False))

    def r(v):
        return round(float(v), 4)

    summary = dict(
        input=str(SPECS.relative_to(ROOT)), **counts,
        window=[str(WINDOW[0]), str(WINDOW[1])], min_specs_per_tool_month=MIN_SPECS,
        min_months=MIN_MONTHS, new_specs_eligible_tools=len(rq3), eligible_tools=tools,
        eligible_tools_match_plan=sorted(tools) == sorted(PLAN_TOOLS),
        bootstrap_reps=B, seed=SEED,
        main=dict(slope=r(trend["slope_per_month"]), ci=[r(trend["ci_lo"]), r(trend["ci_hi"])],
                  first_month_mean=r(trend["first_month_mean"]), last_month_mean=r(trend["last_month_mean"]),
                  fixed_set_pairs=trend["fixed_set_pairs"], fixed_set_from=trend["fixed_set_from"],
                  fixed_set_slope=r(trend["fixed_set_slope"]),
                  fixed_set_ci=[r(trend["fixed_ci_lo"]), r(trend["fixed_ci_hi"])],
                  pairs_up=trend["pairs_up"], pairs_down=trend["pairs_down"], pairs_unclear=trend["pairs_unclear"]),
        user_story_equals_user_scenarios_share=round(same, 4),
        claude_code_new_specs=int(is_cc.sum()), claude_code_command_agent_template_files=int(cc_noise.sum()),
        # plan rule: CI above zero AND per-pair trends agree (here: also over the fixed pair set)
        convergence=bool(trend["ci_lo"] > 0 and trend["fixed_ci_lo"] > 0 and trend["pairs_down"] == 0),
        python=sys.version.split()[0], pandas=pd.__version__, numpy=np.__version__,
        matplotlib=matplotlib.__version__,
    )
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    # -------------------------------------------------------- figures
    dates = [m.to_timestamp() + pd.Timedelta(days=14) for m in months]

    def mark_changes(ax):
        for d, lab in TEMPLATE_CHANGES:
            ax.axvline(pd.Timestamp(d), color=INK_2, lw=1, ls=":", zorder=1)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))

    # Fig 1: mean pairwise similarity (all eligible tools) vs. fixed set of pairs
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    ax.fill_between(dates, mean.boot_lo, mean.boot_hi, color=BLUE_LIGHT, lw=0)
    ax.plot(dates, mean.mean_cosine, color=BLUE, lw=2, marker="o", ms=5,
            label=f"all eligible tools (slope {trend['slope_per_month']:+.4f}/mo, "
                  f"CI [{trend['ci_lo']:+.4f}, {trend['ci_hi']:+.4f}])")
    fx = mean.fixed_set_mean.notna().to_numpy()
    fdates = [d for d, f in zip(dates, fx) if f]
    ax.fill_between(fdates, mean.fixed_lo[fx], mean.fixed_hi[fx], color="#fbd9c9", lw=0)
    ax.plot(fdates, mean.fixed_set_mean[fx], color=ORANGE, lw=2, marker="o", ms=5,
            label=f"fixed {trend['fixed_set_pairs']} pairs from {trend['fixed_set_from']} "
                  f"(slope {trend['fixed_set_slope']:+.4f}/mo, CI [{trend['fixed_ci_lo']:+.4f}, {trend['fixed_ci_hi']:+.4f}])")
    ymin = min(mean.boot_lo.min(), mean.fixed_lo.min()) - 0.04
    ax.set_ylim(ymin, max(mean.boot_hi.max(), mean.fixed_hi.max()) + 0.06)
    for d, n in zip(dates, mean.n_tools):
        ax.annotate(f"{int(n)}", (d, ymin), xytext=(0, 3), textcoords="offset points",
                    ha="center", va="bottom", fontsize=7, color=INK_2)
    mark_changes(ax)
    ax.set_ylabel("Mean pairwise cosine similarity")
    ax.set_title("RQ3: template similarity between tools over time", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax.text(0, -0.30, "Bands = 95% bootstrap intervals. Numbers above the x-axis = tools with ≥30 new specs that month.\n"
            "Dotted lines = Spec Kit template changes (Oct 6/7 2025, Mar 23 2026).",
            transform=ax.transAxes, ha="left", va="top", fontsize=7, color=INK_2)
    fig.tight_layout(); fig.savefig(FIG / "rq3-mean-similarity.png"); plt.close(fig)

    # Fig 2: per-pair similarity, small multiples
    pairs = list(zip(pair_df.tool_a, pair_df.tool_b))
    ncol = 5; nrow = int(np.ceil(len(pairs) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(12, 2.3 * nrow), sharex=True, sharey=True)
    for ax, (a, b), (_, row) in zip(axes.flat, pairs, pair_df.iterrows()):
        s = pw[(pw.tool_a == a) & (pw.tool_b == b)].set_index("month").cosine.reindex(months)
        ax.plot(dates, s.to_numpy(), color=BLUE, lw=2, marker="o", ms=3.5)
        ax.set_title(f"{a} – {b}\nslope {row.slope_per_month:+.3f} ({row.direction})", fontsize=8, loc="left")
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[9, 12, 3, 6]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%y"))
        ax.set_ylim(0, 1)
    for ax in axes.flat[len(pairs):]:
        ax.axis("off")
    fig.suptitle("RQ3: cosine similarity per tool pair (months where both tools have ≥30 new specs)",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout(); fig.savefig(FIG / "rq3-pairwise-similarity.png"); plt.close(fig)

    # Fig 3: overall template profile per tool (heatmap, sequential blue)
    overall = rq3.groupby("spec_tool")[MARKERS].mean().loc[tools]
    fig, ax = plt.subplots(figsize=(9, 3.4))
    im = ax.imshow(overall.to_numpy(), cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
        "blue", ["#f4f8fd", "#86b6ef", "#2a78d6", "#0d366b"]), vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(MARKERS)), [m.replace("has_", "") for m in MARKERS], rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(tools)), tools, fontsize=8)
    ax.grid(False)
    for i in range(len(tools)):
        for j in range(len(MARKERS)):
            v = overall.iat[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=6.5, color="white" if v > 0.55 else INK)
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01).set_label("share of specs", fontsize=8)
    ax.set_title("RQ3: template profile per tool (share of new specs with each section marker, Sep 2025–Jun 2026)",
                 fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(FIG / "rq3-profile-heatmap.png"); plt.close(fig)

    # Fig 4: vendor-change check - Spec Kit markers touched by template edits
    sk = prof[prof.tool == "speckit"].set_index("month")
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    for col, color, lab in [("has_success_criteria", BLUE, "success criteria"), ("has_user_story", ORANGE, "user story")]:
        ax.plot(dates, sk[col].reindex([str(m) for m in months]).to_numpy(), color=color, lw=2, marker="o", ms=4,
                label=col)
        ax.annotate(lab, (dates[-1], sk[col].iloc[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8, color=INK)
    mark_changes(ax)
    ax.set_ylim(0, 1); ax.set_ylabel("share of new Spec Kit specs")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("Vendor-change check: Spec Kit markers vs. official template edits (dotted)", fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(FIG / "rq3-speckit-template-check.png"); plt.close(fig)
    print("outputs written to", OUT.relative_to(ROOT), "and", FIG.relative_to(ROOT))


if __name__ == "__main__":
    main()
