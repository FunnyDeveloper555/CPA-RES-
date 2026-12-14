"""Development record: the A2 method pilot (gate G1 on simulated double-talk PESQ; real-recording dev/test split
used to choose beta = 4). Not used in the paper's tables; kept because Section 5.6 refers to these decisions.

Reads   results/runs/{stageA,stageB,method}/*/eval.csv, results/runs/real/*.csv
Writes  results/development/a2_g1_synthetic.csv, a2_real_by_seed.csv
Source  working-notebook cells 1, 3, 5, 7, 9 (one Python session); only the input path changed.
"""
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RUNS = os.path.join(ROOT, "results", "runs")          # per-clip scores, one folder per experiment
os.makedirs(os.path.join(ROOT, "results", 'development'), exist_ok=True)
os.chdir(os.path.join(ROOT, "results", "development"))       # outputs are written relative to this folder

# ---- notebook cell 1: inspect the A2 evaluation and real-recording score files
import pandas as pd, glob, os
R=RUNS
e=pd.read_csv(f'{R}/method/kalman_EXD-padr_nogate-a2b4_s0/eval.csv')
print(e.shape); print(list(e.columns)); print(e.head(3).T)
r=pd.read_csv(f'{R}/real/kalman_EXD-padr_nogate-a2b4_s0.csv')
print(r.shape); print(list(r.columns)); print(r.head(3).T)
print(r.iloc[:,:3].nunique())

# ---- notebook cell 3: check how the earlier DT PESQ baseline was averaged
import numpy as np, hashlib
def ev(path):
    d=pd.read_csv(f'{R}/{path}/eval.csv')
    return d
# check reproduction of the PADR-pilot baseline number (Kalman E+D 2.189)
for p in ['stageB/kalman_ED_s0','stageB/kalman_ED_s1']:
    d=ev(p)
    print(p, d.split.value_counts().to_dict(),
          'test', round(d.loc[d.split=='test','pesq_dt'].mean(),4),
          'test+delay', round(d.loc[d.split.isin(['test','delay']),'pesq_dt'].mean(),4))

# ---- notebook cell 5: G1: A2 minus each baseline in DT PESQ per seed
def dt(path):
    d=pd.read_csv(f'{R}/{path}/eval.csv')
    d=d[(d.split=='test')&(d.noise=='none')]
    return d['pesq_dt'].mean()
base={'kalman':{'RES E+D':'stageB/kalman_ED_s{s}','RES E+X+D':'method/kalman_EXD_s{s}','res_wide E+X+D':'method/kalman_EXD-res_wide_s{s}'},
      'nlms':{'RES E+D':'stageA/nlms_ED_s{s}','RES E+X+D':'stageA/nlms_EXD_s{s}','res_wide E+X+D':'method/nlms_EXD-res_wide_s{s}'}}
models={'padr_nogate':'method/{a}_EXD-padr_nogate_s{s}', **{f'A2 b{b}':f'method/{{a}}_EXD-padr_nogate-a2b{b}_s{{s}}' for b in (1,4,10)}}
rows=[]
for a in ('kalman','nlms'):
    for s in (0,1):
        bv={k:dt(v.format(s=s)) for k,v in base[a].items()}
        for m,p in models.items():
            v=dt(p.format(a=a,s=s))
            rows.append(dict(alg=a,seed=s,model=m,pesq=v,**{f'd_{k}':v-bv[k] for k in bv}))
        rows.append(dict(alg=a,seed=s,model='(baselines)',pesq=np.nan,**{f'd_{k}':bv[k] for k in bv}))
g1=pd.DataFrame(rows)
pd.set_option('display.width',200)
print(g1.round(3).to_string(index=False))
# G1 per model: min over seeds and baselines of delta
dcols=[c for c in g1 if c.startswith('d_')]
s=g1[g1.model!='(baselines)'].groupby(['model','alg'])[dcols].min()
s['min_delta']=s.min(axis=1); s['G1 (>+0.03)']=s.min_delta>0.03
print(s.round(3))
g1.to_csv('a2_g1_synthetic.csv',index=False)

# ---- notebook cell 7: real recordings on a dev/test split; beta chosen on dev
def real(name):
    d=pd.read_csv(f'{R}/real/{name}.csv'); return d
g=pd.read_csv(f'{R}/real/kalman_ED_s0.csv').guid.unique()
dev=set(x for x in g if int(hashlib.md5(x.encode()).hexdigest(),16)%3==0)
print('GUIDs',len(g),'dev',len(dev),'test',len(g)-len(dev))
sets={'RES E+D':'{a}_ED_s{s}','RES E+X':'{a}_EX_s{s}','RES E+X+D':'{a}_EXD_s{s}','res_wide E+X+D':'{a}_EXD-res_wide_s{s}',
      'padr_nogate':'{a}_EXD-padr_nogate_s{s}', **{f'A2 b{b}':f'{{a}}_EXD-padr_nogate-a2b{b}_s{{s}}' for b in (1,4,10)}}
out=[]
for a in ('kalman','nlms'):
    for m,p in sets.items():
        for s in (0,1):
            d=real(p.format(a=a,s=s)); d['part']=np.where(d.guid.isin(dev),'dev','test')
            for part,dd in d.groupby('part'):
                st=dd[dd.scen=='st']; dtt=dd[dd.scen=='dt']; nst=dd[dd.scen=='nst']
                out.append(dict(alg=a,model=m,seed=s,part=part,st_echo=st.echo_mos.mean(),
                                dt_echo=dtt.echo_mos.mean(),dt_qual=dtt.deg_mos.mean(),nst_qual=nst.deg_mos.mean()))
rr=pd.DataFrame(out)
m=rr.groupby(['alg','part','model'],sort=False)[['st_echo','dt_echo','dt_qual','nst_qual']].mean()
print(m.round(3).to_string())
rr.to_csv('a2_real_by_seed.csv',index=False)
# beta selection on dev
for a,crit in (('kalman','dt_qual'),('nlms','nst_qual')):
    dv=m.loc[(a,'dev')]; ref=dv.loc['RES E+D','st_echo']-0.05
    cand=dv.loc[[f'A2 b{b}' for b in (1,4,10)]]
    ok=cand[cand.st_echo>=ref]
    print(f'\n{a}: dev st_echo floor {ref:.3f}; candidates:\n', cand[['st_echo',crit]].round(3).to_string())
    print(' eligible:', list(ok.index), '-> chosen:', ok[crit].idxmax() if len(ok) else None)

# ---- notebook cell 9: G2 on test recordings with per-seed values
ps=rr.pivot_table(index=['alg','part','model'],columns='seed',values=['st_echo','dt_qual']).round(3)
print(ps.loc['kalman'].loc['test'].to_string())
# 4-seed Kalman baselines on test (as in the PADR-pilot real_analysis)
for m,p in (('RES E+D','kalman_ED_s{s}'),('RES E+X','kalman_EX_s{s}')):
    v=[]
    for s in range(4):
        d=real(p.format(s=s)); d=d[~d.guid.isin(dev)]
        v.append((d[d.scen=='st'].echo_mos.mean(), d[d.scen=='dt'].deg_mos.mean()))
    v=np.array(v); print(m,'4 seeds test: st_echo',v[:,0].round(3),'mean',v[:,0].mean().round(3),'| dt_qual',v[:,1].round(3),'mean',v[:,1].mean().round(3))
t=m_=rr[(rr.alg=='kalman')&(rr.part=='test')].groupby('model')[['st_echo','dt_qual']].mean()
for b in ('A2 b1','A2 b4','A2 b10','padr_nogate'):
    print(b,'test: st_echo - (E+D -0.05) =',round(t.loc[b,'st_echo']-(t.loc['RES E+D','st_echo']-0.05),3),
          '| dt_qual - (E+X -0.05) =',round(t.loc[b,'dt_qual']-(t.loc['RES E+X','dt_qual']-0.05),3))
