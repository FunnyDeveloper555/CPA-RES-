"""Secondary checks in Table 6 and Section 6.5: A2 minus each baseline on the 300 held-out real recordings
(AECMOS) and on simulated double talk (wideband PESQ), with 95 % intervals from 10,000 resamples of seeds.

Reads   results/full_study/heldout_seed_means.csv, results/full_study/synthetic_dt_pesq_by_run.csv
        (from 02_full_study_2022.py and 01_synthetic_pesq.py)
Writes  results/secondary/heldout300_A2_minus_EX.csv, results/secondary/synthetic_pesq_differences.csv
Source  working-notebook cells 63 and 66. Each cell starts its own random generator (seed 20261209) and draws in the
        order below, so the intervals match the paper exactly. The cells only printed their results; the rows
        are now also written to the two CSV files.
"""
import os

import numpy as np
import pandas as pd

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(os.path.join(ROOT, "results"))
os.makedirs("secondary", exist_ok=True)


def make_boot(rng):
    def boot_diff(a, b, B=10000):
        a, b = np.asarray(a, float), np.asarray(b, float)
        ia = rng.integers(0, len(a), (B, len(a))); ib = rng.integers(0, len(b), (B, len(b)))
        d = a[ia].mean(1) - b[ib].mean(1)
        return a.mean() - b.mean(), np.percentile(d, 2.5), np.percentile(d, 97.5)
    return boot_diff


# ---- notebook cell 63: held-out 300 recordings, A2 - RES E+X (seed resampling, 10,000)
h = pd.read_csv("full_study/heldout_seed_means.csv")
boot_diff = make_boot(np.random.default_rng(20261209))
rows = []
print("held-out 300, A2 - RES E+X (seed resampling, 10,000)")
for alg in ["kalman", "nslms", "wrls"]:
    for met in ["st_echo", "dt_qual", "nst_qual", "dt_echo"]:
        a = h[(h.alg == alg) & (h.model == "EXD-padr_nogate-a2b4")][met]
        b = h[(h.alg == alg) & (h.model == "EX")][met]
        est, lo, hi = boot_diff(a, b)
        print(f"{alg:7s} {met:9s} {est:+.3f} [{lo:+.3f}, {hi:+.3f}]  n={len(a)} vs {len(b)}")
        rows.append(dict(stage=alg, metric=met, comparison="A2 - RES E+X", n_A2=len(a), n_base=len(b), diff=est, lo=lo, hi=hi))
pd.DataFrame(rows).to_csv("secondary/heldout300_A2_minus_EX.csv", index=False)

# ---- notebook cell 66: simulated double-talk PESQ differences with seed-bootstrap intervals
r = pd.read_csv("full_study/synthetic_dt_pesq_by_run.csv")
boot_diff = make_boot(np.random.default_rng(20261209))
print(r.groupby(["alg", "Model"]).pesq_dt.agg(["mean", "std", "count"]).round(3).to_string())
rows = []
for alg in ["kalman", "nslms", "wrls"]:
    a = r[(r.alg == alg) & (r.Model == "A2 β=4")].pesq_dt
    for bm in ["RES E+X", "RES E+D̂"]:
        b = r[(r.alg == alg) & (r.Model == bm)].pesq_dt
        est, lo, hi = boot_diff(a, b)
        print(f"{alg:7s} A2 - {bm:9s} {est:+.3f} [{lo:+.3f}, {hi:+.3f}]")
        rows.append(dict(stage=alg, comparison=f"A2 - {bm}", n_a=len(a), n_b=len(b), diff=est, lo=lo, hi=hi))
a = r[(r.alg == "kalman") & (r.Model == "A2 β=4")].pesq_dt
for vm in ["A2 no aug (abl.)", "A2 β=1 (abl.)", "RES E+X + loss/aug (abl.)", "RES E+X+D̂ + loss/aug (abl.)"]:
    v = r[(r.alg == "kalman") & (r.Model == vm)].pesq_dt
    est, lo, hi = boot_diff(v, a)
    print(f"kalman {vm:30s} - A2: {est:+.3f} [{lo:+.3f}, {hi:+.3f}]")
    rows.append(dict(stage="kalman", comparison=f"{vm} - A2", n_a=len(v), n_b=len(a), diff=est, lo=lo, hi=hi))
pd.DataFrame(rows).to_csv("secondary/synthetic_pesq_differences.csv", index=False)
