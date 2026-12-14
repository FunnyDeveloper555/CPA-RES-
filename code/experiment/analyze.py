"""Pre-registered analysis (PLAN.md §5-7): stratum means, paired bootstrap contrasts, criteria C1-C3, P1 go/no-go.
python analyze.py --runs runs --out analysis.md"""
import argparse, glob, os, json
import numpy as np
import pandas as pd

NB = 10000
RNG = np.random.default_rng(0)
ORDER = ['E', 'X', 'D', 'Y']
ERLE_CAP = 60.0


def key(inputs):
    return '+'.join(s for s in ORDER if s in inputs.split(','))


def load(runs_dirs):
    fs = [f for d in runs_dirs for f in glob.glob(os.path.join(d, '*', 'eval.csv'))]
    if not fs:
        raise SystemExit('no eval.csv found')
    df = pd.concat([pd.read_csv(f, dtype={'id': str}) for f in fs], ignore_index=True)
    df['set'] = df['inputs'].map(key)
    if 'arch' in df.columns:                       # proposed models: set name gets the architecture tag
        arch = df['arch'].fillna('res')
        df.loc[arch != 'res', 'set'] = df['set'] + ' ' + arch[arch != 'res']
    for c in ('path_change', 'ne_only'):
        df[c] = df[c].astype(str).str.lower() == 'true'
    # post-RES ERLE is unbounded when the output is nearly silent (noise-free single talk): cap per clip at
    # ERLE_CAP dB so a few near-zero outputs do not dominate stratum means (amendment v1.4)
    for c in [c for c in df.columns if c.startswith('erle')]:
        df[c] = df[c].clip(upper=ERLE_CAP)
    return df


def boot_ci(d):
    d = np.asarray(d, float); d = d[~np.isnan(d)]
    if len(d) < 5:
        return np.nan, np.nan, np.nan, len(d)
    idx = RNG.integers(0, len(d), (NB, len(d)))
    m = d[idx].mean(1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5)), len(d)


def contrast(df, alg, a, b, metric, filt):
    """per-clip mean over seeds of metric(a) - metric(b); also per-seed stratum means."""
    sub = df[(df.alg == alg) & filt(df)]
    pa = sub[sub.set == a].pivot_table(index=['split', 'id'], columns='seed', values=metric)
    pb = sub[sub.set == b].pivot_table(index=['split', 'id'], columns='seed', values=metric)
    common = pa.index.intersection(pb.index)
    if len(common) == 0:
        return None
    pa, pb = pa.loc[common], pb.loc[common]
    d = pa.mean(axis=1) - pb.mean(axis=1)
    mean, lo, hi, n = boot_ci(d.values)
    seeds = sorted(set(pa.columns) & set(pb.columns))
    per_seed = [float((pa[s] - pb[s]).mean()) for s in seeds]
    return dict(mean=mean, lo=lo, hi=hi, n=n, per_seed=per_seed)


def sig_pos(c):
    return c is not None and c['lo'] > 0 and all(v > 0 for v in c['per_seed'])


def sig_neg(c):
    return c is not None and c['hi'] < 0 and all(v < 0 for v in c['per_seed'])


T = lambda df: df.split == 'test'
CLEAN = lambda df: df.noise == 'none'
STRATA_H1 = {
    'strong NL':        (lambda df: T(df) & CLEAN(df) & (df.nl == 'strong'), {'erle': 'erle_post', 'pesq': 'pesq_dt'}),
    'pre-convergence':  (lambda df: T(df) & CLEAN(df), {'erle': 'erle_pre'}),
    'after path change': (lambda df: T(df) & CLEAN(df) & df.path_change, {'erle': 'erle_chg', 'pesq': 'pesq_dt'}),
    'delay error >= 10 ms': (lambda df: (df.split == 'delay') & (df.delay_ms >= 10), {'erle': 'erle_post', 'pesq': 'pesq_dt'}),
}
STRATA_H2 = {
    'T60 0.9 s, converged, no NL': (lambda df: T(df) & CLEAN(df) & (df.t60 == 0.9) & (df.nl == 'none') & ~df.path_change,
                                    {'erle': 'erle_post', 'pesq': 'pesq_dt'}),
}


def fmt(c):
    if c is None or np.isnan(c['mean']):
        return 'n/a'
    return f"{c['mean']:+.3f} [{c['lo']:+.3f}, {c['hi']:+.3f}] (n={c['n']}; seeds {', '.join(f'{v:+.3f}' for v in c['per_seed'])})"


def main():
    try:
        import sys
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')   # Windows console/redirect is cp1252
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', nargs='+', default=['runs'])
    ap.add_argument('--out', default='analysis.md')
    a = ap.parse_args()
    df = load(a.runs)
    L = ['# Analysis (pre-registered criteria, PLAN.md)', '']
    algs = sorted(df.alg.unique())
    # ---- descriptive table
    L += ['## Mean metrics per linear stage and input set (test split, noise-free; ERLE capped at 60 dB per clip)', '',
          '| alg | set | seeds | ERLE pre | ERLE post | ERLE chg | PESQ DT | SI-SDR DT | DSML | RESL |', '|---|---|---|---|---|---|---|---|---|---|']
    t = df[T(df) & CLEAN(df)]
    for (alg, st), g in t.groupby(['alg', 'set']):
        L.append(f"| {alg} | {st} | {g.seed.nunique()} | {g.erle_pre.mean():.2f} | {g.erle_post.mean():.2f} | "
                 f"{g.get('erle_chg', pd.Series(dtype=float)).mean():.2f} | {g.pesq_dt.mean():.3f} | {g.sisdr_dt.mean():.2f} | "
                 f"{g.dsml.mean():.2f} | {g.resl.mean():.2f} |")
    L.append('')
    verdict = {}
    for alg in algs:
        sets = set(df[df.alg == alg].set)
        if not {'E+X', 'E+D'} <= sets:
            continue
        L += [f'## {alg}: Δ = (E+X) − (E+D)', '']
        h1 = {'erle': False, 'pesq': False}; h2 = {'erle': False, 'pesq': False}
        for name, (filt, mets) in list(STRATA_H1.items()) + list(STRATA_H2.items()):
            for mk, col in mets.items():
                if col not in df.columns:
                    continue
                c = contrast(df, alg, 'E+X', 'E+D', col, filt)
                L.append(f'- {name} · {col}: {fmt(c)}')
                if name in STRATA_H1 and sig_pos(c):
                    h1[mk] = True
                if name in STRATA_H2 and sig_neg(c):
                    h2[mk] = True
        c1 = any(h1[m] and h2[m] for m in ('erle', 'pesq'))
        verdict[f'{alg} H1 (X wins somewhere)'] = h1
        verdict[f'{alg} H2 (D wins at long T60)'] = h2
        verdict[f'{alg} C1 sign flip'] = c1
        # P1 go/no-go: spread of stratum means of Δ
        strata = {
            'NL none': lambda d: T(d) & CLEAN(d) & (d.nl == 'none'), 'NL mild': lambda d: T(d) & CLEAN(d) & (d.nl == 'mild'),
            'NL strong': lambda d: T(d) & CLEAN(d) & (d.nl == 'strong'), 'T60 0.2': lambda d: T(d) & CLEAN(d) & (d.t60 == 0.2),
            'T60 0.9': lambda d: T(d) & CLEAN(d) & (d.t60 == 0.9), 'path change': lambda d: T(d) & CLEAN(d) & d.path_change,
            'no change': lambda d: T(d) & CLEAN(d) & ~d.path_change,
            'delay 0 ms': lambda d: (d.split == 'delay') & (d.delay_ms == 0),
            'delay 10 ms': lambda d: (d.split == 'delay') & (d.delay_ms == 10),
            'delay 30 ms': lambda d: (d.split == 'delay') & (d.delay_ms == 30)}
        spread = {}
        for col, thr in (('pesq_dt', 0.05), ('erle_post', 1.0)):
            ms = {n: contrast(df, alg, 'E+X', 'E+D', col, f) for n, f in strata.items()}
            vals = {n: c['mean'] for n, c in ms.items() if c is not None and not np.isnan(c['mean'])}
            if vals:
                spread[col] = (max(vals.values()) - min(vals.values()), thr, vals)
        L += ['', f'P1 check ({alg}): ' + '; '.join(f'{k}: spread {v[0]:.3f} (threshold {v[1]})' for k, v in spread.items())]
        verdict[f'{alg} P1 go'] = any(v[0] >= v[1] for v in spread.values())
        for k, v in spread.items():
            L.append(f'  {k} stratum means: ' + ', '.join(f'{n} {x:+.3f}' for n, x in v[2].items()))
        L.append('')
        # C2
        if {'E+D+Y', 'E+D'} <= sets:
            cn = contrast(df, alg, 'E+D+Y', 'E+D', 'dsnr', lambda d: T(d) & (d.noise != 'none'))
            cp = contrast(df, alg, 'E+D+Y', 'E+D', 'pesq_dt', lambda d: T(d) & CLEAN(d))
            ce = contrast(df, alg, 'E+D+Y', 'E+D', 'erle_post', lambda d: T(d) & CLEAN(d))
            L += [f'## {alg}: Y on top of E+D (C2)', f'- ΔSNR noisy: {fmt(cn)}', f'- PESQ DT clean: {fmt(cp)}', f'- ERLE post clean: {fmt(ce)}', '']
            verdict[f'{alg} C2'] = bool(sig_pos(cn) and cp and abs(cp['mean']) < 0.03 and ce and abs(ce['mean']) < 0.5)
    # C3
    stage_b = ['E', 'E+X', 'E+D']
    have = {alg: set(df[df.alg == alg].set) for alg in algs}
    if 'nlms' in have and all(set(stage_b) <= have.get(g, set()) for g in ('nlms', 'kalman', 'wrls')):
        t = df[T(df) & CLEAN(df)]
        piv = t.pivot_table(index='id', columns=['alg', 'set'], values='pesq_dt')

        def spread(alg, idx):
            m = piv.loc[idx, [(alg, s) for s in stage_b]].mean(axis=0).values
            return m.max() - m.min()
        ids = piv.dropna().index.values
        L += ['## C3: spread of DT PESQ across input sets (E, E+X, E+D)', '']
        c3 = True
        for alg in ('kalman', 'wrls'):
            diffs = []
            for _ in range(2000):
                idx = RNG.choice(ids, len(ids))
                diffs.append(spread('nlms', idx) - spread(alg, idx))
            lo = np.percentile(diffs, 2.5)
            L.append(f'- spread(nlms) − spread({alg}) = {np.mean(diffs):+.3f}, 95 % CI low {lo:+.3f}')
            c3 &= lo > 0
        verdict['C3'] = bool(c3)
    L += ['', '## Verdicts', '', '```', json.dumps(verdict, indent=1), '```']
    open(a.out, 'w', encoding='utf-8').write('\n'.join(L))
    print('\n'.join(L[-len(verdict) - 6:]))


if __name__ == '__main__':
    main()
