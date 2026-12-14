"""Simulated double-talk PESQ of every trained model (test split, no added noise; 540 clips).

Reads   results/runs/*/*/eval.csv (per-clip PESQ written by evaluate.py on the PC)
Writes  results/full_study/synthetic_dt_pesq_by_run.csv, synthetic_dt_pesq_by_model.csv
Source  working-notebook cell 17; only the input path and the path parsing changed.
"""
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RUNS = os.path.join(ROOT, "results", "runs")          # per-clip scores, one folder per experiment
os.makedirs(os.path.join(ROOT, "results", 'full_study'), exist_ok=True)
os.chdir(os.path.join(ROOT, "results"))       # outputs are written relative to this folder

# ---- notebook cell 17: Synthetic DT PESQ of the new full-study runs vs. earlier seeds
import pandas as pd, glob, os, re, pathlib
R = RUNS
rows = []
for f in glob.glob(f'{R}/*/*/eval.csv'):
    stage_dir = pathlib.Path(f).parent.parent.name; run = pathlib.Path(f).parent.name   # portable form of f.split('/')[-3], [-2]
    d = pd.read_csv(f)
    t = d[(d.split == 'test') & (d.noise == 'none')]
    rows.append(dict(dir=stage_dir, run=run, n=len(t), pesq_dt=t.pesq_dt.mean()))
ev = pd.DataFrame(rows)
print(d.columns.tolist()[:30])
print(ev[ev.dir == 'full'].n.unique(), len(ev[ev.dir == 'full']))

def model_of(run):
    m = re.match(r'^(kalman|nslms|wrls|nlms|kalmandtd)_(.+)_s(\d+)$', run)
    return (m.group(1), m.group(2), int(m.group(3))) if m else (None, None, None)
ev[['alg', 'model', 'seed']] = ev.run.apply(lambda r: pd.Series(model_of(r)))
name = {'EX': 'RES E+X', 'ED': 'RES E+D̂', 'EXD-padr_nogate-a2b4': 'A2 β=4', 'EXD-padr_nogate-a2b4noaug': 'A2 no aug (abl.)',
        'EXD-padr_nogate-a2b1': 'A2 β=1 (abl.)', 'EX-res-a2b4': 'RES E+X + loss/aug (abl.)', 'EXD-res-a2b4': 'RES E+X+D̂ + loss/aug (abl.)'}
sel = ev[ev.alg.isin(['kalman', 'nslms', 'wrls']) & ev.model.isin(name.keys())].copy()
sel['Model'] = sel.model.map(name)
sel['new'] = sel.dir == 'full'
tab = sel.groupby(['alg', 'Model']).apply(lambda g: pd.Series({
    'new seeds': ','.join(str(s) for s in sorted(g[g.new].seed)),
    'new mean': g[g.new].pesq_dt.mean(),
    'earlier seeds': ','.join(str(s) for s in sorted(g[~g.new].seed)),
    'earlier mean': g[~g.new].pesq_dt.mean() if (~g.new).any() else float('nan'),
    'all-seed mean': g.pesq_dt.mean(), 'n seeds': len(g)}))
pd.set_option('display.width', 200)
print(tab.round(3).to_string())
os.makedirs('full_study', exist_ok=True)
tab.round(4).to_csv('full_study/synthetic_dt_pesq_by_model.csv')
sel.sort_values(['alg', 'Model', 'seed'])[['alg', 'Model', 'seed', 'dir', 'run', 'n', 'pesq_dt']].to_csv('full_study/synthetic_dt_pesq_by_run.csv', index=False)
