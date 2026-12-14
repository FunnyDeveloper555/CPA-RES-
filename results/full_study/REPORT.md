# Full study (PLAN v3.0 / v3.1): results on the ICASSP 2022 blind test set

Data: ICASSP 2022 AEC Challenge blind test set, 800 clips (300 double talk, 300 far-end single talk, 200 near-end single talk), 48 kHz files resampled to 16 kHz (amendment v3.1). AECMOS v4 (16 kHz model) on the segments this set's protocol rates. Linear stages Kalman, NSLMS, wRLS; 86 trained models scored, each on all 800 clips, no missing scores.

Statistics (as pre-registered): per model and stage, the mean over seeds of the clip-mean AECMOS; 95 % percentile intervals from 10,000 resamples of seeds within each model and stage (random seed 20261209). Differences resample the two models independently. The headline numbers were recomputed with separate code (csv module, bootstrap seed 777): identical point estimates, interval ends within 0.002.

## Pre-registered criteria

A2 (β = 4) − RES E+X, blind set, 6 seeds each:

| Metric | Kalman | NSLMS | wRLS | Mean of 3 stages |
|---|---|---|---|---|
| double-talk quality (deg MOS) | +0.062 [-0.004, +0.136] | +0.074 [-0.016, +0.162] | -0.009 [-0.093, +0.078] | +0.042 [-0.005, +0.090] |
| far-end single-talk echo MOS | +0.367 [+0.257, +0.478] | +0.261 [+0.170, +0.353] | +0.533 [+0.430, +0.630] | +0.387 [+0.328, +0.445] |
| double-talk echo MOS | +0.086 [+0.043, +0.121] | +0.093 [+0.051, +0.135] | +0.178 [+0.126, +0.228] | +0.119 [+0.093, +0.144] |
| near-end single-talk quality | -0.013 [-0.038, +0.012] | +0.011 [-0.021, +0.049] | -0.018 [-0.039, +0.003] | -0.007 [-0.022, +0.010] |

- **F1** (double-talk quality, mean of the three stages, interval above 0; far-end single-talk echo lower bound above −0.05): quality +0.042 [-0.005, +0.090], echo +0.387 [+0.328, +0.445]. **Not met** (the quality interval includes 0; the echo part is met).
- **F2** (quality difference above 0 on all three stages, interval above 0 on at least two): above 0 on Kalman and NSLMS, not on wRLS; no stage has its interval above 0. **Not met.**
- **Pre-registered outcome: F1 not met → benchmark paper on the official set, reporting the negative result.**

## Ablation rule (Kalman, blind set): variant − A2 (β = 4)

| Variant (Kalman) | Seeds | Δ dt quality | Δ st echo | Δ dt echo | Δ nst quality | Contributes by the rule |
|---|---|---|---|---|---|---|
| A2 no augmentation | 4 | -0.146 [-0.180, -0.106] | +0.043 [+0.015, +0.070] | +0.009 [-0.030, +0.054] | -0.037 [-0.056, -0.017] | yes |
| A2 β=1 (no asym. loss) | 4 | -0.253 [-0.324, -0.177] | +0.097 [+0.071, +0.120] | +0.143 [+0.113, +0.182] | +0.047 [+0.028, +0.067] | no |
| RES E+X + recipe | 4 | +0.085 [+0.021, +0.141] | -0.653 [-0.716, -0.588] | -0.214 [-0.279, -0.141] | -0.042 [-0.062, -0.022] | no |
| RES E+X+D̂ + recipe | 4 | +0.034 [-0.038, +0.101] | -0.207 [-0.274, -0.140] | -0.065 [-0.108, -0.021] | -0.023 [-0.061, +0.014] | no |

A component counts only if removing it lowers double-talk quality with the interval below 0 and moves far-end single-talk echo by at most 0.05 (point estimate). Augmentation passes. Removing the asymmetric loss lowers quality but raises echo MOS by 0.097, so it is a trade-off and does not count. The recipe on a plain RES does not match A2: its double-talk quality is as high or higher, but its echo MOS is much lower, so neither "the PADR inputs raise quality" nor "the recipe alone gives A2" holds.

## Reported without thresholds

A2 − RES E+D̂, blind set:

| Metric | Kalman | NSLMS | wRLS | Mean of 3 stages |
|---|---|---|---|---|
| double-talk quality (deg MOS) | +0.118 [+0.019, +0.226] | +0.209 [+0.105, +0.328] | +0.088 [-0.005, +0.187] | +0.138 [+0.080, +0.199] |
| far-end single-talk echo MOS | -0.143 [-0.196, -0.077] | -0.407 [-0.500, -0.308] | -0.148 [-0.206, -0.094] | -0.233 [-0.273, -0.190] |
| double-talk echo MOS | -0.064 [-0.104, -0.031] | -0.201 [-0.247, -0.150] | -0.056 [-0.103, -0.009] | -0.107 [-0.133, -0.081] |
| near-end single-talk quality | +0.022 [-0.020, +0.064] | -0.008 [-0.034, +0.017] | -0.014 [-0.037, +0.008] | -0.000 [-0.018, +0.018] |

Model means, blind set (seed means; linear-stage and microphone rows are single runs):

| Stage | Model | Seeds | dt quality | st echo | dt echo | nst quality |
|---|---|---|---|---|---|---|
| kalman | RES E+X | 6 | 3.541 | 3.850 | 4.087 | 4.065 |
| kalman | RES E+D̂ | 6 | 3.484 | 4.361 | 4.237 | 4.030 |
| kalman | A2 (β=4) | 6 | 3.603 | 4.218 | 4.173 | 4.052 |
| kalman | A2 no augmentation | 4 | 3.457 | 4.260 | 4.182 | 4.016 |
| kalman | A2 β=1 (no asym. loss) | 4 | 3.349 | 4.314 | 4.316 | 4.100 |
| kalman | RES E+X + recipe | 4 | 3.688 | 3.565 | 3.960 | 4.010 |
| kalman | RES E+X+D̂ + recipe | 4 | 3.636 | 4.010 | 4.109 | 4.029 |
| nslms | RES E+X | 6 | 3.394 | 3.601 | 3.873 | 4.036 |
| nslms | RES E+D̂ | 6 | 3.260 | 4.269 | 4.167 | 4.055 |
| nslms | A2 (β=4) | 6 | 3.468 | 3.862 | 3.967 | 4.047 |
| wrls | RES E+X | 6 | 3.395 | 3.737 | 3.932 | 4.048 |
| wrls | RES E+D̂ | 6 | 3.298 | 4.418 | 4.167 | 4.044 |
| wrls | A2 (β=4) | 6 | 3.386 | 4.270 | 4.110 | 4.030 |
| kalman | linear stage only | – | 3.934 | 3.176 | 3.375 | 3.832 |
| nslms | linear stage only | – | 3.851 | 3.059 | 3.043 | 3.832 |
| wrls | linear stage only | – | 3.851 | 2.867 | 2.950 | 3.832 |
| unprocessed | microphone | – | 4.062 | 2.129 | 2.193 | 3.832 |

Held-out 300 recordings (AEC Challenge `datasets/real`, v2.2 selection; not the blind set; whole-clip rating). A2 seeds 0–5; Kalman baselines have seeds 0–3 on this set:

| Stage | Baseline (seeds) | Δ dt quality | Δ st echo |
|---|---|---|---|
| kalman | RES E+X (4) | +0.064 [+0.020, +0.106] | +0.045 [+0.007, +0.086] |
| kalman | RES E+D̂ (4) | +0.322 [+0.116, +0.601] | -0.070 [-0.107, -0.039] |
| nslms | RES E+X (6) | +0.044 [-0.052, +0.136] | +0.098 [+0.037, +0.156] |
| nslms | RES E+D̂ (6) | +0.424 [+0.315, +0.540] | -0.195 [-0.218, -0.174] |
| wrls | RES E+X (6) | +0.073 [+0.007, +0.142] | +0.080 [+0.023, +0.135] |
| wrls | RES E+D̂ (6) | +0.153 [+0.058, +0.247] | -0.119 [-0.147, -0.092] |

Synthetic double-talk PESQ (test split, no added noise):

| Stage | Model | Seeds | DT PESQ |
|---|---|---|---|
| kalman | A2 no aug (abl.) | 4 | 2.108 |
| kalman | A2 β=1 (abl.) | 4 | 2.204 |
| kalman | A2 β=4 | 6 | 2.075 |
| kalman | RES E+D̂ | 6 | 2.188 |
| kalman | RES E+X | 6 | 2.209 |
| kalman | RES E+X + loss/aug (abl.) | 4 | 2.056 |
| kalman | RES E+X+D̂ + loss/aug (abl.) | 4 | 2.057 |
| nslms | A2 β=4 | 6 | 1.932 |
| nslms | RES E+D̂ | 6 | 2.034 |
| nslms | RES E+X | 6 | 2.045 |
| wrls | A2 β=4 | 6 | 2.107 |
| wrls | RES E+D̂ | 6 | 2.202 |
| wrls | RES E+X | 6 | 2.194 |

## Deviations
- `13_full_study.bat`'s run filter left the A2 runs on NSLMS and wRLS out of the held-out scoring; `15_confirm_a2.bat` scored them after the blind set and before any analysis. No criterion uses these numbers.
