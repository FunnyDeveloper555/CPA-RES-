# Analysis (pre-registered criteria, PLAN.md)

## Mean metrics per linear stage and input set (test split, noise-free; ERLE capped at 60 dB per clip)

| alg | set | seeds | ERLE pre | ERLE post | ERLE chg | PESQ DT | SI-SDR DT | DSML | RESL |
|---|---|---|---|---|---|---|---|---|---|
| kalman | E | 2 | 56.37 | 46.63 | 36.99 | 2.002 | 12.73 | 18.86 | 4.45 |
| kalman | E+D | 2 | 57.84 | 49.38 | 39.11 | 2.209 | 14.34 | 21.28 | 4.52 |
| kalman | E+D+Y | 2 | 59.34 | 51.14 | 40.89 | 2.196 | 14.10 | 19.99 | 5.09 |
| kalman | E+X | 2 | 57.57 | 49.82 | 39.54 | 2.192 | 14.16 | 20.69 | 4.80 |
| nlms | E | 3 | 49.22 | 44.66 | 27.83 | 1.726 | 7.52 | 13.29 | 7.26 |
| nlms | E+D | 3 | 59.71 | 50.31 | 37.61 | 1.959 | 11.31 | 16.61 | 8.31 |
| nlms | E+D+Y | 3 | 59.64 | 49.98 | 37.25 | 2.000 | 11.67 | 17.34 | 8.31 |
| nlms | E+X | 3 | 58.46 | 49.27 | 36.62 | 1.892 | 10.28 | 14.79 | 8.66 |
| nlms | E+X+D | 3 | 59.78 | 50.38 | 37.36 | 1.966 | 11.42 | 16.96 | 8.30 |
| nlms | E+X+D+Y | 3 | 59.74 | 50.14 | 37.62 | 1.987 | 11.51 | 16.93 | 8.59 |
| nlms | E+X+Y | 3 | 59.20 | 49.61 | 36.70 | 1.986 | 11.65 | 17.78 | 8.06 |
| nlms | E+Y | 3 | 58.78 | 47.52 | 33.18 | 1.889 | 10.66 | 16.28 | 7.86 |
| nslms | E | 2 | 46.17 | 47.54 | 33.09 | 1.812 | 10.46 | 16.22 | 5.78 |
| nslms | E+D | 2 | 59.87 | 49.03 | 37.21 | 2.027 | 12.65 | 18.87 | 5.44 |
| nslms | E+D+Y | 2 | 59.46 | 49.93 | 39.19 | 2.018 | 12.87 | 19.35 | 5.57 |
| nslms | E+X | 2 | 58.66 | 49.78 | 38.19 | 2.065 | 12.98 | 19.61 | 5.40 |
| wrls | E | 2 | 55.85 | 43.49 | 22.99 | 1.985 | 11.11 | 16.18 | 5.85 |
| wrls | E+D | 2 | 59.19 | 50.79 | 36.44 | 2.161 | 14.15 | 19.15 | 6.59 |
| wrls | E+D+Y | 2 | 59.52 | 50.87 | 36.80 | 2.148 | 14.14 | 18.60 | 7.15 |
| wrls | E+X | 2 | 56.84 | 50.81 | 36.34 | 2.211 | 14.71 | 19.94 | 6.74 |

## kalman: Δ = (E+X) − (E+D)

- strong NL · erle_post: +1.510 [+0.675, +2.384] (n=180; seeds +2.907, +0.113)
- strong NL · pesq_dt: -0.010 [-0.019, -0.000] (n=180; seeds +0.062, -0.081)
- pre-convergence · erle_pre: -0.270 [-0.759, +0.197] (n=540; seeds +1.231, -1.771)
- after path change · erle_chg: +0.430 [-0.287, +1.183] (n=161; seeds +0.581, +0.279)
- after path change · pesq_dt: -0.005 [-0.014, +0.004] (n=270; seeds +0.060, -0.071)
- delay error >= 10 ms · erle_post: +0.740 [-0.113, +1.584] (n=400; seeds +1.223, +0.258)
- delay error >= 10 ms · pesq_dt: +0.004 [-0.003, +0.011] (n=400; seeds +0.063, -0.055)
- T60 0.9 s, converged, no NL · erle_post: -0.362 [-1.598, +0.925] (n=30; seeds -0.079, -0.645)
- T60 0.9 s, converged, no NL · pesq_dt: -0.009 [-0.033, +0.012] (n=30; seeds +0.044, -0.062)

P1 check (kalman): pesq_dt: spread 0.062 (threshold 0.05); erle_post: spread 1.905 (threshold 1.0)
  pesq_dt stratum means: NL none -0.036, NL mild -0.006, NL strong -0.010, T60 0.2 -0.015, T60 0.9 -0.011, path change -0.005, no change -0.029, delay 0 ms -0.023, delay 10 ms -0.019, delay 30 ms +0.026
  erle_post stratum means: NL none -0.395, NL mild +0.195, NL strong +1.510, T60 0.2 +0.634, T60 0.9 +0.399, path change +0.654, no change +0.220, delay 0 ms +0.067, delay 10 ms +0.450, delay 30 ms +1.030

## kalman: Y on top of E+D (C2)
- ΔSNR noisy: +0.053 [-0.005, +0.111] (n=540; seeds +0.237, -0.130)
- PESQ DT clean: -0.013 [-0.020, -0.006] (n=540; seeds -0.002, -0.024)
- ERLE post clean: +1.753 [+1.306, +2.217] (n=540; seeds +2.596, +0.910)

## nlms: Δ = (E+X) − (E+D)

- strong NL · erle_post: -1.908 [-2.787, -1.090] (n=180; seeds -0.812, -2.490, -2.421)
- strong NL · pesq_dt: -0.046 [-0.057, -0.035] (n=180; seeds -0.033, -0.056, -0.049)
- pre-convergence · erle_pre: -1.250 [-1.674, -0.863] (n=540; seeds -1.197, -1.432, -1.121)
- after path change · erle_chg: -0.987 [-1.976, -0.013] (n=161; seeds -0.422, -0.598, -1.939)
- after path change · pesq_dt: -0.069 [-0.081, -0.058] (n=270; seeds -0.065, -0.069, -0.073)
- delay error >= 10 ms · erle_post: -0.238 [-1.167, +0.720] (n=400; seeds +0.640, -1.347, -0.007)
- delay error >= 10 ms · pesq_dt: -0.045 [-0.051, -0.038] (n=400; seeds -0.041, -0.054, -0.040)
- T60 0.9 s, converged, no NL · erle_post: -0.687 [-2.275, +0.819] (n=30; seeds -1.471, +1.058, -1.647)
- T60 0.9 s, converged, no NL · pesq_dt: -0.048 [-0.069, -0.028] (n=30; seeds -0.038, -0.055, -0.052)

P1 check (nlms): pesq_dt: spread 0.068 (threshold 0.05); erle_post: spread 4.284 (threshold 1.0)
  pesq_dt stratum means: NL none -0.077, NL mild -0.079, NL strong -0.046, T60 0.2 -0.088, T60 0.9 -0.051, path change -0.069, no change -0.065, delay 0 ms -0.071, delay 10 ms -0.070, delay 30 ms -0.020
  erle_post stratum means: NL none -0.316, NL mild -0.876, NL strong -1.908, T60 0.2 -0.744, T60 0.9 -1.560, path change -0.805, no change -1.262, delay 0 ms -0.990, delay 10 ms +1.904, delay 30 ms -2.380

## nlms: Y on top of E+D (C2)
- ΔSNR noisy: +0.101 [+0.052, +0.147] (n=540; seeds +0.262, +0.090, -0.050)
- PESQ DT clean: +0.042 [+0.036, +0.048] (n=540; seeds +0.052, +0.039, +0.034)
- ERLE post clean: -0.325 [-0.618, -0.035] (n=540; seeds -0.405, -0.388, -0.181)

## nslms: Δ = (E+X) − (E+D)

- strong NL · erle_post: +1.580 [+0.789, +2.387] (n=180; seeds +2.390, +0.770)
- strong NL · pesq_dt: +0.034 [+0.025, +0.043] (n=180; seeds +0.037, +0.032)
- pre-convergence · erle_pre: -1.204 [-1.640, -0.786] (n=540; seeds -0.740, -1.668)
- after path change · erle_chg: +0.988 [+0.202, +1.754] (n=161; seeds +1.614, +0.362)
- after path change · pesq_dt: +0.044 [+0.035, +0.053] (n=270; seeds +0.076, +0.012)
- delay error >= 10 ms · erle_post: +0.643 [-0.180, +1.435] (n=400; seeds +1.860, -0.573)
- delay error >= 10 ms · pesq_dt: +0.043 [+0.037, +0.049] (n=400; seeds +0.057, +0.029)
- T60 0.9 s, converged, no NL · erle_post: +0.284 [-1.632, +2.127] (n=30; seeds +0.286, +0.283)
- T60 0.9 s, converged, no NL · pesq_dt: +0.036 [+0.019, +0.054] (n=30; seeds +0.082, -0.010)

P1 check (nslms): pesq_dt: spread 0.025 (threshold 0.05); erle_post: spread 3.864 (threshold 1.0)
  pesq_dt stratum means: NL none +0.049, NL mild +0.033, NL strong +0.034, T60 0.2 +0.038, T60 0.9 +0.039, path change +0.044, no change +0.033, delay 0 ms +0.039, delay 10 ms +0.031, delay 30 ms +0.055
  erle_post stratum means: NL none -0.094, NL mild +0.792, NL strong +1.580, T60 0.2 +0.151, T60 0.9 +1.093, path change +0.754, no change +0.765, delay 0 ms +0.698, delay 10 ms +2.575, delay 30 ms -1.289

## nslms: Y on top of E+D (C2)
- ΔSNR noisy: +0.131 [+0.091, +0.171] (n=540; seeds -0.024, +0.286)
- PESQ DT clean: -0.008 [-0.015, -0.002] (n=540; seeds +0.016, -0.033)
- ERLE post clean: +0.903 [+0.603, +1.203] (n=540; seeds +0.082, +1.724)

## wrls: Δ = (E+X) − (E+D)

- strong NL · erle_post: -0.173 [-0.866, +0.517] (n=180; seeds +0.595, -0.941)
- strong NL · pesq_dt: +0.049 [+0.038, +0.061] (n=180; seeds +0.004, +0.095)
- pre-convergence · erle_pre: -2.350 [-2.922, -1.825] (n=540; seeds -2.145, -2.555)
- after path change · erle_chg: -0.104 [-1.019, +0.779] (n=161; seeds -0.871, +0.663)
- after path change · pesq_dt: +0.042 [+0.034, +0.051] (n=270; seeds -0.006, +0.090)
- delay error >= 10 ms · erle_post: +4.493 [+3.577, +5.400] (n=400; seeds +4.116, +4.871)
- delay error >= 10 ms · pesq_dt: +0.054 [+0.047, +0.061] (n=400; seeds +0.017, +0.090)
- T60 0.9 s, converged, no NL · erle_post: +2.455 [+0.787, +4.134] (n=30; seeds +3.427, +1.482)
- T60 0.9 s, converged, no NL · pesq_dt: +0.054 [+0.034, +0.073] (n=30; seeds +0.004, +0.104)

P1 check (wrls): pesq_dt: spread 0.035 (threshold 0.05); erle_post: spread 5.409 (threshold 1.0)
  pesq_dt stratum means: NL none +0.056, NL mild +0.043, NL strong +0.049, T60 0.2 +0.049, T60 0.9 +0.047, path change +0.042, no change +0.057, delay 0 ms +0.059, delay 10 ms +0.071, delay 30 ms +0.036
  erle_post stratum means: NL none +0.427, NL mild -0.199, NL strong -0.173, T60 0.2 -0.048, T60 0.9 +0.482, path change -0.810, no change +0.847, delay 0 ms +0.324, delay 10 ms +4.387, delay 30 ms +4.599

## wrls: Y on top of E+D (C2)
- ΔSNR noisy: -0.032 [-0.095, +0.029] (n=540; seeds +0.169, -0.232)
- PESQ DT clean: -0.013 [-0.021, -0.005] (n=540; seeds -0.059, +0.033)
- ERLE post clean: +0.081 [-0.255, +0.409] (n=540; seeds +1.090, -0.929)

## C3: spread of DT PESQ across input sets (E, E+X, E+D)

- spread(nlms) − spread(kalman) = +0.025, 95 % CI low +0.011
- spread(nlms) − spread(wrls) = +0.007, 95 % CI low -0.004

## Verdicts

```
{
 "kalman H1 (X wins somewhere)": {
  "erle": true,
  "pesq": false
 },
 "kalman H2 (D wins at long T60)": {
  "erle": false,
  "pesq": false
 },
 "kalman C1 sign flip": false,
 "kalman P1 go": true,
 "kalman C2": false,
 "nlms H1 (X wins somewhere)": {
  "erle": false,
  "pesq": false
 },
 "nlms H2 (D wins at long T60)": {
  "erle": false,
  "pesq": true
 },
 "nlms C1 sign flip": false,
 "nlms P1 go": true,
 "nlms C2": false,
 "nslms H1 (X wins somewhere)": {
  "erle": true,
  "pesq": true
 },
 "nslms H2 (D wins at long T60)": {
  "erle": false,
  "pesq": false
 },
 "nslms C1 sign flip": false,
 "nslms P1 go": true,
 "nslms C2": false,
 "wrls H1 (X wins somewhere)": {
  "erle": true,
  "pesq": true
 },
 "wrls H2 (D wins at long T60)": {
  "erle": false,
  "pesq": false
 },
 "wrls C1 sign flip": false,
 "wrls P1 go": true,
 "wrls C2": false,
 "C3": false
}
```