"""Tables 1-6 of the manuscript, built from the result files (formatting only; no new statistics), plus the
seed standard deviations quoted in Section 6.2.

Reads   results/part4_2023/*, results/part4_2022/*, results/secondary/*
Writes  results/tables/table1_criteria.csv ... table6_secondary.csv, seed_sd.csv, and tables.md (all six tables
        as they appear in the manuscript). Each table CSV keeps the numbers (diff, lo, hi) beside the text cell.
"""
import json
import os

import pandas as pd

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
os.chdir(os.path.join(ROOT, "results"))
os.makedirs("tables", exist_ok=True)

MINUS = "−"
STAGES = [("kalman", "Kalman"), ("nslms", "NSLMS"), ("wrls", "wRLS")]
METRIC_NAMES = {"st_echo": "st echo", "dt_echo": "dt echo", "dt_qual": "dt quality", "nst_qual": "nst quality"}
MODEL_NAMES = {"EX": "RES E+X", "ED": "RES E+D̂", "EXD-padr_nogate-a2b4": "A2"}


def num(x, signed=True):
    s = f"{x:.3f}"
    if s in ("0.000", "-0.000"):
        return "0.000"
    if not signed:
        return s.replace("-", MINUS)
    return ("+" + s if x > 0 else s).replace("-", MINUS)


def cell(d, lo, hi):
    return f"{num(d)} [{num(lo)}, {num(hi)}]"


def md_table(df, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for r in df[cols].itertuples(index=False):
        out.append("| " + " | ".join(str(v) for v in r) + " |")
    return "\n".join(out)


c23 = json.load(open("part4_2023/blind2023_criteria.json", encoding="utf-8"))["criteria"]
c22 = json.load(open("part4_2022/blind2022_criteria.json", encoding="utf-8"))["criteria"]
d23 = pd.read_csv("part4_2023/blind2023_A2_minus_baselines.csv")
d22 = pd.read_csv("part4_2022/blind2022_A2_minus_baselines.csv")
a23 = pd.read_csv("part4_2023/blind2023_kalman_ablations.csv")
a22 = pd.read_csv("part4_2022/blind2022_kalman_ablations.csv")
s23 = pd.read_csv("part4_2023/blind2023_model_summary.csv")
b23 = pd.read_csv("part4_2023/blind2023_no_res_baselines.csv")
sm23 = pd.read_csv("part4_2023/blind2023_seed_means.csv")
sm22 = pd.read_csv("part4_2022/blind2022_seed_means.csv")
held = pd.read_csv("secondary/heldout300_A2_minus_EX.csv")
syn = pd.read_csv("secondary/synthetic_pesq_differences.csv")
md = []

# Table 1: pre-registered criteria, mean of the three linear stages
rows = []
for key, metric, rule in [("E1_st_echo", "st_echo", "lower bound > 0"), ("Q1_dt_quality", "dt_qual", f"lower bound > {MINUS}0.05"),
                          ("Q2_nst_quality", "nst_qual", f"lower bound > {MINUS}0.05")]:
    r23, r22 = c23[key], c22[key]
    rows.append({"Criterion": key.split("_")[0], "Metric": METRIC_NAMES[metric], "Rule": rule,
                 "2023 set (confirmation)": cell(r23["diff"], r23["lo"], r23["hi"]), "Met": "yes" if r23["met"] else "no",
                 "2022 set (formed the claim)": cell(r22["diff"], r22["lo"], r22["hi"]),
                 "diff_2023": r23["diff"], "lo_2023": r23["lo"], "hi_2023": r23["hi"],
                 "diff_2022": r22["diff"], "lo_2022": r22["lo"], "hi_2022": r22["hi"]})
t1 = pd.DataFrame(rows)
t1.to_csv("tables/table1_criteria.csv", index=False)
md += ["## Table 1. Pre-registered criteria for A2 − RES E+X, mean of the three linear stages",
       md_table(t1, ["Criterion", "Metric", "Rule", "2023 set (confirmation)", "Met", "2022 set (formed the claim)"])]

# Table 2: seed means on the 2023 blind set
rows = []
mic = b23[b23.set == "unprocessed"].iloc[0]
rows.append({"Linear stage": "--", "Model": "Microphone (unprocessed)", **{m: mic[m] for m in METRIC_NAMES}, "seeds": "--"})
for st, stname in STAGES:
    lin = b23[b23.set == f"linear_{st}"].iloc[0]
    rows.append({"Linear stage": stname, "Model": "Linear stage only", **{m: lin[m] for m in METRIC_NAMES}, "seeds": "--"})
    for code in ["EX", "ED", "EXD-padr_nogate-a2b4"]:
        r = s23[(s23.stage == st) & (s23.model == code)].iloc[0]
        rows.append({"Linear stage": "", "Model": MODEL_NAMES[code], **{m: r[f"{m}_mean"] for m in METRIC_NAMES},
                     "seeds": int(r["st_echo_count"])})
t2 = pd.DataFrame(rows)
t2.to_csv("tables/table2_seed_means_2023.csv", index=False)
t2f = t2.copy()
for m in METRIC_NAMES:
    t2f[METRIC_NAMES[m]] = t2f[m].map(lambda x: num(x, signed=False))
md += ["## Table 2. AECMOS seed means on the ICASSP 2023 blind set",
       md_table(t2f, ["Linear stage", "Model", "st echo", "dt echo", "dt quality", "nst quality"])]


# Tables 3 and 5: A2 minus each baseline by stage
def diff_by_stage(d):
    rows = []
    for comp in ["A2 - RES E+X", "A2 - RES E+D̂"]:
        for i, m in enumerate(METRIC_NAMES):
            r = {"Comparison": comp.replace(" - ", f" {MINUS} ") if i == 0 else "", "Metric": METRIC_NAMES[m]}
            for st, stname in STAGES + [("mean of 3", "Mean of 3 stages")]:
                x = d[(d.comparison == comp) & (d.stage == st) & (d.metric == m)].iloc[0]
                r[stname] = cell(x["diff"], x["lo"], x["hi"])
                r[f"{st}_diff"], r[f"{st}_lo"], r[f"{st}_hi"] = x["diff"], x["lo"], x["hi"]
            rows.append(r)
    return pd.DataFrame(rows)


cols = ["Comparison", "Metric", "Kalman", "NSLMS", "wRLS", "Mean of 3 stages"]
t3 = diff_by_stage(d23); t3.to_csv("tables/table3_A2_minus_baselines_2023.csv", index=False)
md += ["## Table 3. A2 minus each baseline on the ICASSP 2023 blind set, by linear stage", md_table(t3, cols)]

# Table 4: Kalman-stage ablations, variant - A2, both sets
VARIANTS = [("A2 no augmentation", "Without perturbations"), ("A2 β=1 (no asym. loss)", "β = 1 (symmetric loss)"),
            ("RES E+X + recipe", "RES E+X with the A2 recipe"), ("RES E+X+D̂ + recipe", "RES E+X+D̂ with the A2 recipe")]
rows = []
for v, vname in VARIANTS:
    for setname, a in [("2023", a23), ("2022", a22)]:
        r = {"Variant": vname if setname == "2023" else "", "Set": setname}
        for m in METRIC_NAMES:
            x = a[(a.variant == v) & (a.metric == m)].iloc[0]
            r[METRIC_NAMES[m]] = cell(x["variant_minus_A2"], x["lo"], x["hi"])
            r[f"{m}_diff"], r[f"{m}_lo"], r[f"{m}_hi"] = x["variant_minus_A2"], x["lo"], x["hi"]
        rows.append(r)
t4 = pd.DataFrame(rows); t4.to_csv("tables/table4_kalman_ablations.csv", index=False)
md += ["## Table 4. Kalman-stage ablations, variant − A2", md_table(t4, ["Variant", "Set", "st echo", "dt echo", "dt quality", "nst quality"])]

t5 = diff_by_stage(d22); t5.to_csv("tables/table5_A2_minus_baselines_2022.csv", index=False)
md += ["## Table 5. A2 minus each baseline on the ICASSP 2022 blind set, by linear stage", md_table(t5, cols)]

# Table 6: held-out real recordings and simulated PESQ
rows = []
for st, stname in STAGES:
    r = {"Linear stage": stname}
    for m, label in [("st_echo", "Held-out st echo vs RES E+X"), ("dt_qual", "Held-out dt quality vs RES E+X"),
                     ("nst_qual", "Held-out nst quality vs RES E+X")]:
        x = held[(held.stage == st) & (held.metric == m)].iloc[0]
        r[label] = cell(x["diff"], x["lo"], x["hi"])
    for comp, label in [("A2 - RES E+X", "Simulated PESQ vs RES E+X"), ("A2 - RES E+D̂", "Simulated PESQ vs RES E+D̂")]:
        x = syn[(syn.stage == st) & (syn.comparison == comp)].iloc[0]
        r[label] = cell(x["diff"], x["lo"], x["hi"])
    rows.append(r)
t6 = pd.DataFrame(rows); t6.to_csv("tables/table6_secondary.csv", index=False)
md += ["## Table 6. Secondary checks, A2 − baseline by linear stage", md_table(t6, list(t6.columns))]

# Seed standard deviations quoted in Section 6.2 (SD over the six seeds of each model and stage)
rows = []
for setname, sm in [("2023", sm23), ("2022", sm22)]:
    for st, stname in STAGES:
        for code in ["EX", "ED", "EXD-padr_nogate-a2b4"]:
            x = sm[(sm.stage == st) & (sm.model == code)]
            rows.append({"set": setname, "stage": stname, "model": MODEL_NAMES[code], "n_seeds": len(x),
                         **{f"sd_{m}": x[m].std(ddof=1) for m in METRIC_NAMES}})
sd = pd.DataFrame(rows); sd.to_csv("tables/seed_sd.csv", index=False)
sdf = sd.copy()
for m in METRIC_NAMES:
    sdf[f"sd_{m}"] = sdf[f"sd_{m}"].map(lambda x: f"{x:.3f}")
md += ["## Seed standard deviations over the six seeds (Section 6.2)", md_table(sdf, list(sdf.columns))]

open("tables/tables.md", "w", encoding="utf-8").write("# Tables of the manuscript, rebuilt from the result files\n\n" + "\n\n".join(md) + "\n")
print("\n\n".join(md))
