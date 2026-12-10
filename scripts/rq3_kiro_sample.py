#!/usr/bin/env python3
"""RQ3 on the Kiro sample (plan: "Exp 1 and Exp 3 on the 100 Kiro repositories
of the sample, reported as sample-only"). Kiro is never pooled with the broad
census; it is compared against the six broad-census tool profiles.

Input:  the official SpecMine 500-repository sample, pinned to the same commit
        as scripts/analyze_rq1.py (downloaded once into .cache/rq3-kiro-source/,
        git-ignored): kiro_files, kiro_repos, kiro_file_commits,
        kiro_content_features (the same 15 section markers as the broad census)
        data/processed/cleaned_spec_files_all_time.parquet (tool profiles)
Output: data/rq3/kiro_*.csv, data/rq3/kiro_summary.json, docs/figures/rq3-kiro-sample.png

Rules
  - Kiro's spec is a folder with requirements.md, design.md and tasks.md. The
    counterpart of a spec.md (user stories, requirements, acceptance criteria)
    is requirements.md, so only kind == "requirements" is profiled.
  - Dates come from each file's commit history (first / last committed_at), as
    in RQ1. Template repositories are dropped (unknown template flag kept, as
    in RQ1) and so are files dated after the crawl end.
  - New Kiro files per month (first commit Sep 2025 - Jun 2026); a month is used
    only with >= 30 files, the same threshold as the main analysis.
  - Cosine similarity of the monthly Kiro profile with each tool's profile in
    the same month; trend of the mean over tools and of each tool.
  - 95% CI: 1,000 bootstrap replicates that resample Kiro *repositories* (the
    sample has only ~100 repositories and files in one repository are similar).
    Tool profiles are kept fixed: they rest on ~315,000 specs.
  - Sensitivity: the same analysis without the 1, 3, 5 and 10 largest
    repositories, and leaving each of the 10 largest out in turn
    (data/rq3/kiro_sensitivity_largest_repos.csv).

Run from the repository root: python scripts/rq3_kiro_sample.py
"""
import hashlib
import json
import sys
import urllib.request
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rq3_template_convergence import (B, BLUE, BLUE_LIGHT, CRAWL_END, FIG, FIXED_START, MARKERS,  # noqa: E402
                                      MIN_SPECS, OUT, ROOT, SEED, WINDOW, cosine, eligible_tools,
                                      load_specs, slope, tool_month_groups, window_specs)

PIN = "da606c822ea8428d09d7e4321856c34672a4723a"
BASE = f"https://raw.githubusercontent.com/shyamagarwal13/specmine-official/{PIN}/data/"
SRC = ROOT / ".cache/rq3-kiro-source"     # download cache; .cache/ is already git-ignored
TABLES = ["kiro_files", "kiro_repos", "kiro_file_commits", "kiro_content_features"]
KIND = "requirements"


def fetch():
    SRC.mkdir(parents=True, exist_ok=True)
    manifest = []
    for name in TABLES:
        p = SRC / f"{name}.parquet"
        if not p.exists():
            urllib.request.urlretrieve(BASE + p.name, p)
        manifest.append(dict(file=p.name, url=BASE + p.name,
                             sha256=hashlib.sha256(p.read_bytes()).hexdigest(), bytes=p.stat().st_size))
    return manifest


def load_kiro():
    files = pd.read_parquet(SRC / "kiro_files.parquet", columns=["id", "repo_name", "kind", "feature", "file_path"])
    repos = pd.read_parquet(SRC / "kiro_repos.parquet", columns=["repo_name", "repo_is_template"])
    commits = pd.read_parquet(SRC / "kiro_file_commits.parquet", columns=["kiro_file_id", "committed_at"])
    feats = pd.read_parquet(SRC / "kiro_content_features.parquet", columns=["kiro_file_id"] + MARKERS)
    counts = {"sample_repositories": int(repos.repo_name.nunique()), "kiro_files": len(files)}

    t = pd.to_datetime(commits.committed_at, utc=True, errors="coerce").dt.tz_localize(None)
    dated = commits.assign(t=t).groupby("kiro_file_id").t.agg(first="min", last="max")
    k = files.merge(repos, on="repo_name").merge(dated, left_on="id", right_index=True)
    counts["files_with_commit_history"] = len(k)
    k = k[k.repo_is_template.fillna(0) != 1]
    counts["after_dropping_template_repos"] = len(k)
    end = CRAWL_END + pd.Timedelta(days=1)
    k = k[k["first"].notna() & k["last"].notna() & (k["first"] < end) & (k["last"] < end)]
    counts["dated_within_crawl"] = len(k)
    k = k.merge(feats, left_on="id", right_on="kiro_file_id").dropna(subset=MARKERS)
    counts["with_section_markers"] = len(k)
    k[MARKERS] = k[MARKERS].astype(int)
    k["month"] = k["first"].dt.to_period("M")
    return k, counts


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    # a resampled month can fall below 30 files (Sep 2025 has only 4 repositories);
    # it is then NaN, and nan-aware means/percentiles warn about empty slices
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    rng = np.random.default_rng(SEED)
    manifest = fetch()
    k, counts = load_kiro()
    months = list(pd.period_range(*WINDOW, freq="M"))
    kw = k[(k.month >= WINDOW[0]) & (k.month <= WINDOW[1])]
    counts["new_files_in_window"] = len(kw)
    counts["repositories_in_window"] = int(kw.repo_name.nunique())
    kind_month = kw.groupby(["kind", "month"]).size().unstack(fill_value=0).reindex(columns=months, fill_value=0)
    kind_month.to_csv(OUT / "kiro_files_per_kind_month.csv")

    req = kw[kw.kind == KIND]
    counts[f"new_{KIND}_files"] = len(req)
    counts[f"{KIND}_repositories"] = int(req.repo_name.nunique())

    # broad-census tool profiles, exactly as in the main analysis
    sf, _ = load_specs()
    specs = window_specs(sf)
    tools, _, _ = eligible_tools(specs, months)
    tspecs = specs[specs.spec_tool.isin(tools)]
    groups = tool_month_groups(tspecs)
    tshare = {key: (cnt @ pat) / n for key, (pat, cnt, n) in groups.items()}
    tn = {key: n for key, (_, _, n) in groups.items()}
    t_all = tspecs.groupby("spec_tool")[MARKERS].mean()
    x = np.arange(len(months), dtype=float)
    # composition check, as in the main analysis: only 3 tools qualify before
    # Dec 2025, so also average over the tools observed in every month from FIXED_START
    fixed_idx = np.array([m >= FIXED_START for m in months])

    def cos_matrix(kshare, kn):
        """cosine[tool, month]; NaN where Kiro or the tool has < MIN_SPECS files."""
        c = np.full((len(tools), len(months)), np.nan)
        for j, m in enumerate(months):
            if kn[j] < MIN_SPECS:
                continue
            for i, t in enumerate(tools):
                if tn.get((t, m), 0) >= MIN_SPECS:
                    c[i, j] = cosine(kshare[j], tshare[(t, m)])
        return c

    def trend_row(label, series, boots, overall):
        s = slope(x, series)
        bs = np.array([slope(x, b) for b in boots])
        lo, hi = np.nanpercentile(bs, [2.5, 97.5])
        return dict(compared_with=label, overall_cosine=overall, n_months=int(np.isfinite(series).sum()),
                    first_month=series[np.isfinite(series)][0], last_month=series[np.isfinite(series)][-1],
                    slope_per_month=s, ci_lo=lo, ci_hi=hi,
                    direction="up" if lo > 0 else ("down" if hi < 0 else "unclear"))

    def analyse_kiro(req, rng):
        """Monthly Kiro profile, cosine with each tool, repository bootstrap and trends.
        Run on all sample files, then again without the largest repositories."""
        g = req.groupby("month")
        prof = pd.DataFrame({"n_files": g.size(), "repositories": g.repo_name.nunique(),
                             **{m: g[m].mean() for m in MARKERS}}).reindex(months)
        kn_obs = prof.n_files.fillna(0).to_numpy()
        obs = cos_matrix(prof[MARKERS].fillna(0).to_numpy(), kn_obs)
        obs_mean = np.nanmean(obs, axis=0)

        # repository bootstrap: per-repo monthly counts and marker sums
        rep = sorted(req.repo_name.unique())
        ri = {r: i for i, r in enumerate(rep)}
        mi = {m: j for j, m in enumerate(months)}
        n_rm = np.zeros((len(rep), len(months)))
        s_rm = np.zeros((len(rep), len(months), len(MARKERS)))
        for (r, m), gg in req.groupby(["repo_name", "month"]):
            n_rm[ri[r], mi[m]] = len(gg)
            s_rm[ri[r], mi[m]] = gg[MARKERS].sum().to_numpy()
        boot_c, boot_mean = [], []
        for _ in range(B):
            w = rng.multinomial(len(rep), np.full(len(rep), 1 / len(rep))).astype(float)
            n_m = w @ n_rm
            s_m = np.tensordot(w, s_rm, axes=1)
            share = np.divide(s_m, n_m[:, None], out=np.zeros_like(s_m), where=n_m[:, None] > 0)
            c = cos_matrix(share, n_m)
            boot_c.append(c)
            boot_mean.append(np.nanmean(c, axis=0) if np.isfinite(c).any() else np.full(len(months), np.nan))
        boot_c, boot_mean = np.array(boot_c), np.array(boot_mean)

        # overall (whole-window) profiles
        k_all = req[MARKERS].mean().to_numpy()
        fixed_tools = [t for i, t in enumerate(tools) if np.isfinite(obs[i, fixed_idx]).all()]
        fi = [tools.index(t) for t in fixed_tools]

        def fixed_series(c):
            out = np.full(len(months), np.nan)
            out[fixed_idx] = np.nanmean(c[fi][:, fixed_idx], axis=0)
            return out

        overall = {t: cosine(k_all, t_all.loc[t].to_numpy()) for t in tools}
        trend = [trend_row("mean of tools present", obs_mean, boot_mean, float(np.mean(list(overall.values())))),
                 trend_row(f"fixed set: {len(fixed_tools)} tools from {FIXED_START}", fixed_series(obs),
                           [fixed_series(c) for c in boot_c], float(np.mean([overall[t] for t in fixed_tools])))]
        trend += [trend_row(t, obs[i], boot_c[:, i, :], overall[t]) for i, t in enumerate(tools)]
        return dict(prof=prof, kn_obs=kn_obs, obs=obs, boot_c=boot_c, k_all=k_all,
                    fixed_tools=fixed_tools, trend=pd.DataFrame(trend))

    res = analyse_kiro(req, rng)
    prof, kn_obs, obs, boot_c = res["prof"], res["kn_obs"], res["obs"], res["boot_c"]
    k_all, fixed_tools, trend = res["k_all"], res["fixed_tools"], res["trend"]
    prof.round(4).rename_axis("month").to_csv(OUT / "kiro_monthly_profiles.csv")

    rows = []
    for i, t in enumerate(tools):
        for j, m in enumerate(months):
            rows.append(dict(month=str(m), tool=t, kiro_files=int(kn_obs[j]), cosine=obs[i, j],
                             ci_lo=np.nanpercentile(boot_c[:, i, j], 2.5), ci_hi=np.nanpercentile(boot_c[:, i, j], 97.5)))
    sim = pd.DataFrame(rows)
    sim.round(4).to_csv(OUT / "kiro_similarity.csv", index=False)
    trend.round(4).to_csv(OUT / "kiro_trend.csv", index=False)
    print(json.dumps(counts, indent=2))
    print(prof[["n_files", "repositories"]].T.to_string())
    print(trend.round(4).to_string(index=False))

    # sensitivity: a few repositories dominate some months (the 5 largest write 46% of
    # Jan 2026), so rerun without the largest repositories and leaving each of the 10
    # largest out in turn. Each variant uses its own generator with the same seed.
    size = req.repo_name.value_counts()
    size = size.sort_index().sort_values(ascending=False, kind="stable")   # ties: by name
    variants = [(f"drop largest {n}", list(size.index[:n])) for n in (1, 3, 5, 10)]
    variants += [(f"leave out #{i + 1}", [r]) for i, r in enumerate(size.index[:10])]
    sens = []
    for label, drop in variants:
        sub = req[~req.repo_name.isin(drop)]
        r = analyse_kiro(sub, np.random.default_rng(SEED))
        t, per_tool = r["trend"], r["trend"].iloc[2:]
        sens.append(dict(variant=label, repos_dropped="; ".join(drop), files_left=len(sub),
                         min_files_per_month=int(r["kn_obs"].min()), fixed_set_tools=len(r["fixed_tools"]),
                         fixed_set_slope=t.slope_per_month[1], fixed_ci_lo=t.ci_lo[1], fixed_ci_hi=t.ci_hi[1],
                         fixed_direction=t.direction[1], tools_up=int((per_tool.direction == "up").sum()),
                         tools_down=int((per_tool.direction == "down").sum()),
                         tools_unclear=int((per_tool.direction == "unclear").sum()),
                         tools_up_names="; ".join(per_tool.compared_with[per_tool.direction == "up"])))
    sens = pd.DataFrame(sens)
    sens.round(4).to_csv(OUT / "kiro_sensitivity_largest_repos.csv", index=False)
    print(sens.drop(columns="repos_dropped").round(4).to_string(index=False))

    top = trend.iloc[2:].sort_values("overall_cosine", ascending=False)
    fx = trend.iloc[1]
    summary = dict(
        source=f"shyamagarwal13/specmine-official@{PIN}", manifest=manifest, kind_profiled=KIND, **counts,
        min_files_per_month=MIN_SPECS, bootstrap="repositories resampled, tool profiles fixed",
        bootstrap_reps=B, seed=SEED,
        kiro_overall_profile={m: round(float(v), 4) for m, v in zip(MARKERS, k_all)},
        most_similar_tool=top.compared_with.iloc[0], most_similar_cosine=round(float(top.overall_cosine.iloc[0]), 4),
        fixed_set_tools=fixed_tools, fixed_set_slope=round(float(fx.slope_per_month), 4),
        fixed_set_ci=[round(float(fx.ci_lo), 4), round(float(fx.ci_hi), 4)],
        tools_up=int((trend.iloc[2:].direction == "up").sum()),
        tools_down=int((trend.iloc[2:].direction == "down").sum()),
        tools_unclear=int((trend.iloc[2:].direction == "unclear").sum()),
        largest_repos_check=dict(
            variants=len(sens), fixed_set_up=int((sens.fixed_direction == "up").sum()),
            fixed_set_slope_range=[round(float(sens.fixed_set_slope.min()), 4),
                                   round(float(sens.fixed_set_slope.max()), 4)],
            max_tools_up=int(sens.tools_up.max()), any_tool_down=bool((sens.tools_down > 0).any())),
        python=sys.version.split()[0], pandas=pd.__version__, numpy=np.__version__,
    )
    (OUT / "kiro_summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    # figure: Kiro vs each tool, monthly cosine with repository-bootstrap band
    dates = [m.to_timestamp() + pd.Timedelta(days=14) for m in months]
    fig, axes = plt.subplots(2, 3, figsize=(10.5, 5.2), sharex=True, sharey=True)
    for ax, t in zip(axes.flat, tools):
        d = sim[sim.tool == t]
        ok = d.cosine.notna().to_numpy()
        dd = [v for v, f in zip(dates, ok) if f]
        ax.fill_between(dd, d.ci_lo[ok], d.ci_hi[ok], color=BLUE_LIGHT, lw=0)
        ax.plot(dd, d.cosine[ok], color=BLUE, lw=2, marker="o", ms=3.5)
        r = trend[trend.compared_with == t].iloc[0]
        ax.set_title(f"Kiro – {t}\noverall {r.overall_cosine:.2f}, slope {r.slope_per_month:+.3f} ({r.direction})",
                     fontsize=8, loc="left")
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[9, 12, 3, 6]))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%y"))
        ax.set_ylim(0, 1)
    fig.suptitle(f"RQ3, Kiro sample only: cosine similarity of Kiro requirements.md ({len(req):,} files, "
                 f"{req.repo_name.nunique()} repositories) with each tool's template profile",
                 x=0.01, ha="left", fontsize=10)
    fig.text(0.01, 0.005, "Bands = 95% bootstrap intervals (Kiro repositories resampled). Sample-only; not pooled "
             "with the broad census.", fontsize=7, color="#52514e")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG / "rq3-kiro-sample.png")
    plt.close(fig)
    print("outputs written to", OUT.relative_to(ROOT), "and", FIG.relative_to(ROOT))


if __name__ == "__main__":
    main()
