"""Development record: the pre-registered beta = 4 confirmation behind the Kalman stage on the 300 held-out real
recordings (four new seeds), plus seed-level differences and simulated PESQ of those seeds.

Reads   results/runs/real_confirm/*.csv, results/runs/real/kalman_ED_s0.csv, results/runs/real_confirm_guids.json,
        results/runs/{stageB,followup,method}/*/eval.csv
Writes  results/development/b4_confirm_per_run.csv, b4_confirm_vs_baselines.csv
Source  working-notebook cells 12, 14 (one Python session); only paths changed.
"""
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RUNS = os.path.join(ROOT, "results", "runs")          # per-clip scores, one folder per experiment
os.makedirs(os.path.join(ROOT, "results", 'development'), exist_ok=True)
os.chdir(os.path.join(ROOT, "results", "development"))       # outputs are written relative to this folder

# ---- notebook cell 12: apply the pre-registered beta=4 confirmation criterion on the held-out recordings
import pandas as pd, numpy as np, json, glob, os
R=RUNS
C=f'{R}/real_confirm'
new=json.load(open(os.path.join(RUNS, 'real_confirm_guids.json')))
old=set(pd.read_csv(f'{R}/real/kalman_ED_s0.csv').guid)
print('held-out GUIDs',len(new),'| overlap with first 300:',len(set(new)&old))
def summ(name):
    d=pd.read_csv(f'{C}/{name}.csv')
    assert d.guid.nunique()==300 and set(d.guid)==set(new), name
    g=lambda s,c: d.loc[d.scen==s,c].mean()
    return dict(st_echo=g('st','echo_mos'),dt_echo=g('dt','echo_mos'),dt_qual=g('dt','deg_mos'),nst_qual=g('nst','deg_mos'))
models={'mic (unprocessed)':['unprocessed'],'Kalman only':['linear_kalman'],'RES E':[f'kalman_E_s{s}' for s in (0,1)],
 'RES E+X':[f'kalman_EX_s{s}' for s in range(4)],'RES E+D':[f'kalman_ED_s{s}' for s in range(4)],
 'RES E+X+D':[f'kalman_EXD_s{s}' for s in (0,1)],'res_wide E+X+D':[f'kalman_EXD-res_wide_s{s}' for s in (0,1)],
 'PADR':[f'kalman_EXD-padr_s{s}' for s in (0,1)],'PADR no gate':[f'kalman_EXD-padr_nogate_s{s}' for s in (0,1)],
 'A2 b1':[f'kalman_EXD-padr_nogate-a2b1_s{s}' for s in (0,1)],'A2 b10':[f'kalman_EXD-padr_nogate-a2b10_s{s}' for s in (0,1)],
 'A2 b4 pilot seeds 0-1':[f'kalman_EXD-padr_nogate-a2b4_s{s}' for s in (0,1)],
 'A2 b4 new seeds 2-5':[f'kalman_EXD-padr_nogate-a2b4_s{s}' for s in range(2,6)]}
rows=[]
for m,names in models.items():
    for n in names:
        rows.append(dict(model=m,run=n,**summ(n)))
per=pd.DataFrame(rows); per.to_csv('b4_confirm_per_run.csv',index=False)
mets=['st_echo','dt_echo','dt_qual','nst_qual']
agg=per.groupby('model',sort=False)[mets].agg(['mean','std','count'])
tab=pd.DataFrame({m:agg[(m,'mean')] for m in mets}); tab['seeds']=agg[('st_echo','count')]
pd.set_option('display.width',200)
print(tab.round(3).to_string())
# primary criterion
ex=per[per.model=='RES E+X'][mets].mean()
nw=per[per.model=='A2 b4 new seeds 2-5'].set_index('run')
chk=pd.DataFrame({'st_echo':nw.st_echo,'st_echo > E+X mean':nw.st_echo>ex.st_echo,
                  'dt_qual':nw.dt_qual,'dt_qual > E+X mean':nw.dt_qual>ex.dt_qual})
print('\nE+X mean (seeds 0-3): st_echo %.3f  dt_qual %.3f'%(ex.st_echo,ex.dt_qual))
print(chk.round(3).to_string())
npass=int(chk['st_echo > E+X mean'].sum()+chk['dt_qual > E+X mean'].sum())
print(f'PRIMARY: {npass}/8 comparisons hold ->', 'PASS' if npass==8 else 'FAIL')

# ---- notebook cell 14: seed-level differences to E+X and E+D-hat, and synthetic PESQ of the new seeds
from scipy import stats
def seedvals(m,col): return per.loc[per.model==m,col].values
out=[]
for ref in ('RES E+X','RES E+D'):
    for col in mets:
        a=seedvals('A2 b4 new seeds 2-5',col); b=seedvals(ref,col)
        d=a.mean()-b.mean(); se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b))
        t,p=stats.ttest_ind(a,b,equal_var=False)
        out.append(dict(vs=ref,metric=col,diff=d,seed_SE=se,welch_t=t,p=p))
sec=pd.DataFrame(out); print(sec.round(3).to_string(index=False)); sec.to_csv('b4_confirm_vs_baselines.csv',index=False)
# seed spread
print('\nseed values dt_qual: E+X',seedvals('RES E+X','dt_qual').round(3),' A2b4 new',seedvals('A2 b4 new seeds 2-5','dt_qual').round(3))
print('seed values st_echo: E+X',seedvals('RES E+X','st_echo').round(3),' A2b4 new',seedvals('A2 b4 new seeds 2-5','st_echo').round(3),' E+D',seedvals('RES E+D','st_echo').round(3))
# synthetic DT PESQ (test, noise-free)
def dt(path):
    d=pd.read_csv(f'{R}/{path}/eval.csv'); d=d[(d.split=='test')&(d.noise=='none')]; return d.pesq_dt.mean()
syn={'RES E+X':[dt(p) for p in ['stageB/kalman_EX_s0','stageB/kalman_EX_s1','followup/kalman_EX_s2','followup/kalman_EX_s3']],
     'RES E+D':[dt(p) for p in ['stageB/kalman_ED_s0','stageB/kalman_ED_s1','followup/kalman_ED_s2','followup/kalman_ED_s3']],
     'A2 b4 pilot 0-1':[dt(f'method/kalman_EXD-padr_nogate-a2b4_s{s}') for s in (0,1)],
     'A2 b4 new 2-5':[dt(f'method/kalman_EXD-padr_nogate-a2b4_s{s}') for s in range(2,6)]}
for k,v in syn.items(): print(f'synthetic DT PESQ {k}: per seed {np.round(v,3)} mean {np.mean(v):.3f}')
