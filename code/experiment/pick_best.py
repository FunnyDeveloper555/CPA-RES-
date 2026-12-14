"""'Best of A' for Stage B (PLAN §4): the input set with the highest mean DT PESQ on the noise-free test clips,
averaged over all Stage A seeds. Prints the set (e.g. E,D,Y) and writes it to --out."""
import argparse
from analyze import load, T, CLEAN

ap = argparse.ArgumentParser()
ap.add_argument('--runs', nargs='+', required=True)
ap.add_argument('--out', required=True)
a = ap.parse_args()
df = load(a.runs)
t = df[T(df) & CLEAN(df) & (df.alg == 'nlms')]
m = t.groupby('set').pesq_dt.mean().sort_values(ascending=False)
seeds = t.groupby('set').seed.nunique()
print('Stage A mean DT PESQ (noise-free test):', ', '.join(f'{k} {v:.3f} ({seeds[k]} seeds)' for k, v in m.items()))
best = m.index[0].replace('+', ',')
open(a.out, 'w').write(best + '\n')
print('best of A:', best)
