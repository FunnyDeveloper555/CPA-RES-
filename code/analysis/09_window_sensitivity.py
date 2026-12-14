"""Sensitivity of the 2023 results to the rated segment (Section 6.1): double talk scored on the final third
of each clip, near-end single talk scored over the whole clip in 20-s pieces (scores from
code/experiment/real_eval_sens.py), compared with the planned scoring. In the code, A2 is the internal tag of CPA-RES.

Reads   results/runs/real_blind2023/*.csv (planned), results/runs/real_blind2023_sens/*.csv (sensitivity)
Writes  results/window_sensitivity_2023.csv
Method  10,000 resamples; generator seed 20261209 for the planned scores and 20261211 for the sensitivity scores.
"""
import os
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(os.path.join(ROOT, "results"))
import numpy as np, pandas as pd, glob, os, re
SENS='runs/real_blind2023_sens'
PLAN='runs/real_blind2023'
A2='EXD-padr_nogate-a2b4'; STAGES=['kalman','nslms','wrls']; B=10000
METRICS={'dt echo':('dt','echo_mos'),'dt quality':('dt','deg_mos'),'nst quality':('nst','deg_mos')}
ABL={'Without perturbations':'EXD-padr_nogate-a2b4noaug','beta = 1':'EXD-padr_nogate-a2b1','RES E+X with recipe':'EX-res-a2b4','RES E+X+Dhat with recipe':'EXD-res-a2b4'}
def load(d):
    out={}
    for f in sorted(glob.glob(os.path.join(d,'*_s*.csv'))):
        m=re.match(r'(kalman|nslms|wrls)_(.+)_s(\d+)\.csv',os.path.basename(f))
        if m: out[(m[1],m[2],int(m[3]))]=pd.read_csv(f).set_index(['guid','scen'])
    return out
def mats(data):
    res={}
    for met,(sc,col) in METRICS.items():
        ref=None; d={}
        for (st,mo,sd),df in sorted(data.items()):
            s=df.xs(sc,level='scen')[col]
            if ref is None: ref=sorted(s.index)
            assert len(s)==len(ref) and not s.isna().any()
            d.setdefault((st,mo),[]).append(s.loc[ref].to_numpy())
        res[met]={k:np.vstack(v) for k,v in d.items()}
    return res
def boot(M,pairs,rng,mode):
    n=next(iter(M.values())).shape[1]
    W=np.full((B,n),1.0/n) if mode=='seeds' else rng.multinomial(n,np.full(n,1.0/n),size=B)/n
    def draw(k):
        S=M[k]@W.T; idx=rng.integers(0,S.shape[0],size=(S.shape[0],B)); return np.take_along_axis(S,idx,0).mean(0)
    est=np.mean([M[a].mean()-M[b].mean() for a,b in pairs]); dr=np.mean([draw(a)-draw(b) for a,b in pairs],0)
    return est,np.percentile(dr,2.5),np.percentile(dr,97.5)
S=load(SENS); P=load(PLAN); print(len(S),'sensitivity files;', len(P),'planned'); assert set(S)==set(P)
MS=mats(S); MP=mats(P); print({m:next(iter(MS[m].values())).shape for m in MS})
rows=[]
for tag,MM,seed in (('planned',MP,20261209),('sensitivity',MS,20261211)):
    rng=np.random.default_rng(seed)
    for met in METRICS:
        M=MM[met]; comps=[]
        for base,bn in (('EX','A2 - RES E+X'),('ED','A2 - RES E+D')):
            comps.append((bn,'mean of 3',[((s,A2),(s,base)) for s in STAGES]))
            comps+= [(bn,s,[((s,A2),(s,base))]) for s in STAGES]
        comps+=[(vn+' - A2','kalman',[(('kalman',vm),('kalman',A2))]) for vn,vm in ABL.items()]
        for cn,stg,pairs in comps:
            r={'scores':tag,'comparison':cn,'stage':stg,'metric':met}
            for mode in ('seeds','both'):
                e,lo,hi=boot(M,pairs,rng,mode); r['estimate']=round(e,4); r[mode+'_lo']=round(lo,4); r[mode+'_hi']=round(hi,4)
            rows.append(r)
out=pd.DataFrame(rows); out.to_csv('window_sensitivity_2023.csv',index=False)
w=out.pivot_table(index=['comparison','stage','metric'],columns='scores',values=['estimate','seeds_lo','seeds_hi','both_lo','both_hi'])
w.columns=[f'{a}_{b[:4]}' for a,b in w.columns]
pd.set_option('display.width',260); pd.set_option('display.max_rows',200)
print(w[['estimate_plan','seeds_lo_plan','seeds_hi_plan','estimate_sens','seeds_lo_sens','seeds_hi_sens','both_lo_sens','both_hi_sens']].to_string())
# absolute means, and how much each model's score moved
for met in METRICS:
    print(met, {mo:(round(np.mean([MP[met][(s,mo)].mean() for s in STAGES]),3), round(np.mean([MS[met][(s,mo)].mean() for s in STAGES]),3)) for mo in (A2,'EX','ED')})
# identical nst rows for clips <= 25 s? share of clips unchanged
a=MP['nst quality'][('kalman',A2)]; b=MS['nst quality'][('kalman',A2)]; print('nst clips with unchanged score (kalman A2):',int((np.abs(a-b)<1e-4).all(0).sum()),'of',a.shape[1], '; clip-level corr %.3f'%np.corrcoef(a.mean(0),b.mean(0))[0,1])
a=MP['dt quality'][('kalman',A2)]; b=MS['dt quality'][('kalman',A2)]; print('dt quality clip-level corr %.3f'%np.corrcoef(a.mean(0),b.mean(0))[0,1])
