"""Full study, ICASSP 2022 blind set: seed means, bootstrap intervals, the pre-registered F1/F2 test and the
ablation rule; A2 vs baselines on the 300 held-out real recordings; the full-study report.

Reads   results/runs/real_blind2022/*.csv, results/runs/real_confirm/*.csv (per-clip AECMOS),
        results/full_study/synthetic_dt_pesq_by_model.csv (from 01_synthetic_pesq.py)
Writes  results/full_study/blind_*.csv, heldout_*.csv, criteria.json, REPORT.md
Source  working-notebook cells 20, 22, 24, 26 (run in this order in one Python session: cells 20 and 22 share one
        random generator, so their order matters). Only paths changed, and the report is written as UTF-8.
"""
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RUNS = os.path.join(ROOT, "results", "runs")          # per-clip scores, one folder per experiment
os.makedirs(os.path.join(ROOT, "results", 'full_study'), exist_ok=True)
os.chdir(os.path.join(ROOT, "results"))       # outputs are written relative to this folder

# ---- notebook cell 20: blind-set AECMOS seed means, bootstrap intervals, F1/F2 and ablation rule
import pandas as pd, numpy as np, glob, os, re, json
B_DIR = RUNS + '/real_blind2022'
C_DIR = RUNS + '/real_confirm'
os.makedirs('full_study', exist_ok=True)
pat = re.compile(r'^(kalman|nslms|wrls)_(.+)_s(\d+)$')

def load_set(d):
    rows, clips = [], {}
    for f in sorted(glob.glob(f'{d}/*.csv')):
        name = os.path.basename(f)[:-4]
        t = pd.read_csv(f)
        clips[name] = t
        m = pat.match(name)
        if not m:
            continue
        alg, model, seed = m.group(1), m.group(2), int(m.group(3))
        g = t.groupby('scen')
        rows.append(dict(alg=alg, model=model, seed=seed, run=name,
                         n_st=int((t.scen == 'st').sum()), n_dt=int((t.scen == 'dt').sum()), n_nst=int((t.scen == 'nst').sum()),
                         nan=int(t[['echo_mos', 'deg_mos']].isna().sum().sum()),
                         st_echo=t.loc[t.scen == 'st', 'echo_mos'].mean(), dt_qual=t.loc[t.scen == 'dt', 'deg_mos'].mean(),
                         dt_echo=t.loc[t.scen == 'dt', 'echo_mos'].mean(), nst_qual=t.loc[t.scen == 'nst', 'deg_mos'].mean()))
    return pd.DataFrame(rows), clips

blind, bclips = load_set(B_DIR)
held, cclips = load_set(C_DIR)
print('blind model CSVs', len(blind), '| clip counts (st,dt,nst):', blind[['n_st', 'n_dt', 'n_nst']].drop_duplicates().values.tolist(), '| NaN cells', blind.nan.sum())
print('held-out model CSVs', len(held), '| clip counts:', held[['n_st', 'n_dt', 'n_nst']].drop_duplicates().values.tolist(), '| NaN cells', held.nan.sum())
# same clips in every file?
ref = bclips['unprocessed'][['guid', 'scen']].apply(tuple, axis=1)
print('blind: every file has the same (guid, scen) set:', all(set(ref) == set(v[['guid', 'scen']].apply(tuple, axis=1)) for v in bclips.values()))
blind.to_csv('full_study/blind_seed_means.csv', index=False)
held.to_csv('full_study/heldout_seed_means.csv', index=False)

LABEL = {'EX': 'RES E+X', 'ED': 'RES E+D̂', 'E': 'RES E', 'EXD': 'RES E+X+D̂', 'EXD-padr_nogate-a2b4': 'A2 (β=4)',
         'EXD-padr_nogate-a2b4noaug': 'A2 no augmentation', 'EXD-padr_nogate-a2b1': 'A2 β=1 (no asym. loss)',
         'EX-res-a2b4': 'RES E+X + recipe', 'EXD-res-a2b4': 'RES E+X+D̂ + recipe', 'EXD-padr_nogate-a2b10': 'A2 β=10',
         'EXD-padr_nogate': 'PADR no gate', 'EXD-padr': 'PADR', 'EXD-res_wide': 'RES E+X+D̂ wide'}
METRICS = ['dt_qual', 'st_echo', 'dt_echo', 'nst_qual']
SEEDS = {'EX': range(6), 'ED': range(6), 'EXD-padr_nogate-a2b4': range(6), 'EXD-padr_nogate-a2b4noaug': range(4),
         'EXD-padr_nogate-a2b1': range(4), 'EX-res-a2b4': range(4), 'EXD-res-a2b4': range(4)}
STAGES = ['kalman', 'nslms', 'wrls']
B = 10_000
rng = np.random.default_rng(20261209)

def seeds_of(df, alg, model, metric):
    s = df[(df.alg == alg) & (df.model == model)].sort_values('seed')
    want = list(SEEDS.get(model, s.seed))
    assert list(s.seed) == want, (alg, model, list(s.seed), want)
    return s[metric].to_numpy()

def boot(v):
    return v[rng.integers(0, len(v), (B, len(v)))].mean(1)

def ci(x):
    return np.percentile(x, [2.5, 97.5])

# ---- per model x stage summary (blind set)
summ = []
for alg in STAGES:
    for model in ['EX', 'ED', 'EXD-padr_nogate-a2b4'] + (['EXD-padr_nogate-a2b4noaug', 'EXD-padr_nogate-a2b1', 'EX-res-a2b4', 'EXD-res-a2b4'] if alg == 'kalman' else []):
        for met in METRICS:
            v = seeds_of(blind, alg, model, met)
            lo, hi = ci(boot(v))
            summ.append(dict(stage=alg, model=LABEL[model], metric=met, n_seeds=len(v), mean=v.mean(), sd_seeds=v.std(ddof=1), ci_lo=lo, ci_hi=hi))
summ = pd.DataFrame(summ)
summ.to_csv('full_study/blind_model_summary.csv', index=False)
for alg in ['linear_kalman', 'linear_nslms', 'linear_wrls', 'unprocessed']:
    t = bclips[alg]
    print(f"{alg:14s} st echo {t[t.scen=='st'].echo_mos.mean():.3f}  dt qual {t[t.scen=='dt'].deg_mos.mean():.3f}  dt echo {t[t.scen=='dt'].echo_mos.mean():.3f}  nst qual {t[t.scen=='nst'].deg_mos.mean():.3f}")
pd.set_option('display.width', 220)
print(summ.pivot_table(index=['stage', 'model'], columns='metric', values='mean', sort=False)[METRICS].round(3).to_string())

# ---- differences A2 - baseline per stage and averaged over the three stages
def diff_table(df, base, metrics=METRICS, stages=STAGES):
    out, draws = [], {}
    for met in metrics:
        per = []
        for alg in stages:
            a = seeds_of(df, alg, 'EXD-padr_nogate-a2b4', met); b = seeds_of(df, alg, base, met)
            d = boot(a) - boot(b); per.append(d)
            lo, hi = ci(d)
            out.append(dict(baseline=LABEL[base], metric=met, stage=alg, diff=a.mean() - b.mean(), ci_lo=lo, ci_hi=hi))
        avg = np.mean(per, axis=0)
        pt = np.mean([out[-k]['diff'] for k in range(1, len(stages) + 1)])
        lo, hi = ci(avg)
        out.append(dict(baseline=LABEL[base], metric=met, stage='mean of 3 stages', diff=pt, ci_lo=lo, ci_hi=hi))
        draws[met] = avg
    return pd.DataFrame(out), draws

dEX, drawsEX = diff_table(blind, 'EX')
dED, _ = diff_table(blind, 'ED')
diffs = pd.concat([dEX, dED])
diffs.to_csv('full_study/blind_A2_minus_baselines.csv', index=False)
print('\nA2 - RES E+X (blind set):'); print(dEX.round(3).to_string(index=False))
print('\nA2 - RES E+D̂ (blind set):'); print(dED.round(3).to_string(index=False))

# ---- F1 and F2
q = dEX.set_index(['metric', 'stage'])
f1a = q.loc[('dt_qual', 'mean of 3 stages')]; f1b = q.loc[('st_echo', 'mean of 3 stages')]
F1 = bool(f1a.ci_lo > 0 and f1b.ci_lo > -0.05)
per = dEX[(dEX.metric == 'dt_qual') & (dEX.stage != 'mean of 3 stages')]
F2 = bool((per['diff'] > 0).all() and (per.ci_lo > 0).sum() >= 2)
print(f"\nF1 dt quality, mean over stages: {f1a['diff']:+.3f} [{f1a.ci_lo:+.3f}, {f1a.ci_hi:+.3f}] (needs lower > 0)")
print(f"F1 st echo,   mean over stages: {f1b['diff']:+.3f} [{f1b.ci_lo:+.3f}, {f1b.ci_hi:+.3f}] (needs lower > -0.05)")
print('F1 met:', F1)
print('F2 per-stage dt quality > 0:', (per['diff'] > 0).tolist(), '| interval above 0:', (per.ci_lo > 0).tolist(), '| F2 met:', F2)

# ---- ablation rule (Kalman, blind set): ablated - A2
abl = []
for model in ['EXD-padr_nogate-a2b4noaug', 'EXD-padr_nogate-a2b1', 'EX-res-a2b4', 'EXD-res-a2b4']:
    r = dict(variant=LABEL[model], n_seeds=len(SEEDS[model]))
    for met in METRICS:
        a = seeds_of(blind, 'kalman', model, met); b = seeds_of(blind, 'kalman', 'EXD-padr_nogate-a2b4', met)
        d = boot(a) - boot(b); lo, hi = ci(d)
        r[f'{met}_diff'] = a.mean() - b.mean(); r[f'{met}_lo'] = lo; r[f'{met}_hi'] = hi
    r['removal lowers dt quality (CI<0)'] = bool(r['dt_qual_hi'] < 0)
    r['|st echo change| <= 0.05'] = bool(abs(r['st_echo_diff']) <= 0.05)
    r['component contributes'] = r['removal lowers dt quality (CI<0)'] and r['|st echo change| <= 0.05']
    abl.append(r)
abl = pd.DataFrame(abl)
abl.to_csv('full_study/blind_kalman_ablations.csv', index=False)
print('\nKalman ablations, variant - A2 (blind set):')
print(abl[['variant', 'n_seeds', 'dt_qual_diff', 'dt_qual_lo', 'dt_qual_hi', 'st_echo_diff', 'st_echo_lo', 'st_echo_hi', 'removal lowers dt quality (CI<0)', '|st echo change| <= 0.05', 'component contributes']].round(3).to_string(index=False))
json.dump(dict(F1=F1, F2=F2, B=B, rng_seed=20261209), open('full_study/criteria.json', 'w'))

# ---- notebook cell 22: held-out 300 recordings: A2 vs RES E+X / E+D-hat per stage
HSEEDS = {('kalman', 'EX'): range(4), ('kalman', 'ED'): range(4)}   # Kalman baselines on this set: seeds 0-3 (v2.2)
def hseeds(alg, model, metric):
    s = held[(held.alg == alg) & (held.model == model)].sort_values('seed')
    want = list(HSEEDS.get((alg, model), range(6)))
    assert list(s.seed) == want, (alg, model, list(s.seed))
    return s[metric].to_numpy()

hrows = []
for alg in STAGES:
    for base in ['EX', 'ED']:
        for met in METRICS:
            a = hseeds(alg, 'EXD-padr_nogate-a2b4', met); b = hseeds(alg, base, met)
            d = boot(a) - boot(b); lo, hi = ci(d)
            hrows.append(dict(stage=alg, baseline=LABEL[base], metric=met, n_A2=len(a), n_base=len(b),
                              A2=a.mean(), base=b.mean(), diff=a.mean() - b.mean(), ci_lo=lo, ci_hi=hi))
hdiff = pd.DataFrame(hrows)
hdiff.to_csv('full_study/heldout_A2_minus_baselines.csv', index=False)
print(hdiff[hdiff.metric.isin(['dt_qual', 'st_echo'])].round(3).to_string(index=False))
for alg in ['linear_kalman', 'linear_nslms', 'linear_wrls', 'unprocessed']:
    t = cclips[alg]
    print(f"{alg:14s} st echo {t[t.scen=='st'].echo_mos.mean():.3f}  dt qual {t[t.scen=='dt'].deg_mos.mean():.3f}")

# ---- notebook cell 24: independent recomputation of the headline blind-set numbers (csv module, separate bootstrap)
import csv, statistics, os
import numpy as np
D = RUNS + '/real_blind2022'

def run_means(name):
    st_e, dt_q = [], []
    with open(os.path.join(D, name + '.csv'), newline='') as f:
        for r in csv.DictReader(f):
            if r['scen'] == 'st': st_e.append(float(r['echo_mos']))
            elif r['scen'] == 'dt': dt_q.append(float(r['deg_mos']))
    return statistics.fmean(dt_q), statistics.fmean(st_e), len(dt_q), len(st_e)

def seed_vals(alg, code, seeds):
    vals = [run_means(f'{alg}_{code}_s{s}') for s in seeds]
    assert all(v[2] == 300 and v[3] == 300 for v in vals)
    return np.array([v[0] for v in vals]), np.array([v[1] for v in vals])

g = np.random.default_rng(777)
R = 10_000
def bmean(v):
    return np.array([g.choice(v, size=len(v), replace=True).mean() for _ in range(R)])

out = {}
per_q, per_e = [], []
for alg in ['kalman', 'nslms', 'wrls']:
    aq, ae = seed_vals(alg, 'EXD-padr_nogate-a2b4', range(6))
    bq, be = seed_vals(alg, 'EX', range(6))
    dq = bmean(aq) - bmean(bq); de = bmean(ae) - bmean(be)
    per_q.append(dq); per_e.append(de)
    print(f'{alg:6s} dt quality A2-EX {aq.mean() - bq.mean():+.4f} [{np.quantile(dq, .025):+.3f}, {np.quantile(dq, .975):+.3f}]   '
          f'st echo {ae.mean() - be.mean():+.4f} [{np.quantile(de, .025):+.3f}, {np.quantile(de, .975):+.3f}]')
mq, me = np.mean(per_q, 0), np.mean(per_e, 0)
print(f'mean of 3 stages: dt quality [{np.quantile(mq, .025):+.3f}, {np.quantile(mq, .975):+.3f}]  st echo [{np.quantile(me, .025):+.3f}, {np.quantile(me, .975):+.3f}]')
aq, ae = seed_vals('kalman', 'EXD-padr_nogate-a2b4', range(6))
for code in ['EXD-padr_nogate-a2b4noaug', 'EXD-padr_nogate-a2b1', 'EX-res-a2b4', 'EXD-res-a2b4']:
    q, e = seed_vals('kalman', code, range(4))
    dq = bmean(q) - bmean(aq)
    print(f'kalman {code:28s} dt quality {q.mean() - aq.mean():+.4f} [{np.quantile(dq, .025):+.3f}, {np.quantile(dq, .975):+.3f}]  st echo {e.mean() - ae.mean():+.4f}')

# ---- notebook cell 26: full-study report (tables from the computed results)
syn = pd.read_csv('full_study/synthetic_dt_pesq_by_model.csv')
fmt = lambda d, lo, hi: f'{d:+.3f} [{lo:+.3f}, {hi:+.3f}]'
NAMES = {'dt_qual': 'double-talk quality (deg MOS)', 'st_echo': 'far-end single-talk echo MOS', 'dt_echo': 'double-talk echo MOS', 'nst_qual': 'near-end single-talk quality'}

def diff_md(df):
    cols = ['kalman', 'nslms', 'wrls', 'mean of 3 stages']
    lines = ['| Metric | Kalman | NSLMS | wRLS | Mean of 3 stages |', '|---|---|---|---|---|']
    for met in METRICS:
        r = df[df.metric == met].set_index('stage')
        lines.append(f'| {NAMES[met]} | ' + ' | '.join(fmt(r.loc[c, 'diff'], r.loc[c, 'ci_lo'], r.loc[c, 'ci_hi']) for c in cols) + ' |')
    return '\n'.join(lines)

piv = summ.pivot_table(index=['stage', 'model'], columns='metric', values='mean', sort=False)[METRICS]
mm = ['| Stage | Model | Seeds | dt quality | st echo | dt echo | nst quality |', '|---|---|---|---|---|---|---|']
for (stage, model), r in piv.iterrows():
    n = int(summ[(summ.stage == stage) & (summ.model == model)].n_seeds.iloc[0])
    mm.append(f'| {stage} | {model} | {n} | ' + ' | '.join(f'{r[m]:.3f}' for m in METRICS) + ' |')
for alg in ['linear_kalman', 'linear_nslms', 'linear_wrls', 'unprocessed']:
    t = bclips[alg]
    mm.append(f"| {alg.replace('linear_', '')} | {'linear stage only' if alg != 'unprocessed' else 'microphone'} | – | "
              f"{t[t.scen=='dt'].deg_mos.mean():.3f} | {t[t.scen=='st'].echo_mos.mean():.3f} | {t[t.scen=='dt'].echo_mos.mean():.3f} | {t[t.scen=='nst'].deg_mos.mean():.3f} |")

ab = ['| Variant (Kalman) | Seeds | Δ dt quality | Δ st echo | Δ dt echo | Δ nst quality | Contributes by the rule |', '|---|---|---|---|---|---|---|']
for _, r in abl.iterrows():
    ab.append(f"| {r.variant} | {r.n_seeds} | {fmt(r.dt_qual_diff, r.dt_qual_lo, r.dt_qual_hi)} | {fmt(r.st_echo_diff, r.st_echo_lo, r.st_echo_hi)} | "
              f"{fmt(r.dt_echo_diff, r.dt_echo_lo, r.dt_echo_hi)} | {fmt(r.nst_qual_diff, r.nst_qual_lo, r.nst_qual_hi)} | {'yes' if r['component contributes'] else 'no'} |")

hd = ['| Stage | Baseline (seeds) | Δ dt quality | Δ st echo |', '|---|---|---|---|']
for (stage, base), g in hdiff.groupby(['stage', 'baseline'], sort=False):
    q = g.set_index('metric')
    hd.append(f"| {stage} | {base} ({int(q.loc['dt_qual', 'n_base'])}) | {fmt(q.loc['dt_qual', 'diff'], q.loc['dt_qual', 'ci_lo'], q.loc['dt_qual', 'ci_hi'])} | "
              f"{fmt(q.loc['st_echo', 'diff'], q.loc['st_echo', 'ci_lo'], q.loc['st_echo', 'ci_hi'])} |")

sy = ['| Stage | Model | Seeds | DT PESQ |', '|---|---|---|---|']
for _, r in syn.iterrows():
    sy.append(f"| {r.alg} | {r.Model} | {int(r['n seeds'])} | {r['all-seed mean']:.3f} |")

f1a = dEX[(dEX.metric == 'dt_qual') & (dEX.stage == 'mean of 3 stages')].iloc[0]
f1b = dEX[(dEX.metric == 'st_echo') & (dEX.stage == 'mean of 3 stages')].iloc[0]
report = f"""# Full study (PLAN v3.0 / v3.1): results on the ICASSP 2022 blind test set

Data: ICASSP 2022 AEC Challenge blind test set, 800 clips (300 double talk, 300 far-end single talk, 200 near-end single talk), 48 kHz files resampled to 16 kHz (amendment v3.1). AECMOS v4 (16 kHz model) on the segments this set's protocol rates. Linear stages Kalman, NSLMS, wRLS; {len(blind)} trained models scored, each on all 800 clips, no missing scores.

Statistics (as pre-registered): per model and stage, the mean over seeds of the clip-mean AECMOS; 95 % percentile intervals from 10,000 resamples of seeds within each model and stage (random seed 20261209). Differences resample the two models independently. The headline numbers were recomputed with separate code (csv module, bootstrap seed 777): identical point estimates, interval ends within 0.002.

## Pre-registered criteria

A2 (β = 4) − RES E+X, blind set, 6 seeds each:

{diff_md(dEX)}

- **F1** (double-talk quality, mean of the three stages, interval above 0; far-end single-talk echo lower bound above −0.05): quality {fmt(f1a['diff'], f1a.ci_lo, f1a.ci_hi)}, echo {fmt(f1b['diff'], f1b.ci_lo, f1b.ci_hi)}. **Not met** (the quality interval includes 0; the echo part is met).
- **F2** (quality difference above 0 on all three stages, interval above 0 on at least two): above 0 on Kalman and NSLMS, not on wRLS; no stage has its interval above 0. **Not met.**
- **Pre-registered outcome: F1 not met → benchmark paper on the official set, reporting the negative result.**

## Ablation rule (Kalman, blind set): variant − A2 (β = 4)

{chr(10).join(ab)}

A component counts only if removing it lowers double-talk quality with the interval below 0 and moves far-end single-talk echo by at most 0.05 (point estimate). Augmentation passes. Removing the asymmetric loss lowers quality but raises echo MOS by 0.097, so it is a trade-off and does not count. The recipe on a plain RES does not match A2: its double-talk quality is as high or higher, but its echo MOS is much lower, so neither "the PADR inputs raise quality" nor "the recipe alone gives A2" holds.

## Reported without thresholds

A2 − RES E+D̂, blind set:

{diff_md(dED)}

Model means, blind set (seed means; linear-stage and microphone rows are single runs):

{chr(10).join(mm)}

Held-out 300 recordings (AEC Challenge `datasets/real`, v2.2 selection; not the blind set; whole-clip rating). A2 seeds 0–5; Kalman baselines have seeds 0–3 on this set:

{chr(10).join(hd)}

Synthetic double-talk PESQ (test split, no added noise):

{chr(10).join(sy)}

## Deviations
- `13_full_study.bat`'s run filter left the A2 runs on NSLMS and wRLS out of the held-out scoring; `15_confirm_a2.bat` scored them after the blind set and before any analysis. No criterion uses these numbers.
"""
open('full_study/REPORT.md', 'w', encoding='utf-8').write(report)
print(report[:1800])
