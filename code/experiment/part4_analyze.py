"""Part 4 (PLAN v4.0) analysis: E1/Q1/Q2 for A2 - RES E+X on a blind test set.

Usage inside a Python kernel:
    exec(open('part4_analyze.py').read()); out = run(csv_dir, out_dir, label)

Statistics as PLAN v3.0/v4.0: per model and stage, the seed mean of clip-mean
AECMOS v4; 95 % percentile intervals from 10,000 resamples of seeds within each
model x stage, the two models of a difference resampled independently, the
differences averaged over the three stages within each resample; seed 20261209.
"""
import json
import pathlib
import random
import re

import numpy as np
import pandas as pd

STAGES = ["kalman", "nslms", "wrls"]
A2 = "EXD-padr_nogate-a2b4"
BASELINES = {"RES E+X": "EX", "RES E+D̂": "ED"}
ABLATIONS = {
    "A2 no augmentation": "EXD-padr_nogate-a2b4noaug",
    "A2 β=1 (no asym. loss)": "EXD-padr_nogate-a2b1",
    "RES E+X + recipe": "EX-res-a2b4",
    "RES E+X+D̂ + recipe": "EXD-res-a2b4",
}
METRICS = {  # name -> (scenario, column)
    "st_echo": ("st", "echo_mos"),
    "dt_qual": ("dt", "deg_mos"),
    "nst_qual": ("nst", "deg_mos"),
    "dt_echo": ("dt", "echo_mos"),
}
EXPECTED_ROWS = {"st": 300, "dt": 300, "nst": 200}
B = 10_000
SEED = 20261209
MARGIN = -0.05


def load(csv_dir):
    rows, problems = [], []
    for f in sorted(pathlib.Path(csv_dir).glob("*.csv")):
        m = re.match(r"^(kalman|nslms|wrls)_(.+)_s(\d+)$", f.stem)
        if not m:
            continue
        d = pd.read_csv(f)
        counts = d["scen"].value_counts().to_dict()
        n_nan = int(d[["echo_mos", "deg_mos"]].isna().sum().sum())
        if counts != EXPECTED_ROWS or n_nan:
            problems.append(f"{f.name}: rows {counts}, NaN {n_nan}")
        rec = {"stage": m[1], "model": m[2], "seed": int(m[3]), "rows": len(d), "nan": n_nan}
        for k, (sc, col) in METRICS.items():
            rec[k] = d.loc[d["scen"] == sc, col].mean()
        rows.append(rec)
    return pd.DataFrame(rows), problems


def expected_files():
    want = []
    for st in STAGES:
        for mdl in ["EX", "ED", A2]:
            want += [f"{st}_{mdl}_s{s}" for s in range(6)]
    for mdl in ABLATIONS.values():
        want += [f"kalman_{mdl}_s{s}" for s in range(4)]
    return want


def seedvals(sm, stage, model, metric):
    v = sm[(sm.stage == stage) & (sm.model == model)].sort_values("seed")[metric].to_numpy()
    return v


def boot(sm, model_a, model_b, metric, stages, rng):
    """Difference model_a - model_b, averaged over stages; returns est, lo, hi."""
    acc = np.zeros(B)
    est = []
    for st in stages:
        a = seedvals(sm, st, model_a, metric)
        b = seedvals(sm, st, model_b, metric)
        ia = rng.integers(0, len(a), size=(B, len(a)))
        ib = rng.integers(0, len(b), size=(B, len(b)))
        acc += a[ia].mean(1) - b[ib].mean(1)
        est.append(a.mean() - b.mean())
    acc /= len(stages)
    lo, hi = np.percentile(acc, [2.5, 97.5])
    return float(np.mean(est)), float(lo), float(hi)


def boot_loop(sm, model_a, model_b, metric, stages, seed):
    """Independent implementation (plain Python loop, other RNG) for the check."""
    r = random.Random(seed)
    vals = []
    data = {st: (list(seedvals(sm, st, model_a, metric)), list(seedvals(sm, st, model_b, metric))) for st in stages}
    for _ in range(B):
        tot = 0.0
        for st in stages:
            a, b = data[st]
            tot += sum(r.choice(a) for _ in a) / len(a) - sum(r.choice(b) for _ in b) / len(b)
        vals.append(tot / len(stages))
    vals.sort()
    return float(np.mean([np.mean(data[s][0]) - np.mean(data[s][1]) for s in stages])), vals[int(0.025 * B)], vals[int(0.975 * B) - 1]


def run(csv_dir, out_dir, label):
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    sm, problems = load(csv_dir)
    have = {f"{r.stage}_{r.model}_s{r.seed}" for r in sm.itertuples()}
    missing = [w for w in expected_files() if w not in have]
    sm.to_csv(out / f"{label}_seed_means.csv", index=False)

    rng = np.random.default_rng(SEED)
    diff_rows = []
    for bname, bmodel in BASELINES.items():
        for metric in METRICS:
            e, lo, hi = boot(sm, A2, bmodel, metric, STAGES, rng)
            diff_rows.append({"comparison": f"A2 - {bname}", "stage": "mean of 3", "metric": metric, "diff": e, "lo": lo, "hi": hi})
            for st in STAGES:
                e, lo, hi = boot(sm, A2, bmodel, metric, [st], rng)
                diff_rows.append({"comparison": f"A2 - {bname}", "stage": st, "metric": metric, "diff": e, "lo": lo, "hi": hi})
    diffs = pd.DataFrame(diff_rows)
    diffs.to_csv(out / f"{label}_A2_minus_baselines.csv", index=False)

    abl_rows = []
    sm_k = sm[sm.stage == "kalman"]
    for vname, vmodel in ABLATIONS.items():
        if not ((sm_k.model == vmodel).any()):
            continue
        for metric in METRICS:
            e, lo, hi = boot(sm, vmodel, A2, metric, ["kalman"], rng)
            abl_rows.append({"variant": vname, "metric": metric, "variant_minus_A2": e, "lo": lo, "hi": hi})
    abl = pd.DataFrame(abl_rows)
    abl.to_csv(out / f"{label}_kalman_ablations.csv", index=False)

    summ = sm.groupby(["stage", "model"])[list(METRICS)].agg(["mean", "count"])
    summ.columns = [f"{a}_{b}" for a, b in summ.columns]
    summ.reset_index().to_csv(out / f"{label}_model_summary.csv", index=False)

    m3 = diffs[(diffs.comparison == "A2 - RES E+X") & (diffs.stage == "mean of 3")].set_index("metric")
    crit = {
        "E1_st_echo": {"diff": m3.loc["st_echo", "diff"], "lo": m3.loc["st_echo", "lo"], "hi": m3.loc["st_echo", "hi"], "met": bool(m3.loc["st_echo", "lo"] > 0)},
        "Q1_dt_quality": {"diff": m3.loc["dt_qual", "diff"], "lo": m3.loc["dt_qual", "lo"], "hi": m3.loc["dt_qual", "hi"], "met": bool(m3.loc["dt_qual", "lo"] > MARGIN)},
        "Q2_nst_quality": {"diff": m3.loc["nst_qual", "diff"], "lo": m3.loc["nst_qual", "lo"], "hi": m3.loc["nst_qual", "hi"], "met": bool(m3.loc["nst_qual", "lo"] > MARGIN)},
    }
    crit["all_met"] = all(v["met"] for k, v in crit.items() if k != "all_met")
    check = {}
    for metric in ["st_echo", "dt_qual", "nst_qual"]:
        e, lo, hi = boot_loop(sm, A2, "EX", metric, STAGES, 777)
        check[metric] = {"diff": e, "lo": lo, "hi": hi}
    result = {"label": label, "files": len(sm), "missing": missing, "problems": problems,
              "criteria": crit, "independent_check_seed777": check}
    (out / f"{label}_criteria.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    return result
