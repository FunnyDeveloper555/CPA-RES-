"""Exploratory recording-level check (Sections 5.6 and 6.1): intervals for the same differences when the
recordings are resampled as well as the seeds, and the leave-one-seed-out range of the three criteria.
Not part of the pre-specified analysis. In the code, A2 is the internal tag of CPA-RES.

Reads   results/runs/real_blind2023/*.csv, results/runs/real_blind2022/*.csv
Writes  results/recording_level_intervals.csv
Method  10,000 resamples, generator seed 20261210. "seeds": seeds resampled, recordings fixed (as in the paper's
        main intervals); "clips": recordings resampled within a scenario, seeds fixed; "both": both resampled.
        One draw of recordings is shared by all models and stages.
"""
import os
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(os.path.join(ROOT, "results"))
import numpy as np, pandas as pd, glob, os, re, json
RUNS='runs'
A2='EXD-padr_nogate-a2b4'; STAGES=['kalman','nslms','wrls']
METRICS={'st echo':('st','echo_mos'),'dt echo':('dt','echo_mos'),'dt quality':('dt','deg_mos'),'nst quality':('nst','deg_mos')}
ABL={'Without perturbations':'EXD-padr_nogate-a2b4noaug','beta = 1':'EXD-padr_nogate-a2b1','RES E+X with recipe':'EX-res-a2b4','RES E+X+Dhat with recipe':'EXD-res-a2b4'}
B=10000
def load(d):
    out={}
    for f in sorted(glob.glob(os.path.join(d,'*_s*.csv'))):
        m=re.match(r'(kalman|nslms|wrls)_(.+)_s(\d+)\.csv',os.path.basename(f))
        if not m: continue
        out[(m[1],m[2],int(m[3]))]=pd.read_csv(f).set_index(['guid','scen'])
    return out
def mats(data):
    # per metric: dict (stage,model)-> array seeds x clips, common clip order
    res={}
    for met,(sc,col) in METRICS.items():
        ref=None; d={}
        for (st,mo,sd),df in data.items():
            s=df.xs(sc,level='scen')[col]
            if ref is None: ref=sorted(s.index)
            assert len(s)==len(ref) and not s.isna().any()
            d.setdefault((st,mo),[]).append(s.loc[ref].to_numpy())
        res[met]={k:np.vstack(v) for k,v in d.items()}
    return res
def boot(M, pairs, rng, mode):
    """pairs: list of (key_a,key_b); returns estimate and B draws of mean over pairs of (a-b).
    mode: 'seeds' (clips fixed), 'clips' (seeds fixed), 'both'."""
    n=next(iter(M.values())).shape[1]
    if mode=='seeds': W=np.full((B,n),1.0/n)
    else: W=rng.multinomial(n,np.full(n,1.0/n),size=B)/n      # same resampled recordings for every model and stage
    def draw(k):
        S=M[k]@W.T                                            # seeds x B
        if mode=='clips': return S.mean(0)
        idx=rng.integers(0,S.shape[0],size=(S.shape[0],B))
        return np.take_along_axis(S,idx,0).mean(0)
    est=np.mean([M[a].mean()-M[b].mean() for a,b in pairs])
    dr=np.mean([draw(a)-draw(b) for a,b in pairs],0)
    return est,np.percentile(dr,2.5),np.percentile(dr,97.5)
rows=[]; rng=np.random.default_rng(20261210)
for label,folder in (('2023','real_blind2023'),('2022','real_blind2022')):
    data=load(os.path.join(RUNS,folder)); MM=mats(data)
    print(label,len(data),'models;', {m:next(iter(MM[m].values())).shape[1] for m in MM})
    for met in METRICS:
        M=MM[met]
        comps=[]
        for base,bn in (('EX','A2 - RES E+X'),('ED','A2 - RES E+D')):
            comps.append((bn,'mean of 3',[((s,A2),(s,base)) for s in STAGES]))
            for s in STAGES: comps.append((bn,s,[((s,A2),(s,base))]))
        for vn,vm in ABL.items(): comps.append((vn+' - A2','kalman',[(('kalman',vm),('kalman',A2))]))
        for cn,stg,pairs in comps:
            r={'set':label,'comparison':cn,'stage':stg,'metric':met}
            for mode in ('seeds','clips','both'):
                e,lo,hi=boot(M,pairs,rng,mode); r['estimate']=round(e,4); r[mode+'_lo']=round(lo,4); r[mode+'_hi']=round(hi,4)
            rows.append(r)
    # leave-one-seed-out on the three criteria
    for met in ('st echo','dt quality','nst quality'):
        M=MM[met]; v=[]
        for k in range(6):
            keep=[i for i in range(6) if i!=k]
            v.append(np.mean([M[(s,A2)][keep].mean()-M[(s,'EX')][keep].mean() for s in STAGES]))
        print('  leave-one-seed-out',label,met,'min %.3f max %.3f'%(min(v),max(v)))
        rows.append({'set':label,'comparison':'A2 - RES E+X, leave-one-seed-out','stage':'mean of 3','metric':met,'estimate':None,'loso_min':round(min(v),4),'loso_max':round(max(v),4)})
out=pd.DataFrame(rows); out.to_csv('recording_level_intervals.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',200)
f=lambda d:d[['set','comparison','stage','metric','estimate','seeds_lo','seeds_hi','clips_lo','clips_hi','both_lo','both_hi']]
print(f(out[(out.stage=='mean of 3')&out.estimate.notna()]).to_string(index=False))
print(f(out[(out.stage!='mean of 3')&(out.metric.isin(['dt quality','st echo']))&out.estimate.notna()]).to_string(index=False))
