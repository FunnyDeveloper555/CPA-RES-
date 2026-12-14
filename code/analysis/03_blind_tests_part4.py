"""Pre-registered Part 4 analysis (PLAN v4.0) with code/experiment/part4_analyze.py, which was fixed before the
2023 scores existed: the ICASSP 2023 blind set (confirmation) and, with the same code, the 2022 blind set.

Reads   results/runs/real_blind2023/*.csv, results/runs/real_blind2022/*.csv (per-clip AECMOS)
Writes  results/part4_2023/blind2023_*.csv, blind2023_criteria.json, blind2023_no_res_baselines.csv, REPORT.md
        results/part4_2022/blind2022_*.csv, blind2022_criteria.json
Source  working-notebook cells 40, 42, 44 (2023) and 60 (2022); only paths changed.
"""
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RUNS = os.path.join(ROOT, "results", "runs")          # per-clip scores, one folder per experiment
os.makedirs(os.path.join(ROOT, "results", 'part4_2022'), exist_ok=True)
os.chdir(os.path.join(ROOT, "results"))       # outputs are written relative to this folder

# ---- notebook cell 40: run the pre-registered Part 4 test on the 2023 blind-set scores
import os, glob, json
import pandas as pd, numpy as np
src = os.path.join(RUNS, 'real_blind2023')
print('csv files staged:', len(glob.glob(src + '/*.csv')))
exec(open(os.path.join(ROOT, 'code', 'experiment', 'part4_analyze.py'), encoding='utf-8').read())   # the pre-registered analysis code, unchanged
res = run(src, 'part4_2023', 'blind2023')
print('files', res['files'], '| missing', res['missing'], '| problems', res['problems'])
for k, v in res['criteria'].items():
    print(k, v)
print('independent seed-777 check:', json.dumps(res['independent_check_seed777'], default=float))
d = pd.read_csv('part4_2023/blind2023_A2_minus_baselines.csv')
pd.set_option('display.width', 200)
print(d.round(3).to_string(index=False))
a = pd.read_csv('part4_2023/blind2023_kalman_ablations.csv')
print(a.round(3).to_string(index=False))
# baselines without RES
rows = []
for nm in ['unprocessed', 'linear_kalman', 'linear_nslms', 'linear_wrls']:
    x = pd.read_csv(f'{src}/{nm}.csv')
    rows.append({'set': nm, 'n': len(x), 'nan': int(x[['echo_mos','deg_mos']].isna().sum().sum()),
                 'st_echo': x.loc[x.scen=='st','echo_mos'].mean(), 'dt_echo': x.loc[x.scen=='dt','echo_mos'].mean(),
                 'dt_qual': x.loc[x.scen=='dt','deg_mos'].mean(), 'nst_qual': x.loc[x.scen=='nst','deg_mos'].mean()})
base = pd.DataFrame(rows); base.to_csv('part4_2023/blind2023_no_res_baselines.csv', index=False)
print(base.round(3).to_string(index=False))
s = pd.read_csv('part4_2023/blind2023_model_summary.csv')
print(s[['stage','model','st_echo_mean','dt_echo_mean','dt_qual_mean','nst_qual_mean','st_echo_count']].round(3).to_string(index=False))

# ---- notebook cell 42: write the Part 4 report with tables built from the result files
import json, pandas as pd, numpy as np
o = 'part4_2023'
d = pd.read_csv(f'{o}/blind2023_A2_minus_baselines.csv')
a = pd.read_csv(f'{o}/blind2023_kalman_ablations.csv')
s = pd.read_csv(f'{o}/blind2023_model_summary.csv')
b = pd.read_csv(f'{o}/blind2023_no_res_baselines.csv')
c = json.load(open(f'{o}/blind2023_criteria.json'))
f = lambda x: f'{x:+.3f}'
ci = lambda r: f"{f(r['diff'])} [{f(r['lo'])}, {f(r['hi'])}]"
MET = {'st_echo': 'st echo', 'dt_qual': 'dt quality', 'nst_qual': 'nst quality', 'dt_echo': 'dt echo'}

def diff_table(comp):
    rows = ['| Metric | Mean of 3 stages | Kalman | NSLMS | wRLS |', '|---|---|---|---|---|']
    for m, lab in MET.items():
        cells = []
        for st in ['mean of 3', 'kalman', 'nslms', 'wrls']:
            r = d[(d.comparison == comp) & (d.stage == st) & (d.metric == m)].iloc[0]
            cells.append(ci(r))
        rows.append(f'| {lab} | ' + ' | '.join(cells) + ' |')
    return '\n'.join(rows)

cr = c['criteria']; ck = c['independent_check_seed777']
crit = ['| Criterion | Metric | Rule | Estimate [95 % CI] | Met | Seed-777 check |', '|---|---|---|---|---|---|']
for key, m, rule in [('E1_st_echo', 'st_echo', 'lower bound > 0'), ('Q1_dt_quality', 'dt_qual', 'lower bound > −0.05'), ('Q2_nst_quality', 'nst_qual', 'lower bound > −0.05')]:
    r = cr[key]; k = ck[m]
    crit.append(f"| {key.split('_')[0]} | {MET[m]} MOS | {rule} | {ci(r)} | {'yes' if r['met'] else 'no'} | [{f(k['lo'])}, {f(k['hi'])}] |")

abl = ['| Variant (Kalman, 4 seeds) − A2 (6 seeds) | st echo | dt quality | nst quality | dt echo |', '|---|---|---|---|---|']
for v in a.variant.unique():
    cells = [ci(a[(a.variant == v) & (a.metric == m)].rename(columns={'variant_minus_A2': 'diff'}).iloc[0]) for m in MET]
    abl.append(f'| {v} | ' + ' | '.join(cells) + ' |')

names = {'EX': 'RES E+X', 'ED': 'RES E+D̂', 'EXD-padr_nogate-a2b4': 'A2'}
mt = ['| Stage | Model | seeds | st echo | dt echo | dt quality | nst quality |', '|---|---|---|---|---|---|---|']
for r in b.itertuples():
    mt.append(f'| – | {r.set} | – | {r.st_echo:.3f} | {r.dt_echo:.3f} | {r.dt_qual:.3f} | {r.nst_qual:.3f} |')
for st in ['kalman', 'nslms', 'wrls']:
    for mdl in ['EX', 'ED', 'EXD-padr_nogate-a2b4']:
        r = s[(s.stage == st) & (s.model == mdl)].iloc[0]
        mt.append(f"| {st} | {names[mdl]} | {int(r.st_echo_count)} | {r.st_echo_mean:.3f} | {r.dt_echo_mean:.3f} | {r.dt_qual_mean:.3f} | {r.nst_qual_mean:.3f} |")

g = lambda comp, st, m: d[(d.comparison == comp) & (d.stage == st) & (d.metric == m)].iloc[0]
ab = lambda v, m: a[(a.variant == v) & (a.metric == m)].rename(columns={'variant_minus_A2': 'diff'}).iloc[0]
e1, q1, q2 = cr['E1_st_echo'], cr['Q1_dt_quality'], cr['Q2_nst_quality']
xd = ab('RES E+X+D̂ + recipe', 'st_echo'); na = ab('A2 no augmentation', 'dt_qual'); b1q = ab('A2 β=1 (no asym. loss)', 'dt_qual'); b1e = ab('A2 β=1 (no asym. loss)', 'st_echo')
edq = g('A2 - RES E+D̂', 'mean of 3', 'dt_qual'); ede = g('A2 - RES E+D̂', 'mean of 3', 'st_echo'); edn = g('A2 - RES E+D̂', 'mean of 3', 'nst_qual')
wq = g('A2 - RES E+X', 'wrls', 'dt_qual'); nq = g('A2 - RES E+X', 'nslms', 'dt_qual')

report = f"""# Part 4 result: ICASSP 2023 blind test set (PLAN v4.0)

**Verdict: all three pre-registered criteria are met, so by PLAN v4.0 this is a method paper.** Claim: A2 removes more echo than an X-reference RES with no loss of near-end quality, on two official blind test sets. Part 3's F1 and F2, which required a double-talk quality gain, are reported as failed.

**Data and checks.** ICASSP 2023 AEC Challenge blind test set, 800 clips (300 st, 300 dt, 200 nst), none shared with earlier sets. 70 fixed models (54 main: RES E+X, RES E+D̂ and A2, seeds 0–5, on Kalman, NSLMS and wRLS; 16 Kalman ablations, reported only), plus the unprocessed microphone and the three linear stages alone. AECMOS v4 with the ICASSP 2022 rated-segment rule. Download exit 0 (06:34 UTC), scoring exit 0 (12:45 UTC, 12/09); {c['files']} model files, each with 800 rows (300/300/200) and no missing score. Intervals: 95 % percentile, 10,000 resamples of seeds within each model × stage, differences averaged over the three stages within each resample, seed 20261209; the check column is an independent plain-loop recomputation with seed 777.

## Pre-registered criteria (A2 − RES E+X, mean of 3 stages)

{chr(10).join(crit)}

## A2 − RES E+X by stage

{diff_table('A2 - RES E+X')}

## A2 − RES E+D̂ by stage (reported only)

{diff_table('A2 - RES E+D̂')}

## Kalman ablations (reported only)

{chr(10).join(abl)}

## Seed means

{chr(10).join(mt)}

## Reading

- A2 removes more single-talk echo than RES E+X at every stage and keeps double-talk quality (lower bound {f(q1['lo'])}); near-end single-talk quality is higher ({f(q2['diff'])}). The double-talk quality difference itself is not significant ({ci(q1)}), so the paper claims "no loss", not a gain. By stage it is {ci(nq)} with NSLMS and {ci(wq)} with wRLS.
- Against RES E+D̂, A2 leaves more echo ({ci(ede)} st echo) but gives much better double-talk quality ({ci(edq)}) and near-end quality ({ci(edn)}).
- The coherence and phase features carry part of the echo gain: the same-recipe RES fed only E, X and D̂ magnitudes removes less single-talk echo than A2 ({ci(xd)}), the same direction as on the 2022 set (−0.207). Without augmentation, double-talk quality drops by {f(na['diff'])}; β = 1 trades {f(b1q['diff'])} double-talk quality for {f(b1e['diff'])} echo.
- On the 2022 set (Part 3) the same three differences were +0.387 [+0.328, +0.445], +0.042 [−0.005, +0.090] and −0.007 [−0.022, +0.010]. The 2022 set shaped this claim, so only the 2023 set is the confirmation.
"""
open(f'{o}/REPORT.md', 'w', encoding='utf-8').write(report)
print(report)

# ---- notebook cell 44: fix two phrasings in the Part 4 report
p = 'part4_2023/REPORT.md'
t = open(p, encoding='utf-8').read()
t2 = t.replace('Without augmentation, double-talk quality drops by -0.173; β = 1 trades -0.303 double-talk quality for +0.093 echo.',
               'Without augmentation, double-talk quality drops by 0.173 and near-end quality by 0.102; with β = 1, echo removal rises by 0.093 but double-talk quality falls by 0.303.')
assert t2 != t
open(p, 'w', encoding='utf-8').write(t2)
print([l for l in t2.splitlines() if 'augmentation, double-talk' in l])

# ---- notebook cell 60: the Part 4 analysis code on the 2022 blind set
import sys, os
import pandas as pd
sys.path.insert(0, os.path.join(ROOT, "code", "experiment"))
import part4_analyze as p4
out = "part4_2022"   # was a scratch folder; these files give the 2022 numbers in Tables 1, 4 and 5
os.makedirs(out, exist_ok=True)
p4.run(os.path.join(RUNS, "real_blind2022") + "/", out, "blind2022")
pd.set_option("display.width", 250)
for f in sorted(os.listdir(out)):
    print("==", f)
    if f.endswith(".csv"):
        print(pd.read_csv(os.path.join(out, f)).to_string())
