# Part 4 result: ICASSP 2023 blind test set (PLAN v4.0)

**Verdict: all three pre-registered criteria are met, so by PLAN v4.0 this is a method paper.** Claim: A2 removes more echo than an X-reference RES with no loss of near-end quality, on two official blind test sets. Part 3's F1 and F2, which required a double-talk quality gain, are reported as failed.

**Data and checks.** ICASSP 2023 AEC Challenge blind test set, 800 clips (300 st, 300 dt, 200 nst), none shared with earlier sets. 70 fixed models (54 main: RES E+X, RES E+D̂ and A2, seeds 0–5, on Kalman, NSLMS and wRLS; 16 Kalman ablations, reported only), plus the unprocessed microphone and the three linear stages alone. AECMOS v4 with the ICASSP 2022 rated-segment rule. Download exit 0 (06:34 UTC), scoring exit 0 (12:45 UTC, 12/09); 70 model files, each with 800 rows (300/300/200) and no missing score. Intervals: 95 % percentile, 10,000 resamples of seeds within each model × stage, differences averaged over the three stages within each resample, seed 20261209; the check column is an independent plain-loop recomputation with seed 777.

## Pre-registered criteria (A2 − RES E+X, mean of 3 stages)

| Criterion | Metric | Rule | Estimate [95 % CI] | Met | Seed-777 check |
|---|---|---|---|---|---|
| E1 | st echo MOS | lower bound > 0 | +0.327 [+0.258, +0.393] | yes | [+0.258, +0.393] |
| Q1 | dt quality MOS | lower bound > −0.05 | +0.049 [-0.010, +0.109] | yes | [-0.011, +0.111] |
| Q2 | nst quality MOS | lower bound > −0.05 | +0.113 [+0.082, +0.144] | yes | [+0.082, +0.144] |

## A2 − RES E+X by stage

| Metric | Mean of 3 stages | Kalman | NSLMS | wRLS |
|---|---|---|---|---|
| st echo | +0.327 [+0.258, +0.393] | +0.195 [+0.064, +0.321] | +0.283 [+0.192, +0.370] | +0.503 [+0.376, +0.622] |
| dt quality | +0.049 [-0.010, +0.109] | +0.059 [-0.039, +0.168] | +0.123 [+0.020, +0.225] | -0.036 [-0.134, +0.072] |
| nst quality | +0.113 [+0.082, +0.144] | +0.087 [+0.051, +0.117] | +0.153 [+0.081, +0.224] | +0.098 [+0.055, +0.147] |
| dt echo | +0.094 [+0.056, +0.131] | +0.062 [-0.008, +0.118] | +0.048 [-0.006, +0.100] | +0.174 [+0.098, +0.250] |

## A2 − RES E+D̂ by stage (reported only)

| Metric | Mean of 3 stages | Kalman | NSLMS | wRLS |
|---|---|---|---|---|
| st echo | -0.167 [-0.209, -0.126] | -0.108 [-0.191, -0.026] | -0.270 [-0.336, -0.205] | -0.124 [-0.191, -0.060] |
| dt quality | +0.234 [+0.165, +0.306] | +0.217 [+0.092, +0.350] | +0.309 [+0.194, +0.438] | +0.174 [+0.074, +0.287] |
| nst quality | +0.118 [+0.088, +0.149] | +0.107 [+0.051, +0.169] | +0.112 [+0.062, +0.162] | +0.135 [+0.086, +0.185] |
| dt echo | -0.179 [-0.216, -0.144] | -0.141 [-0.209, -0.088] | -0.260 [-0.326, -0.189] | -0.136 [-0.196, -0.077] |

## Kalman ablations (reported only)

| Variant (Kalman, 4 seeds) − A2 (6 seeds) | st echo | dt quality | nst quality | dt echo |
|---|---|---|---|---|
| A2 no augmentation | +0.065 [+0.020, +0.110] | -0.173 [-0.229, -0.119] | -0.102 [-0.136, -0.063] | +0.002 [-0.054, +0.069] |
| A2 β=1 (no asym. loss) | +0.093 [+0.051, +0.138] | -0.303 [-0.396, -0.208] | +0.001 [-0.034, +0.030] | +0.213 [+0.164, +0.279] |
| RES E+X + recipe | -0.503 [-0.582, -0.424] | +0.150 [+0.041, +0.242] | -0.011 [-0.023, +0.004] | -0.250 [-0.354, -0.149] |
| RES E+X+D̂ + recipe | -0.112 [-0.171, -0.036] | +0.075 [-0.024, +0.159] | -0.019 [-0.033, -0.005] | -0.092 [-0.152, -0.015] |

## Seed means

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

## Reading

- A2 removes more single-talk echo than RES E+X at every stage and keeps double-talk quality (lower bound -0.010); near-end single-talk quality is higher (+0.113). The double-talk quality difference itself is not significant (+0.049 [-0.010, +0.109]), so the paper claims "no loss", not a gain. By stage it is +0.123 [+0.020, +0.225] with NSLMS and -0.036 [-0.134, +0.072] with wRLS.
- Against RES E+D̂, A2 leaves more echo (-0.167 [-0.209, -0.126] st echo) but gives much better double-talk quality (+0.234 [+0.165, +0.306]) and near-end quality (+0.118 [+0.088, +0.149]).
- The coherence and phase features carry part of the echo gain: the same-recipe RES fed only E, X and D̂ magnitudes removes less single-talk echo than A2 (-0.112 [-0.171, -0.036]), the same direction as on the 2022 set (−0.207). Without augmentation, double-talk quality drops by 0.173 and near-end quality by 0.102; with β = 1, echo removal rises by 0.093 but double-talk quality falls by 0.303.
- On the 2022 set (Part 3) the same three differences were +0.387 [+0.328, +0.445], +0.042 [−0.005, +0.090] and −0.007 [−0.022, +0.010]. The 2022 set shaped this claim, so only the 2023 set is the confirmation.
