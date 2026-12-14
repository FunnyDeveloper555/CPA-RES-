"""Summarise the real-recording AECMOS check (real_eval.py output) into a markdown report.
python real_analyze.py --runs C:\\data\\res_study_runs --out C:\\data\\res_study_runs\\real\\real_analysis.md"""
import argparse, glob, os, re, sys
import numpy as np
import pandas as pd

RNG = np.random.default_rng(0)


def load(res_dir):
    rows = []
    for p in glob.glob(os.path.join(res_dir, '*.csv')):
        name = os.path.splitext(os.path.basename(p))[0]
        d = pd.read_csv(p)
        m = re.match(r'^([a-z]+)_([EXDY]+)(?:-(.+))?_s(\d+)$', name)
        if m:
            d['alg'], d['seed'] = m.group(1), int(m.group(4))
            d['set'] = '+'.join(m.group(2)) + (' ' + m.group(3) if m.group(3) else '')
        elif name.startswith('linear_'):
            d['alg'], d['set'], d['seed'] = name[7:], 'AEC only', 0
        elif name == 'unprocessed':
            d['alg'], d['set'], d['seed'] = 'none', 'mic', 0
        else:
            continue
        rows.append(d)
    return pd.concat(rows, ignore_index=True)


def boot_ci(v, B=4000):
    v = np.asarray(v, float)
    m = v[RNG.integers(0, len(v), (B, len(v)))].mean(1)
    return v.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def contrast(df, alg, a, b, scen, col):
    """Per-clip difference of seed means + per-seed means (paired seeds present in both sets)."""
    t = df[(df.alg == alg) & (df.scen == scen)]
    pa = t[t.set == a].pivot_table(index='guid', columns='seed', values=col)
    pb = t[t.set == b].pivot_table(index='guid', columns='seed', values=col)
    seeds = sorted(set(pa.columns) & set(pb.columns))
    if not seeds:
        return None
    d = pa[seeds] - pb[seeds]
    per = d.mean(axis=0).values
    mean, lo, hi = boot_ci(d.mean(axis=1).values)
    se = per.std(ddof=1) / np.sqrt(len(per)) if len(per) > 1 else np.nan
    return dict(mean=mean, lo=lo, hi=hi, per=per, se=se, n=len(d))


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    df = load(os.path.join(a.runs, 'real'))
    L = ['# Real-recording check: official AECMOS v4 on AEC Challenge real recordings', '',
         'st = far-end single talk (echo MOS matters), dt = double talk (echo and degradation MOS), nst = near-end single talk',
         '(degradation MOS). Higher is better. Seed means per clip, then mean over clips. NLMS: st and nst only.', '']
    for scen in ('st', 'dt', 'nst'):
        t = df[df.scen == scen]
        L += [f'## {scen}', '', '| linear AEC | set | seeds | echo MOS | deg MOS | clips |', '|---|---|---|---|---|---|']
        g = t.groupby(['alg', 'set', 'guid'])[['echo_mos', 'deg_mos']].mean().groupby(['alg', 'set']).mean()
        ns = t.groupby(['alg', 'set']).seed.nunique()
        nc = t.groupby(['alg', 'set']).guid.nunique()
        for (alg, s), r in g.iterrows():
            L.append(f'| {alg} | {s} | {ns[(alg, s)]} | {r.echo_mos:.3f} | {r.deg_mos:.3f} | {nc[(alg, s)]} |')
        L.append('')
    L += ['## Contrasts (paired by clip; CI = clip bootstrap of seed means; SE = across seeds)', '']
    for alg in ('nlms', 'nslms', 'kalman', 'wrls'):
        for a_, b_ in (('E+X', 'E+D'), ('E+D+Y', 'E+D'), ('E+D', 'E')):
            for scen in ('st', 'dt', 'nst'):
                for col in ('echo_mos', 'deg_mos'):
                    if scen == 'st' and col == 'deg_mos' or scen == 'nst' and col == 'echo_mos':
                        continue
                    c = contrast(df, alg, a_, b_, scen, col)
                    if c:
                        per = ', '.join(f'{v:+.3f}' for v in c['per'])
                        L.append(f'- {alg} {a_} − {b_} · {scen} {col}: {c["mean"]:+.3f} [{c["lo"]:+.3f}, {c["hi"]:+.3f}], '
                                 f'seeds {per}, SE {c["se"]:.3f} (n={c["n"]})')
    open(a.out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
