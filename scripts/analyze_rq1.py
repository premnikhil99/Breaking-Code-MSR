#!/usr/bin/env python3
"""Reproduce RQ1 from prepared pairs; download only the pinned official Kiro sample."""
import csv, hashlib, json, sys, urllib.request
from pathlib import Path
from collections import Counter
import duckdb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/rq1'; FIG=ROOT/'docs/figures'; SRC=OUT/'kiro-source'
PIN='da606c822ea8428d09d7e4321856c34672a4723a'
BASE=f'https://raw.githubusercontent.com/shyamagarwal13/specmine-official/{PIN}/'
MONTHS=['2025-09','2025-10','2025-11','2025-12']+[f'2026-{m:02}' for m in range(1,7)]
for p in (OUT,FIG,SRC): p.mkdir(parents=True,exist_ok=True)
c=duckdb.connect(); c.execute("SET TimeZone='UTC'")

def read(name):
    return c.execute(f"SELECT repo_name, spec_tool, cast(adoption_at as timestamptz) FROM read_parquet('{ROOT}/data/processed/{name}.parquet')").fetchall()
def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)
def grid(pairs,tools):
    assert len({(r,t) for r,t,d in pairs})==len(pairs),'duplicate pair'
    counts=Counter((d.strftime('%Y-%m'),t) for r,t,d in pairs)
    base=Counter(t for r,t,d in pairs if d.strftime('%Y-%m')<MONTHS[0]); running=Counter()
    rows=[]
    for m in MONTHS:
        total=sum(counts[m,t] for t in tools)
        for t in tools:
            n=counts[m,t];running[t]+=n
            rows.append(dict(month=m,spec_tool=t,new_pairs=n,monthly_total=total,share_new=n/total if total else 0,cumulative_window=running[t],pre_window_pairs=base[t],cumulative_all_history=base[t]+running[t]))
    assert sum(r['new_pairs'] for r in rows)==sum(MONTHS[0]<=d.strftime('%Y-%m')<=MONTHS[-1] for _,_,d in pairs)
    return rows
primary=read('repository_tool_pairs_all_dates');window=read('repository_tool_pairs')
assert set(window)=={p for p in primary if MONTHS[0]<=p[2].strftime('%Y-%m')<=MONTHS[-1]}
tools=sorted({t for _,t,_ in primary})
variants={'primary':primary,'with_caffeine':read('sensitivity_pairs_with_caffeine'),'tie_exclusion':read('repository_tool_pairs_tie_exclusion_sensitivity')}
grids={}
for name,pairs in variants.items():
    ts=sorted(set(tools)|{t for _,t,_ in pairs}); rows=grid(pairs,ts)
    if name!='primary':
        for row in rows: row['pre_window_pairs']=None;row['cumulative_all_history']=None
    grids[name]=rows;save(f'monthly_{name}.csv',rows)
    # Prepared sparse summaries must agree exactly, including absent zero cells.
    prepared=ROOT/'data/processed'/({'primary':'summary_by_month.csv','with_caffeine':'summary_by_month_with_caffeine.csv','tie_exclusion':'summary_by_month_tie_exclusion_sensitivity.csv'}[name])
    with prepared.open() as f: old=list(csv.DictReader(f))
    countcol=next(k for k in old[0] if k not in ('month','spec_tool','adoption_month'))
    expected={(str(r.get('month',r.get('adoption_month')))[:7],r['spec_tool']):int(r[countcol]) for r in old}
    assert all(r['new_pairs']==expected.get((r['month'],r['spec_tool']),0) for r in rows),(name,countcol)
# Rebuild from all dates so removing the earliest file can move a pair's adoption month.
c.read_parquet(str(ROOT / 'data/processed/cleaned_spec_files_all_time.parquet')).create_view('retained_files')
non_spec_path = r"\.claude/(?:commands|agents)/|(?:^|/)templates?/"
c.execute("""
    CREATE TEMP TABLE classified_files AS
    SELECT *, spec_tool = 'claude_code' AND regexp_matches(coalesce(file_path, ''), ?) AS excluded
    FROM retained_files
""", [non_spec_path])
c.execute("""
    CREATE TEMP TABLE cleaned_pairs AS
    SELECT repo_name, spec_tool, min(adoption_at) AS adoption_at, max(last_activity_at) AS last_activity_at
    FROM classified_files WHERE NOT excluded GROUP BY repo_name, spec_tool
""")
cleaned_pairs = c.execute('SELECT repo_name, spec_tool, adoption_at FROM cleaned_pairs').fetchall()
assert {p for p in primary if p[1] != 'claude_code'} == {p for p in cleaned_pairs if p[1] != 'claude_code'}
cleaned_grid = grid(cleaned_pairs, tools)
grids['claude_code_cleaned'] = cleaned_grid
save('monthly_claude_code_cleaned.csv', cleaned_grid)
cc_files, cc_excluded = c.execute("""
    SELECT count(*), count(*) FILTER (WHERE excluded) FROM classified_files WHERE spec_tool='claude_code'
""").fetchone()

# Check how much high-volume repositories influence the file-weighted RQ3 result.
query = c.execute("""
    WITH repo_month AS (
        SELECT strftime(adoption_at, '%Y-%m') AS month, repo_name, count(*) AS n,
               sum(has_success_criteria) AS marked
        FROM retained_files WHERE spec_tool='speckit' AND has_success_criteria IS NOT NULL
          AND adoption_at >= ?::TIMESTAMPTZ AND adoption_at < ?::TIMESTAMPTZ
        GROUP BY month, repo_name
    ), ranked AS (
        SELECT *, row_number() OVER (PARTITION BY month ORDER BY n DESC, repo_name) AS volume_rank
        FROM repo_month
    )
    SELECT month, count(*) AS repositories, sum(n) AS specs, sum(marked) AS marked_specs,
           sum(marked)/sum(n) AS file_share, avg(marked/n) AS equal_repo_share,
           sum(n) FILTER (WHERE volume_rank <= 2) AS top_two_specs,
           sum(marked) FILTER (WHERE volume_rank <= 2) AS top_two_marked
    FROM ranked GROUP BY month ORDER BY month
""", [MONTHS[0] + '-01', '2026-07-01'])
columns = [col[0] for col in query.description]
criteria = [dict(zip(columns, row)) for row in query.fetchall()]
with (ROOT / 'data/rq3/monthly_profiles.csv').open() as f:
    rq3_profile = {r['month']: r for r in csv.DictReader(f) if r['tool'] == 'speckit'}
assert [r['month'] for r in criteria] == MONTHS
for row in criteria:
    reference = rq3_profile[row['month']]
    assert row['specs'] == int(reference['n_specs'])
    assert round(row['file_share'], 4) == float(reference['has_success_criteria'])
save('speckit_success_criteria.csv', criteria)

# Preserve pinned source and record hashes. Kiro is intentionally never pooled.
provenance=[]
for name in ['README.md','sample_repos.txt','data/kiro_files.parquet','data/kiro_repos.parquet','data/kiro_file_commits.parquet']:
    p=SRC/Path(name).name
    if not p.exists(): urllib.request.urlretrieve(BASE+name,p)
    provenance.append(dict(file=p.name,url=BASE+name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
save('kiro_source_manifest.csv',provenance)
c.execute(f"CREATE VIEW kfiles AS SELECT * FROM '{SRC}/kiro_files.parquet'")
c.execute(f"CREATE VIEW krepos AS SELECT * FROM '{SRC}/kiro_repos.parquet'")
c.execute(f"CREATE VIEW kcommits AS SELECT *,try_cast(committed_at AS timestamptz) AS commit_at FROM '{SRC}/kiro_file_commits.parquet'")
assert c.execute('select count(distinct repo_name) from krepos').fetchone()[0]==100
assert c.execute('select count(*) from kfiles f anti join krepos r using(repo_name)').fetchone()[0]==0
# Kiro uses min/max committer timestamps from released artifact histories;
# these are a separately documented proxy, not a pooled broad-census measure.
c.execute("""CREATE TABLE kdated AS SELECT f.id,f.repo_name,min(commit_at) AS adoption_at,max(commit_at) AS last_activity_at
FROM kfiles f JOIN krepos r USING(repo_name) JOIN kcommits h ON h.kiro_file_id=f.id AND h.repo_name=f.repo_name
WHERE coalesce(r.repo_is_template,0)<>1 GROUP BY f.id,f.repo_name
HAVING min(commit_at) IS NOT NULL AND max(commit_at) IS NOT NULL AND cast(min(commit_at) AS date)<='2026-07-11' AND cast(max(commit_at) AS date)<='2026-07-11'""")
k=c.execute("SELECT repo_name,'kiro',min(adoption_at) FROM kdated GROUP BY repo_name").fetchall()
kg=grid(k,['kiro']);save('monthly_kiro_sample_only.csv',kg)
save('kiro_sample_pairs.csv',[dict(repo_name=r,spec_tool=t,adoption_at=d.isoformat()) for r,t,d in sorted(k)])
# Tool-level summaries and sensitivity differences.
summ=[]
for t in tools:
    rr=[r for r in grids['primary'] if r['spec_tool']==t]
    peak=max(rr,key=lambda r:r['new_pairs'])
    summ.append(dict(spec_tool=t,window_pairs=sum(r['new_pairs'] for r in rr),pre_window_pairs=rr[0]['pre_window_pairs'],through_june_pairs=rr[-1]['cumulative_all_history'],peak_month=peak['month'],peak_new_pairs=peak['new_pairs']))
save('tool_summary.csv',sorted(summ,key=lambda r:-r['window_pairs']))
diffs=[]
for name in ('with_caffeine','tie_exclusion','claude_code_cleaned'):
    lookup={(r['month'],r['spec_tool']):r for r in grids[name]}
    for r in grids['primary']:
        other=lookup[r['month'],r['spec_tool']]
        diffs.append(dict(sensitivity=name,month=r['month'],spec_tool=r['spec_tool'],delta_new_pairs=other['new_pairs']-r['new_pairs'],delta_share_percentage_points=100*(other['share_new']-r['share_new'])))
save('sensitivity_differences.csv',diffs)
# Optional data-quality sensitivity removes reversed file intervals before rebuilding pairs.
q=c.execute(f"SELECT repo_name,spec_tool,min(adoption_at) FROM '{ROOT}/data/processed/cleaned_spec_files_all_time.parquet' WHERE adoption_at<=last_activity_at GROUP BY repo_name,spec_tool").fetchall()
qgrid=grid(q,tools);save('monthly_reversed_dates_excluded.csv',qgrid)
quality=dict(reversed_file_intervals=c.execute(f"SELECT count(*) FROM '{ROOT}/data/processed/cleaned_spec_files_all_time.parquet' WHERE adoption_at>last_activity_at").fetchone()[0],changed_month_tool_cells=sum(a['new_pairs']!=b['new_pairs'] for a,b in zip(grids['primary'],qgrid)),kiro_unknown_template_flags=c.execute('SELECT count(*) FROM krepos WHERE repo_is_template IS NULL').fetchone()[0])
quality.update(claude_code_all_date_files=cc_files, claude_code_files_excluded=cc_excluded)
(OUT/'quality_checks.json').write_text(json.dumps(quality,indent=2)+'\n')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
colors={'speckit':'#2563eb','openspec':'#dc6803'}
svgs=[]
def finish(fig,name):
    fig.tight_layout();fig.savefig(FIG/(name+'.svg'),bbox_inches='tight');fig.savefig(FIG/(name+'.png'),dpi=200,bbox_inches='tight');plt.close(fig)
    svg=(FIG/(name+'.svg')).read_text();svgs.append((name,svg[svg.index('<svg'):]))
fig,ax=plt.subplots(figsize=(10,4.5))
for t in tools:
    rr=[r for r in grids['primary'] if r['spec_tool']==t]
    ax.plot(MONTHS,[r['new_pairs'] for r in rr],label=t,color=colors.get(t),linewidth=2 if t in colors else 1,alpha=1 if t in colors else .7)
ax.set(title='New repository–tool pairs by adoption month',ylabel='New pairs (full release, caffeine excluded)');ax.tick_params(axis='x',rotation=35);ax.legend(ncol=4,fontsize=8,loc='upper left');finish(fig,'rq1-monthly-adoption')
fig,axes=plt.subplots(1,2,figsize=(11,4.5))
for t in ['speckit','openspec']:
    rr=[r for r in grids['primary'] if r['spec_tool']==t]
    axes[0].plot(MONTHS,[r['cumulative_window'] for r in rr],label=t,color=colors[t])
    axes[0].plot(MONTHS,[r['cumulative_all_history'] for r in rr],color=colors[t],ls='--',alpha=.6)
    axes[1].plot(MONTHS,[r['share_new']*100 for r in rr],label=t,color=colors[t])
axes[0].set(title='Cumulative pairs: solid window / dashed all history',ylabel='Pairs');axes[1].set(title='Share of each month’s new pairs',ylabel='Percent of primary new pairs',ylim=(0,100))
for ax in axes:ax.tick_params(axis='x',rotation=45);ax.legend()
finish(fig,'rq1-cumulative-and-share')
fig,axes=plt.subplots(1,2,figsize=(11,4.5))
for name,rows in grids.items():
    axes[0].plot(MONTHS,[sum(r['new_pairs'] for r in rows if r['month']==m) for m in MONTHS],label=name.replace('_',' '))
axes[0].set(title='Sensitivity: total new pairs',ylabel='New pairs');axes[0].legend()
axes[1].bar(MONTHS,[r['new_pairs'] for r in kg],color='#16866a');axes[1].set(title='Kiro: curated 100-repository sample only',ylabel='New sample repository–Kiro pairs')
for ax in axes:ax.tick_params(axis='x',rotation=45)
finish(fig,'rq1-sensitivity-and-kiro')
html='''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RQ1 adoption overview</title><style>*{box-sizing:border-box}body{margin:0;padding:0;background:transparent;color:var(--foreground,#172b4d);font:15px system-ui}main{width:100%;margin:0}section{background:var(--card,transparent);border:1px solid var(--border,#d7dfe8);border-radius:var(--radius,12px);margin:0 0 18px;padding:16px}.chart{width:100%;height:310px}.chart svg{width:100%;height:100%}p{color:var(--muted-foreground,#56667a)}@media(max-width:600px){.chart{height:220px}}</style></head><body><main>'''
for name,svg in svgs:html+=f'<section><div class="chart" role="img" aria-label="{name}">{svg}</div></section>'
html+='<p>Cumulative adoption counts observed first commits, not active installations. See docs/rq1-results.md and data/rq1 CSVs for definitions, validation, and scope.</p></main></body></html>'
(FIG/'rq1-overview.html').write_text(html)
inputs=[]
for p in sorted((ROOT/'data/processed').glob('*')):
    if p.is_file(): inputs.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
save('prepared_input_manifest.csv',inputs)
meta=dict(python=sys.version,duckdb=duckdb.__version__,matplotlib=matplotlib.__version__,primary_all_dates=len(primary),primary_window=len(window),kiro_source_commit=PIN,kiro_source_repositories=100,kiro_retained_repositories=len(k),kiro_retained_files=c.execute('select count(*) from kdated').fetchone()[0],kiro_window_pairs=sum(r['new_pairs'] for r in kg),checks='Pair uniqueness, primary window equality, all three prepared monthly summaries, monthly sum reconciliation, 100 Kiro source repositories and file/repository joins passed')
(OUT/'analysis_metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
print(json.dumps(meta,indent=2));print('MONTHLY TOTALS',[(m,sum(r['new_pairs'] for r in grids['primary'] if r['month']==m)) for m in MONTHS])
