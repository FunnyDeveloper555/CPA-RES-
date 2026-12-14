# Analysis (pre-registered criteria, PLAN.md)

## Mean metrics per linear stage and input set (test split, noise-free; ERLE capped at 60 dB per clip)

| alg | set | seeds | ERLE pre | ERLE post | ERLE chg | PESQ DT | SI-SDR DT | DSML | RESL |
|---|---|---|---|---|---|---|---|---|---|
| kalman | E | 2 | 56.37 | 46.63 | 36.99 | 2.002 | 12.73 | 18.86 | 4.45 |
| kalman | E+D | 4 | 58.35 | 49.51 | 38.98 | 2.189 | 14.19 | 21.04 | 4.56 |
| kalman | E+D+Y | 2 | 59.34 | 51.14 | 40.89 | 2.196 | 14.10 | 19.99 | 5.09 |
| kalman | E+X | 4 | 57.83 | 50.08 | 39.81 | 2.191 | 14.14 | 20.66 | 4.78 |
| kalman | E+X+D | 2 | 59.53 | 50.75 | 39.92 | 2.246 | 14.48 | 21.14 | 4.86 |
| kalman | E+X+D padr | 2 | 59.71 | 51.48 | 40.39 | 2.303 | 14.92 | 22.30 | 4.92 |
| kalman | E+X+D padr_nogate | 2 | 59.76 | 51.08 | 39.92 | 2.290 | 14.91 | 22.23 | 4.97 |
| kalman | E+X+D padr_nogate-a2b1 | 2 | 58.43 | 50.59 | 38.44 | 2.207 | 14.38 | 20.72 | 4.98 |
| kalman | E+X+D padr_nogate-a2b10 | 2 | 51.45 | 40.12 | 28.54 | 1.955 | 13.94 | 34.41 | 1.99 |
| kalman | E+X+D padr_nogate-a2b4 | 2 | 55.43 | 44.57 | 32.67 | 2.054 | 14.44 | 28.33 | 3.00 |
| kalman | E+X+D res_wide | 2 | 59.53 | 51.23 | 40.32 | 2.249 | 14.44 | 20.94 | 4.91 |
| kalmandtd | E+D | 2 | 59.36 | 49.57 | 36.58 | 2.000 | 12.30 | 17.59 | 7.12 |
| kalmandtd | E+X | 2 | 58.26 | 50.31 | 37.58 | 2.041 | 12.80 | 18.17 | 7.29 |
| nlms | E | 3 | 49.22 | 44.66 | 27.83 | 1.726 | 7.52 | 13.29 | 7.26 |
| nlms | E+D | 3 | 59.71 | 50.31 | 37.61 | 1.959 | 11.31 | 16.61 | 8.31 |
| nlms | E+D+Y | 3 | 59.64 | 49.98 | 37.25 | 2.000 | 11.67 | 17.34 | 8.31 |
| nlms | E+X | 3 | 58.46 | 49.27 | 36.62 | 1.892 | 10.28 | 14.79 | 8.66 |
| nlms | E+X+D | 3 | 59.78 | 50.38 | 37.36 | 1.966 | 11.42 | 16.96 | 8.30 |
| nlms | E+X+D padr | 2 | 59.90 | 50.76 | 37.96 | 2.040 | 12.00 | 17.43 | 8.69 |
| nlms | E+X+D padr_nogate | 2 | 59.91 | 50.41 | 37.33 | 2.043 | 12.04 | 17.66 | 8.56 |
| nlms | E+X+D padr_nogate-a2b1 | 2 | 59.42 | 49.81 | 35.47 | 1.963 | 11.52 | 16.96 | 8.48 |
| nlms | E+X+D padr_nogate-a2b10 | 2 | 56.70 | 41.56 | 24.86 | 1.761 | 10.59 | 27.11 | 4.20 |
| nlms | E+X+D padr_nogate-a2b4 | 2 | 58.27 | 45.62 | 30.00 | 1.841 | 11.36 | 22.47 | 5.87 |
| nlms | E+X+D res_wide | 2 | 59.67 | 50.09 | 36.97 | 1.961 | 11.43 | 17.30 | 8.07 |
| nlms | E+X+D+Y | 3 | 59.74 | 50.14 | 37.62 | 1.987 | 11.51 | 16.93 | 8.59 |
| nlms | E+X+Y | 3 | 59.20 | 49.61 | 36.70 | 1.986 | 11.65 | 17.78 | 8.06 |
| nlms | E+Y | 3 | 58.78 | 47.52 | 33.18 | 1.889 | 10.66 | 16.28 | 7.86 |
| nslms | E | 2 | 46.17 | 47.54 | 33.09 | 1.812 | 10.46 | 16.22 | 5.78 |
| nslms | E+D | 4 | 59.80 | 48.92 | 37.29 | 2.021 | 12.61 | 18.70 | 5.50 |
| nslms | E+D+Y | 2 | 59.46 | 49.93 | 39.19 | 2.018 | 12.87 | 19.35 | 5.57 |
| nslms | E+X | 4 | 58.73 | 49.79 | 38.18 | 2.043 | 12.97 | 19.99 | 5.27 |
| wrls | E | 2 | 55.85 | 43.49 | 22.99 | 1.985 | 11.11 | 16.18 | 5.85 |
| wrls | E+D | 4 | 59.14 | 50.39 | 36.16 | 2.189 | 14.33 | 19.16 | 6.74 |
| wrls | E+D+Y | 2 | 59.52 | 50.87 | 36.80 | 2.148 | 14.14 | 18.60 | 7.15 |
| wrls | E+X | 4 | 56.37 | 51.12 | 36.92 | 2.198 | 14.29 | 18.82 | 7.09 |

## kalman: Δ = (E+X) − (E+D)

- strong NL · erle_post: +1.333 [+0.712, +1.972] (n=180; seeds +2.907, +0.113, +0.877, +1.435)
- strong NL · pesq_dt: +0.009 [+0.003, +0.017] (n=180; seeds +0.062, -0.081, +0.052, +0.005)
- pre-convergence · erle_pre: -0.515 [-0.944, -0.125] (n=540; seeds +1.231, -1.771, -0.320, -1.202)
- after path change · erle_chg: +0.824 [+0.242, +1.452] (n=161; seeds +0.581, +0.279, +1.654, +0.781)
- after path change · pesq_dt: +0.014 [+0.006, +0.022] (n=270; seeds +0.060, -0.071, +0.054, +0.012)
- delay error >= 10 ms · erle_post: +1.422 [+0.611, +2.225] (n=400; seeds +1.223, +0.258, +3.893, +0.315)
- delay error >= 10 ms · pesq_dt: +0.017 [+0.012, +0.023] (n=400; seeds +0.063, -0.055, +0.044, +0.018)
- T60 0.9 s, converged, no NL · erle_post: -0.346 [-1.344, +0.720] (n=30; seeds -0.079, -0.645, -0.492, -0.170)
- T60 0.9 s, converged, no NL · pesq_dt: +0.010 [-0.007, +0.028] (n=30; seeds +0.044, -0.062, +0.050, +0.009)

P1 check (kalman): pesq_dt: spread 0.044 (threshold 0.05); erle_post: spread 2.148 (threshold 1.0)
  pesq_dt stratum means: NL none -0.005, NL mild +0.001, NL strong +0.009, T60 0.2 +0.007, T60 0.9 +0.007, path change +0.014, no change -0.010, delay 0 ms -0.010, delay 10 ms +0.001, delay 30 ms +0.034
  erle_post stratum means: NL none +0.035, NL mild +0.324, NL strong +1.333, T60 0.2 +0.641, T60 0.9 +0.542, path change +0.564, no change +0.564, delay 0 ms +0.716, delay 10 ms +0.661, delay 30 ms +2.183

## kalman: Y on top of E+D (C2)
- ΔSNR noisy: +0.031 [-0.024, +0.084] (n=540; seeds +0.237, -0.130)
- PESQ DT clean: +0.007 [+0.001, +0.013] (n=540; seeds -0.002, -0.024)
- ERLE post clean: +1.625 [+1.254, +2.021] (n=540; seeds +2.596, +0.910)

## kalmandtd: Δ = (E+X) − (E+D)

- strong NL · erle_post: +0.784 [+0.033, +1.501] (n=180; seeds +2.799, -1.231)
- strong NL · pesq_dt: +0.036 [+0.026, +0.046] (n=180; seeds -0.005, +0.077)
- pre-convergence · erle_pre: -1.102 [-1.542, -0.700] (n=540; seeds -0.743, -1.461)
- after path change · erle_chg: +1.005 [+0.156, +1.810] (n=161; seeds +1.837, +0.173)
- after path change · pesq_dt: +0.034 [+0.026, +0.042] (n=270; seeds -0.007, +0.075)
- delay error >= 10 ms · erle_post: +1.412 [+0.354, +2.442] (n=400; seeds +1.676, +1.148)
- delay error >= 10 ms · pesq_dt: +0.050 [+0.043, +0.058] (n=400; seeds +0.021, +0.080)
- T60 0.9 s, converged, no NL · erle_post: +1.867 [+0.734, +2.986] (n=30; seeds +2.832, +0.902)
- T60 0.9 s, converged, no NL · pesq_dt: +0.044 [+0.027, +0.063] (n=30; seeds +0.019, +0.070)

P1 check (kalmandtd): pesq_dt: spread 0.020 (threshold 0.05); erle_post: spread 3.786 (threshold 1.0)
  pesq_dt stratum means: NL none +0.049, NL mild +0.036, NL strong +0.036, T60 0.2 +0.035, T60 0.9 +0.043, path change +0.034, no change +0.047, delay 0 ms +0.054, delay 10 ms +0.046, delay 30 ms +0.054
  erle_post stratum means: NL none +0.869, NL mild +0.560, NL strong +0.784, T60 0.2 +0.345, T60 0.9 +0.986, path change +0.088, no change +1.387, delay 0 ms +1.197, delay 10 ms -0.482, delay 30 ms +3.305

## nlms: Δ = (E+X) − (E+D)

- strong NL · erle_post: -1.908 [-2.767, -1.082] (n=180; seeds -0.812, -2.490, -2.421)
- strong NL · pesq_dt: -0.046 [-0.057, -0.036] (n=180; seeds -0.033, -0.056, -0.049)
- pre-convergence · erle_pre: -1.250 [-1.657, -0.854] (n=540; seeds -1.197, -1.432, -1.121)
- after path change · erle_chg: -0.987 [-1.999, -0.010] (n=161; seeds -0.422, -0.598, -1.939)
- after path change · pesq_dt: -0.069 [-0.081, -0.058] (n=270; seeds -0.065, -0.069, -0.073)
- delay error >= 10 ms · erle_post: -0.238 [-1.198, +0.708] (n=400; seeds +0.640, -1.347, -0.007)
- delay error >= 10 ms · pesq_dt: -0.045 [-0.051, -0.038] (n=400; seeds -0.041, -0.054, -0.040)
- T60 0.9 s, converged, no NL · erle_post: -0.687 [-2.266, +0.793] (n=30; seeds -1.471, +1.058, -1.647)
- T60 0.9 s, converged, no NL · pesq_dt: -0.048 [-0.069, -0.028] (n=30; seeds -0.038, -0.055, -0.052)

P1 check (nlms): pesq_dt: spread 0.068 (threshold 0.05); erle_post: spread 4.284 (threshold 1.0)
  pesq_dt stratum means: NL none -0.077, NL mild -0.079, NL strong -0.046, T60 0.2 -0.088, T60 0.9 -0.051, path change -0.069, no change -0.065, delay 0 ms -0.071, delay 10 ms -0.070, delay 30 ms -0.020
  erle_post stratum means: NL none -0.316, NL mild -0.876, NL strong -1.908, T60 0.2 -0.744, T60 0.9 -1.560, path change -0.805, no change -1.262, delay 0 ms -0.990, delay 10 ms +1.904, delay 30 ms -2.380

## nlms: Y on top of E+D (C2)
- ΔSNR noisy: +0.101 [+0.052, +0.149] (n=540; seeds +0.262, +0.090, -0.050)
- PESQ DT clean: +0.042 [+0.036, +0.048] (n=540; seeds +0.052, +0.039, +0.034)
- ERLE post clean: -0.325 [-0.607, -0.029] (n=540; seeds -0.405, -0.388, -0.181)

## nslms: Δ = (E+X) − (E+D)

- strong NL · erle_post: +1.641 [+0.965, +2.345] (n=180; seeds +2.390, +0.770, -1.003, +4.409)
- strong NL · pesq_dt: +0.026 [+0.019, +0.034] (n=180; seeds +0.037, +0.032, +0.068, -0.032)
- pre-convergence · erle_pre: -1.068 [-1.476, -0.699] (n=540; seeds -0.740, -1.668, -1.140, -0.725)
- after path change · erle_chg: +0.895 [+0.266, +1.530] (n=161; seeds +1.614, +0.362, -1.474, +3.078)
- after path change · pesq_dt: +0.024 [+0.017, +0.032] (n=270; seeds +0.076, +0.012, +0.063, -0.053)
- delay error >= 10 ms · erle_post: +0.991 [+0.326, +1.682] (n=400; seeds +1.860, -0.573, -0.032, +2.708)
- delay error >= 10 ms · pesq_dt: +0.038 [+0.033, +0.043] (n=400; seeds +0.057, +0.029, +0.079, -0.012)
- T60 0.9 s, converged, no NL · erle_post: +0.826 [-0.218, +2.023] (n=30; seeds +0.286, +0.283, -2.228, +4.961)
- T60 0.9 s, converged, no NL · pesq_dt: +0.019 [+0.007, +0.031] (n=30; seeds +0.082, -0.010, +0.068, -0.064)

P1 check (nslms): pesq_dt: spread 0.037 (threshold 0.05); erle_post: spread 2.787 (threshold 1.0)
  pesq_dt stratum means: NL none +0.028, NL mild +0.012, NL strong +0.026, T60 0.2 +0.022, T60 0.9 +0.025, path change +0.024, no change +0.020, delay 0 ms +0.023, delay 10 ms +0.027, delay 30 ms +0.050
  erle_post stratum means: NL none +0.247, NL mild +0.736, NL strong +1.641, T60 0.2 +0.377, T60 0.9 +1.336, path change +1.103, no change +0.646, delay 0 ms +0.752, delay 10 ms +2.384, delay 30 ms -0.403

## nslms: Y on top of E+D (C2)
- ΔSNR noisy: +0.044 [+0.003, +0.083] (n=540; seeds -0.024, +0.286)
- PESQ DT clean: -0.003 [-0.008, +0.003] (n=540; seeds +0.016, -0.033)
- ERLE post clean: +1.010 [+0.706, +1.315] (n=540; seeds +0.082, +1.724)

## wrls: Δ = (E+X) − (E+D)

- strong NL · erle_post: +1.669 [+1.098, +2.266] (n=180; seeds +0.595, -0.941, +4.295, +2.728)
- strong NL · pesq_dt: +0.010 [+0.002, +0.019] (n=180; seeds +0.004, +0.095, -0.047, -0.012)
- pre-convergence · erle_pre: -2.770 [-3.379, -2.198] (n=540; seeds -2.145, -2.555, -3.378, -3.004)
- after path change · erle_chg: +0.767 [+0.065, +1.452] (n=161; seeds -0.871, +0.663, +2.081, +1.198)
- after path change · pesq_dt: +0.006 [-0.001, +0.013] (n=270; seeds -0.006, +0.090, -0.047, -0.012)
- delay error >= 10 ms · erle_post: +4.723 [+3.902, +5.555] (n=400; seeds +4.116, +4.871, +5.407, +4.500)
- delay error >= 10 ms · pesq_dt: +0.021 [+0.015, +0.026] (n=400; seeds +0.017, +0.090, -0.020, -0.005)
- T60 0.9 s, converged, no NL · erle_post: +2.386 [+1.458, +3.417] (n=30; seeds +3.427, +1.482, +3.234, +1.403)
- T60 0.9 s, converged, no NL · pesq_dt: +0.018 [+0.003, +0.034] (n=30; seeds +0.004, +0.104, -0.032, -0.005)

P1 check (wrls): pesq_dt: spread 0.016 (threshold 0.05); erle_post: spread 4.980 (threshold 1.0)
  pesq_dt stratum means: NL none +0.011, NL mild +0.006, NL strong +0.010, T60 0.2 +0.005, T60 0.9 +0.010, path change +0.006, no change +0.012, delay 0 ms +0.011, delay 10 ms +0.020, delay 30 ms +0.021
  erle_post stratum means: NL none +0.574, NL mild -0.043, NL strong +1.669, T60 0.2 +0.733, T60 0.9 +1.204, path change +0.196, no change +1.270, delay 0 ms +1.093, delay 10 ms +4.937, delay 30 ms +4.510

## wrls: Y on top of E+D (C2)
- ΔSNR noisy: -0.184 [-0.252, -0.121] (n=540; seeds +0.169, -0.232)
- PESQ DT clean: -0.041 [-0.048, -0.033] (n=540; seeds -0.059, +0.033)
- ERLE post clean: +0.484 [+0.147, +0.816] (n=540; seeds +1.090, -0.929)

## C3: spread of DT PESQ across input sets (E, E+X, E+D)

- spread(nlms) − spread(kalman) = +0.043, 95 % CI low +0.028
- spread(nlms) − spread(wrls) = +0.019, 95 % CI low +0.009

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
 "kalmandtd H1 (X wins somewhere)": {
  "erle": true,
  "pesq": true
 },
 "kalmandtd H2 (D wins at long T60)": {
  "erle": false,
  "pesq": false
 },
 "kalmandtd C1 sign flip": false,
 "kalmandtd P1 go": true,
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
  "erle": false,
  "pesq": false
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
  "pesq": false
 },
 "wrls H2 (D wins at long T60)": {
  "erle": false,
  "pesq": false
 },
 "wrls C1 sign flip": false,
 "wrls P1 go": true,
 "wrls C2": false,
 "C3": true
}
```