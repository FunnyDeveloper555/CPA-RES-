# Idea 1 — Results: Stages A, B, follow-ups and real recordings (2026-12-04)
Pre-registered plan: `docs/PLAN.md` (v1.4). Metric: double-talk PESQ (WB) on the 540 noise-free test clips. Stage A = NLMS (ideal double-talk detector), 8 input sets × 3 seeds. Stage B = NSLMS, Kalman, wRLS × 4 sets × 2 seeds. All runs on the GTX 1070, 4,000 training clips each.

## DT PESQ by linear stage and input set (mean over seeds)
| Linear AEC | E | E+X | E+D̂ | E+D̂+Y | seeds |
|---|---|---|---|---|---|
| NLMS + ideal DTD | 1.726 | 1.892 | 1.959 | **2.000** | 3 |
| NSLMS | 1.812 | **2.065** | 2.027 | 2.018 | 2 |
| Kalman | 2.002 | 2.192 | **2.209** | 2.196 | 2 |
| wRLS | 1.985 | **2.211** | 2.161 | 2.148 | 2 |

Other NLMS sets (3 seeds): E+Y 1.889, E+X+D̂ 1.966, E+X+Y 1.986, E+X+D̂+Y 1.987.

## Δ = (E+X) − (E+D̂), DT PESQ, per seed
| Linear AEC | overall per seed | sign consistent? |
|---|---|---|
| NLMS + ideal DTD | −0.07, −0.07, −0.07 (all strata < 0) | yes → D̂ better |
| NSLMS | about +0.05, +0.02 | mostly yes → X better |
| wRLS | about +0.01, +0.09 | same sign or zero → X better or tie |
| Kalman | about +0.06, −0.07 | no → inconclusive |

Within NLMS the X penalty shrinks where D̂ is unreliable (strong NL −0.046, T60 0.9 s −0.051, 30 ms delay error −0.020) but never reverses.

## Pre-registered criteria
- **C1** (sign flip of Δ across acoustic strata within one linear stage): **not met** for any stage.
- **C2** (Y helps only with noise): **not met**. Y on top of D̂ helps on clean clips with NLMS (+0.042, 3/3 seeds), not with the other stages (−0.008 to −0.013).
- **C3** (smaller input-set spread for Kalman/wRLS than NLMS): **not met** (NLMS − Kalman +0.025, CI low +0.011; NLMS − wRLS +0.007, CI low −0.004).

## What holds up
1. Any reference input adds 0.15–0.27 PESQ over E alone, for all four linear stages.
2. The better reference depends on the linear stage: D̂ with the DTD-frozen NLMS, X with NSLMS (and likely wRLS), a tie with Kalman.
3. Acoustic conditions move the X−D̂ gap by at most about 0.07 PESQ, which is no larger than the run-to-run (seed) variation of the same contrast (up to ±0.07).
4. Caveat: NLMS is the only stage with an ideal double-talk detector (v1.3), which keeps D̂ clean during double talk; this may cause its D̂ preference.

## Open follow-ups (not yet run)
- More seeds (2 → 4) for E+X vs E+D̂ on NSLMS, Kalman, wRLS (12 runs, about 3.5 h).
- Kalman with the same ideal-DTD freeze, to test whether the detector drives the D̂ preference (about 2.5 h of linear-stage data + 4–8 runs).
- Real-recording AECMOS check (pre-registered, not yet coded).

## Follow-ups (exploratory, amendment v1.5), finished 2026-12-04 01:05
**More seeds.** Δ = (E+X) − (E+D̂), DT PESQ, per seed; mean ± standard error across seeds:
| Linear AEC | per seed | mean ± SE | reading |
|---|---|---|---|
| NLMS + ideal DTD | −0.057, −0.079, −0.065 | −0.067 ± 0.006 | **D̂ better, robust** |
| NSLMS | +0.064, +0.013, +0.074, −0.062 | +0.022 ± 0.031 | tie |
| Kalman | +0.054, −0.088, +0.036, +0.005 | +0.002 ± 0.032 | tie |
| wRLS | +0.001, +0.098, −0.054, −0.009 | +0.009 ± 0.032 | tie |

Mean DT PESQ with 4 seeds: NSLMS E+X 2.043 / E+D̂ 2.021; Kalman 2.191 / 2.189; wRLS 2.198 / 2.189. The two-seed "X wins with NSLMS/wRLS" reading did not hold: with the DT-robust filters the run-to-run swing of Δ (about ±0.06–0.10 per seed) is larger than the difference itself. Clip-bootstrap CIs ignore this seed variance and are too narrow for this question; the seed-level SE is the right uncertainty.

**Detector confound.** Kalman with the same ideal double-talk freeze ("kalmandtd", 2 seeds): Δ = −0.003, +0.084 (mean +0.041); E+X 2.041 vs E+D̂ 2.000. The freeze does **not** produce NLMS's D̂ preference, so the detector alone does not explain it. Freezing also lowers Kalman's overall level (about 2.0–2.04 vs 2.19), i.e. Kalman's own double-talk handling is better than a hard freeze.

**C3 with 4 seeds:** met (spread across E, E+X, E+D̂: NLMS − Kalman +0.043, CI low +0.028; NLMS − wRLS +0.019, CI low +0.009). With the pre-registered 2 seeds it was not met; report both.

## Picture for the paper
1. A reference input is worth 0.17–0.27 PESQ over E alone with every linear stage.
2. X vs D̂ matters only with the NLMS stage (D̂ better by 0.067 ± 0.006, all strata, 3/3 seeds, not explained by its double-talk freeze). With NSLMS, Kalman and wRLS the two are equivalent within ±0.03, and single training runs can flip the sign by chance, which is one explanation for the conflicting published findings.
3. Acoustic conditions modulate the NLMS gap (strong NL, long T60, delay error shrink it) but never flip it.
4. Y on top of D̂ helps only with NLMS (+0.042).
5. Better linear stages shrink the spread across input sets (C3, 4 seeds).
6. Reporting standard: input-set comparisons for RES need ≥3–4 training seeds and seed-level uncertainty.

## Real recordings (official AECMOS v4, 300 AEC Challenge real recordings, finished 2026-12-04)
st = far-end single talk, dt = double talk, nst = near-end single talk. Seed means per clip. NLMS on st/nst only (its ideal detector needs labels).

| Linear AEC | set | st echo | dt echo | dt quality (deg) | nst quality |
|---|---|---|---|---|---|
| none | mic | 2.22 | 2.69 | 3.99 | 3.47 |
| Kalman | AEC only | 3.91 | 3.88 | 3.91 | 3.47 |
| Kalman | E | 4.35 | 4.40 | 1.93 | 2.11 |
| Kalman | E+X | 4.29 | 4.33 | 3.51 | 3.63 |
| Kalman | E+D̂ | 4.41 | 4.38 | 3.31 | 3.60 |
| NSLMS | E+X | 4.13 | 4.16 | 3.35 | 3.57 |
| NSLMS | E+D̂ | 4.45 | 4.31 | 2.95 | 3.61 |
| wRLS | E+X | 4.27 | 4.26 | 3.42 | 3.60 |
| wRLS | E+D̂ | 4.44 | 4.32 | 3.38 | 3.63 |
| NLMS | E+X | 4.38 | – | – | 3.58 |
| NLMS | E+D̂ | 4.49 | – | – | 3.64 |

- Without a reference the suppressor wrecks the near-end voice (dt quality 1.8–2.2); a reference adds 0.75–1.6 MOS.
- E+X − E+D̂, st echo MOS: −0.11 (NLMS), −0.32 (NSLMS), −0.12 (Kalman), −0.17 (wRLS); every seed negative → **D̂ removes more echo**.
- E+X − E+D̂, dt quality MOS: +0.40 (NSLMS, 4/4 seeds), +0.20 (Kalman, 3/4), +0.04 (wRLS, mixed) → **X keeps the near-end voice cleaner** in double talk.
- So on real recordings the reference choice is a trade-off (echo removal vs near-end quality), which synthetic DT PESQ hides by mixing both. Plain stacking (E+X+D̂, NLMS) does not resolve it.

## Direction (2026-12-04)
The user does not want an analysis paper. Proposed method paper: phase-aware dual-reference RES — cross-spectral features (E↔D̂ and E↔X coherence, E↔D̂ phase difference) plus a learned per-bin gate between X and D̂; Stages A/B, follow-ups and the real check become motivation and ablations. Pilot on Kalman and NLMS (2 seeds) pending the user's go-ahead; backup option B = linear-stage-aware RES conditioned on an online reliability estimate.

## Method pilot: PADR (2026-12-07; Kalman and NLMS, seeds 0–1; criteria in PLAN Part 2)
**Synthetic DT PESQ (noise-free test):**
| Linear AEC | E+D̂ | E+X | E+X+D̂ | E+X+D̂ capacity-matched (1.20 M) | PADR no gate (1.12 M) | PADR (1.20 M) |
|---|---|---|---|---|---|---|
| Kalman | 2.189 | 2.191 | 2.246 | 2.249 | 2.290 | **2.303** |
| NLMS | 1.959 | 1.892 | 1.966 | 1.961 | **2.043** | 2.040 |

PADR − baseline, per seed: Kalman vs E+D̂ +0.105/+0.081, vs E+X+D̂ +0.050/+0.063, vs capacity-matched +0.044/+0.064; NLMS +0.066/+0.090, +0.070/+0.081, +0.068/+0.090. Gains hold in every stratum (Kalman +0.06 to +0.14 vs E+D̂). DSML +1.2 dB (Kalman) over E+D̂. **G1 met.** The gate adds little (Kalman +0.013, NLMS −0.003 vs no gate).

**Real recordings (AECMOS, Kalman):**
| set | st echo | dt echo | dt quality | nst quality |
|---|---|---|---|---|
| E+X | 4.288 | 4.325 | **3.507** | 3.634 |
| E+D̂ | 4.411 | 4.375 | 3.307 | 3.595 |
| E+X+D̂ | 4.373 | 4.325 | 3.176 | 3.671 |
| capacity-matched E+X+D̂ | 4.424 | 4.355 | 3.200 | 3.631 |
| PADR no gate | 4.360 | 4.341 | 3.363 | 3.714 |
| PADR | 4.413 | **4.383** | 3.182 | 3.653 |

**G2 not met:** echo matches E+D̂ (4.413 vs 4.411), but double-talk quality stays at the D̂ level (3.18 vs 3.51 for E+X). Every model that sees D̂ over-suppresses the near-end talker in real double talk, PADR included. Pre-registered verdict: **no-go** as specified (G1 yes, G2 no). Diagnosis: a synthetic-to-real gap specific to double talk, not a weakness of the features.

---
## A2 pilot (2026-12-07; Kalman and NLMS, seeds 0–1; criteria in PLAN v2.1)
A2 = PADR without the gate (1.12 M) + asymmetric loss (weight β on over-suppression) + training augmentation (joint level U[−25, +5] dB; D̂ gain error ±4 dB and delay 0–5 ms). Real recordings split by md5(GUID) mod 3: dev 105, test 195. Baselines use the same seeds 0–1.

**Synthetic DT PESQ (noise-free test, mean of seeds 0–1):**
| Linear AEC | E+D̂ | E+X+D̂ | capacity-matched | PADR no gate | A2 β=1 | A2 β=4 | A2 β=10 |
|---|---|---|---|---|---|---|---|
| Kalman | 2.209 | 2.246 | 2.249 | **2.290** | 2.207 | 2.054 | 1.955 |
| NLMS | 1.962 | 1.965 | 1.961 | **2.043** | 1.963 | 1.841 | 1.761 |

A2 β=1 − baseline, per seed: Kalman vs E+D̂ +0.021/−0.027, vs E+X+D̂ −0.033/−0.046, vs capacity-matched −0.039/−0.045; NLMS +0.005/−0.003, +0.009/−0.012, +0.007/−0.003. β = 4 and 10 are 0.12–0.32 below every baseline. **G1 not met for any β.** The augmentation alone (β = 1) costs about 0.08 PESQ against PADR without it.

**Real recordings (AECMOS, Kalman, mean of seeds 0–1):**
| set | dev st echo | dev dt quality | test st echo | test dt quality |
|---|---|---|---|---|
| E+D̂ | 4.356 | 3.445 | 4.410 | 3.481 |
| E+X | 4.213 | 3.487 | 4.346 | 3.500 |
| E+X+D̂ | 4.319 | 3.099 | 4.403 | 3.217 |
| capacity-matched E+X+D̂ | 4.385 | 3.152 | 4.444 | 3.226 |
| PADR no gate | 4.308 | 3.307 | 4.388 | 3.393 |
| A2 β=1 | 4.325 | 3.339 | 4.391 | 3.388 |
| A2 β=4 | 4.263 | 3.593 | 4.358 | 3.628 |
| A2 β=10 | 4.197 | 3.658 | 4.309 | **3.694** |

- **β choice (dev only):** Kalman echo floor 4.306 → only β = 1 qualifies → β = 1. NLMS floor 4.462 → no β qualifies (best 4.427, β = 1); NLMS nst quality: E+D̂ 3.639, A2 β=1 3.697.
- **G2 (test, Kalman, β = 1):** st echo 4.391 ≥ 4.360 (met); dt quality 3.388 < 3.450 (not met, −0.062). Same with 4-seed baselines (E+D̂ echo 4.428, E+X quality 3.513).
- **Pre-registered verdict: no-go** (G1 no, G2 no).

**Exploratory, not pre-registered:** β moves the model along the echo/quality trade-off. β = 4 beats RES E+X on both axes on dev (+0.05 echo, +0.11 quality) and test (+0.01, +0.13); its dt quality is above both E+X seeds in both seeds (3.626/3.629 vs 3.542/3.457). Against E+D̂ it leaves more echo (−0.09 dev, −0.05 test). It is the first model to exceed E+X double-talk quality on real recordings. Synthetic DT PESQ moves the opposite way (β = 4 vs PADR no gate: Kalman −0.24, NLMS −0.20), so the synthetic test penalises what real AECMOS rewards. A claim on β = 4 needs a new pre-registered confirmation (new seeds and real recordings not used here), since β = 4 was not the dev choice.

## β = 4 confirmation (2026-12-08; PLAN v2.2, pre-registered before the run)
A2 β = 4 on Kalman, **new seeds 2–5**, scored on a **held-out set of 300 AEC Challenge real recordings** (same selection rule as the first 300, no overlap, md5 order, all downloaded and valid). Baselines: RES E+X and RES E+D̂, seeds 0–3. Seed means of AECMOS v4 per clip.

| model | seeds | st echo | dt echo | dt quality | nst quality |
|---|---|---|---|---|---|
| mic (unprocessed) | – | 2.259 | 2.748 | 3.955 | 3.425 |
| Kalman only | – | 3.815 | 3.844 | 3.855 | 3.425 |
| RES E | 2 | 4.328 | 4.351 | 2.069 | 2.118 |
| RES E+X | 4 | 4.257 | 4.306 | 3.420 | 3.533 |
| RES E+D̂ | 4 | 4.372 | 4.360 | 3.162 | 3.489 |
| RES E+X+D̂ | 2 | 4.329 | 4.322 | 3.128 | 3.578 |
| capacity-matched E+X+D̂ | 2 | 4.372 | 4.346 | 3.115 | 3.521 |
| PADR | 2 | 4.377 | 4.380 | 3.077 | 3.538 |
| PADR no gate | 2 | 4.311 | 4.325 | 3.245 | 3.619 |
| A2 β=1 | 2 | 4.339 | 4.353 | 3.246 | 3.620 |
| A2 β=10 | 2 | 4.246 | 4.222 | **3.565** | 3.559 |
| A2 β=4, pilot seeds 0–1 | 2 | 4.292 | 4.280 | 3.487 | 3.573 |
| **A2 β=4, new seeds 2–5** | 4 | 4.307 | 4.299 | 3.482 | 3.608 |

**Primary criterion: PASS (8/8).** Every new seed beats the RES E+X mean (st echo 4.257, dt quality 3.420) on both: st echo 4.284 / 4.298 / 4.312 / 4.336; dt quality 3.506 / 3.457 / 3.505 / 3.458.

**Size and uncertainty (seed level, Welch, 4 vs 4 seeds):**
- vs RES E+X: st echo +0.051 (SE 0.024, p 0.10), dt quality +0.062 (SE 0.027, p 0.07), nst quality +0.075 (SE 0.033, p 0.10), dt echo −0.007. The best E+X seed (dt quality 3.470) is above two A2 seeds; the gain is consistent but small, about half the pilot's +0.13.
- vs RES E+D̂: st echo −0.064 (SE 0.022), dt echo −0.061, dt quality **+0.320** (SE 0.146), nst quality +0.119 (SE 0.034).
- Synthetic DT PESQ of the new seeds: 2.074 / 2.073 / 2.095 / 2.099 (mean 2.085) vs E+X 2.191 and E+D̂ 2.189 (4 seeds each): about −0.10.

**Reading:** the pre-registered claim holds on unseen recordings and seeds. A2 (β = 4) is better than RES E+X on real echo removal and on near-end quality in double talk and single talk, and against RES E+D̂ it gives up about 0.06 echo MOS for +0.32 double-talk quality. The margins over E+X are small (≈0.05–0.08 MOS) and only borderline significant with 4 seeds per model. Synthetic DT PESQ disagrees with the real-recording ranking.

## Full study (2026-12-09; PLAN v3.0 / v3.1, fixed before any run)
**ICASSP 2022 AEC Challenge blind test set**: 800 clips (300 double talk, 300 far-end single talk, 200 near-end single talk); 48 kHz files resampled to 16 kHz (v3.1); AECMOS v4 on the segments this set's protocol rates. Linear stages Kalman, NSLMS, wRLS. RES E+X, RES E+D̂ and A2 (β = 4) with 6 seeds each on every stage; Kalman ablations with 4 seeds. 86 models scored, every one on all 800 clips, no missing scores. Intervals: 95 % percentile, 10,000 resamples of seeds within each model × stage. The headline numbers were recomputed with separate code: same estimates, interval ends within 0.002.

**A2 − RES E+X (blind set):**
| metric | Kalman | NSLMS | wRLS | mean of 3 stages |
|---|---|---|---|---|
| dt quality | +0.062 [−0.004, +0.136] | +0.074 [−0.016, +0.162] | −0.009 [−0.093, +0.078] | **+0.042 [−0.005, +0.090]** |
| st echo | +0.367 [+0.257, +0.478] | +0.261 [+0.170, +0.353] | +0.533 [+0.430, +0.630] | +0.387 [+0.328, +0.445] |
| dt echo | +0.086 [+0.043, +0.121] | +0.093 [+0.051, +0.135] | +0.178 [+0.126, +0.228] | +0.119 [+0.093, +0.144] |
| nst quality | −0.013 [−0.038, +0.012] | +0.011 [−0.021, +0.049] | −0.018 [−0.039, +0.003] | −0.007 [−0.022, +0.010] |

- **F1 not met:** the double-talk quality interval includes 0 (lower end −0.005). The echo part (lower end above −0.05) is met.
- **F2 not met:** the wRLS difference is below 0, and no stage has its interval above 0.
- **Pre-registered outcome: F1 not met → benchmark paper on the official set, reporting the negative result.**

**Ablation rule (Kalman, blind set; variant − A2 β = 4):**
| variant | seeds | dt quality | st echo | contributes by the rule |
|---|---|---|---|---|
| A2 without augmentation | 4 | −0.146 [−0.180, −0.106] | +0.043 | **yes** (augmentation) |
| A2 β = 1 (no asymmetric loss) | 4 | −0.253 [−0.324, −0.177] | +0.097 | no: echo moves by more than 0.05 (a trade-off) |
| RES E+X + loss and augmentation | 4 | +0.085 [+0.021, +0.141] | −0.653 | no |
| RES E+X+D̂ + loss and augmentation | 4 | +0.034 [−0.038, +0.101] | −0.207 | no |

The recipe on a plain RES does not match A2: its double-talk quality is the same or higher, but it removes much less echo. So neither "the PADR inputs raise quality" nor "the recipe alone gives A2" holds.

**Reported without thresholds:**
- A2 − RES E+D̂, mean of the 3 stages: dt quality +0.138 [+0.080, +0.199], st echo −0.233 [−0.273, −0.190].
- Model means (blind set, Kalman / NSLMS / wRLS), dt quality: E+X 3.541 / 3.394 / 3.395, E+D̂ 3.484 / 3.260 / 3.298, A2 3.603 / 3.468 / 3.386; st echo: E+X 3.850 / 3.601 / 3.737, E+D̂ 4.361 / 4.269 / 4.418, A2 4.218 / 3.862 / 4.270. Linear stage only: st echo 3.176 / 3.059 / 2.867; microphone 2.129.
- Held-out 300 recordings (AEC Challenge `datasets/real`, whole clips), A2 − RES E+X: dt quality Kalman +0.064 [+0.020, +0.106] (baseline seeds 0–3), NSLMS +0.044 [−0.052, +0.136], wRLS +0.073 [+0.007, +0.142]; st echo +0.045, +0.098, +0.080, every interval above 0.
- Synthetic DT PESQ (test, no noise): A2 about 0.1 below RES E+X on every stage (Kalman 2.075 vs 2.209, NSLMS 1.932 vs 2.045, wRLS 2.107 vs 2.194).
- Deviation: `13_full_study.bat`'s run filter left A2 on NSLMS and wRLS out of the held-out scoring; `15_confirm_a2.bat` scored them after the blind set and before any analysis. No criterion uses these numbers.

**Reading (not pre-registered):** on the official blind set A2 shifts the operating point. It removes much more echo than RES E+X (+0.39 single-talk and +0.12 double-talk echo MOS) with double-talk and near-end quality not measurably different, and it keeps +0.14 more double-talk quality than RES E+D̂ at −0.23 echo MOS. "More echo removal than E+X at equal near-end quality" was not the pre-registered endpoint, so a method paper that rests on it needs its own confirmation on new data.

## Part 4 result: ICASSP 2023 blind test set (2026-12-09; PLAN v4.0, fixed before any download or scoring)

**Verdict: all three pre-registered criteria are met, so by PLAN v4.0 this is a method paper.** Claim: A2 removes more echo than an X-reference RES with no loss of near-end quality, on two official blind test sets. Part 3's F1 and F2, which required a double-talk quality gain, are reported as failed.

**Data and checks.** ICASSP 2023 AEC Challenge blind test set, 800 clips (300 st, 300 dt, 200 nst), none shared with earlier sets. 70 fixed models (54 main: RES E+X, RES E+D̂ and A2, seeds 0–5, on Kalman, NSLMS and wRLS; 16 Kalman ablations, reported only), plus the unprocessed microphone and the three linear stages alone. AECMOS v4 with the ICASSP 2022 rated-segment rule. Download exit 0 (06:34 UTC), scoring exit 0 (12:45 UTC, 12/09); 70 model files, each with 800 rows (300/300/200) and no missing score. Intervals: 95 % percentile, 10,000 resamples of seeds within each model × stage, differences averaged over the three stages within each resample, seed 20261209; the check column is an independent plain-loop recomputation with seed 777.

### Pre-registered criteria (A2 − RES E+X, mean of 3 stages)

| Criterion | Metric | Rule | Estimate [95 % CI] | Met | Seed-777 check |
|---|---|---|---|---|---|
| E1 | st echo MOS | lower bound > 0 | +0.327 [+0.258, +0.393] | yes | [+0.258, +0.393] |
| Q1 | dt quality MOS | lower bound > −0.05 | +0.049 [-0.010, +0.109] | yes | [-0.011, +0.111] |
| Q2 | nst quality MOS | lower bound > −0.05 | +0.113 [+0.082, +0.144] | yes | [+0.082, +0.144] |

### A2 − RES E+X by stage

| Metric | Mean of 3 stages | Kalman | NSLMS | wRLS |
|---|---|---|---|---|
| st echo | +0.327 [+0.258, +0.393] | +0.195 [+0.064, +0.321] | +0.283 [+0.192, +0.370] | +0.503 [+0.376, +0.622] |
| dt quality | +0.049 [-0.010, +0.109] | +0.059 [-0.039, +0.168] | +0.123 [+0.020, +0.225] | -0.036 [-0.134, +0.072] |
| nst quality | +0.113 [+0.082, +0.144] | +0.087 [+0.051, +0.117] | +0.153 [+0.081, +0.224] | +0.098 [+0.055, +0.147] |
| dt echo | +0.094 [+0.056, +0.131] | +0.062 [-0.008, +0.118] | +0.048 [-0.006, +0.100] | +0.174 [+0.098, +0.250] |

### A2 − RES E+D̂ by stage (reported only)

| Metric | Mean of 3 stages | Kalman | NSLMS | wRLS |
|---|---|---|---|---|
| st echo | -0.167 [-0.209, -0.126] | -0.108 [-0.191, -0.026] | -0.270 [-0.336, -0.205] | -0.124 [-0.191, -0.060] |
| dt quality | +0.234 [+0.165, +0.306] | +0.217 [+0.092, +0.350] | +0.309 [+0.194, +0.438] | +0.174 [+0.074, +0.287] |
| nst quality | +0.118 [+0.088, +0.149] | +0.107 [+0.051, +0.169] | +0.112 [+0.062, +0.162] | +0.135 [+0.086, +0.185] |
| dt echo | -0.179 [-0.216, -0.144] | -0.141 [-0.209, -0.088] | -0.260 [-0.326, -0.189] | -0.136 [-0.196, -0.077] |

### Kalman ablations (reported only)

| Variant (Kalman, 4 seeds) − A2 (6 seeds) | st echo | dt quality | nst quality | dt echo |
|---|---|---|---|---|
| A2 no augmentation | +0.065 [+0.020, +0.110] | -0.173 [-0.229, -0.119] | -0.102 [-0.136, -0.063] | +0.002 [-0.054, +0.069] |
| A2 β=1 (no asym. loss) | +0.093 [+0.051, +0.138] | -0.303 [-0.396, -0.208] | +0.001 [-0.034, +0.030] | +0.213 [+0.164, +0.279] |
| RES E+X + recipe | -0.503 [-0.582, -0.424] | +0.150 [+0.041, +0.242] | -0.011 [-0.023, +0.004] | -0.250 [-0.354, -0.149] |
| RES E+X+D̂ + recipe | -0.112 [-0.171, -0.036] | +0.075 [-0.024, +0.159] | -0.019 [-0.033, -0.005] | -0.092 [-0.152, -0.015] |

### Seed means

| Stage | Model | seeds | st echo | dt echo | dt quality | nst quality |
|---|---|---|---|---|---|---|
| – | unprocessed | – | 2.216 | 2.035 | 3.990 | 3.044 |
| – | linear_kalman | – | 3.489 | 3.084 | 3.691 | 3.044 |
| – | linear_nslms | – | 3.339 | 2.810 | 3.636 | 3.044 |
| – | linear_wrls | – | 3.094 | 2.735 | 3.609 | 3.044 |
| kalman | RES E+X | 6 | 4.105 | 3.984 | 2.971 | 3.079 |
| kalman | RES E+D̂ | 6 | 4.408 | 4.187 | 2.813 | 3.059 |
| kalman | A2 | 6 | 4.301 | 4.046 | 3.030 | 3.166 |
| nslms | RES E+X | 6 | 3.882 | 3.781 | 2.855 | 3.005 |
| nslms | RES E+D̂ | 6 | 4.435 | 4.088 | 2.669 | 3.047 |
| nslms | A2 | 6 | 4.165 | 3.829 | 2.979 | 3.159 |
| wrls | RES E+X | 6 | 3.826 | 3.844 | 2.878 | 3.068 |
| wrls | RES E+D̂ | 6 | 4.453 | 4.154 | 2.668 | 3.032 |
| wrls | A2 | 6 | 4.329 | 4.018 | 2.842 | 3.167 |

### Reading

- A2 removes more single-talk echo than RES E+X at every stage and keeps double-talk quality (lower bound -0.010); near-end single-talk quality is higher (+0.113). The double-talk quality difference itself is not significant (+0.049 [-0.010, +0.109]), so the paper claims "no loss", not a gain. By stage it is +0.123 [+0.020, +0.225] with NSLMS and -0.036 [-0.134, +0.072] with wRLS.
- Against RES E+D̂, A2 leaves more echo (-0.167 [-0.209, -0.126] st echo) but gives much better double-talk quality (+0.234 [+0.165, +0.306]) and near-end quality (+0.118 [+0.088, +0.149]).
- The coherence and phase features carry part of the echo gain: the same-recipe RES fed only E, X and D̂ magnitudes removes less single-talk echo than A2 (-0.112 [-0.171, -0.036]), the same direction as on the 2022 set (−0.207). Without augmentation, double-talk quality drops by 0.173 and near-end quality by 0.102; with β = 1, echo removal rises by 0.093 but double-talk quality falls by 0.303.
- On the 2022 set (Part 3) the same three differences were +0.387 [+0.328, +0.445], +0.042 [−0.005, +0.090] and −0.007 [−0.022, +0.010]. The 2022 set shaped this claim, so only the 2023 set is the confirmation.
