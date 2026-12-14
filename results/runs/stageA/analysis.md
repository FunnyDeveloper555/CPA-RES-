# Analysis (pre-registered criteria, PLAN.md)

## Mean metrics per linear stage and input set (test split, noise-free; ERLE capped at 60 dB per clip)

| alg | set | seeds | ERLE pre | ERLE post | ERLE chg | PESQ DT | SI-SDR DT | DSML | RESL |
|---|---|---|---|---|---|---|---|---|---|
| nlms | E | 3 | 49.22 | 44.66 | 27.83 | 1.726 | 7.52 | 13.29 | 7.26 |
| nlms | E+D | 3 | 59.71 | 50.31 | 37.61 | 1.959 | 11.31 | 16.61 | 8.31 |
| nlms | E+D+Y | 3 | 59.64 | 49.98 | 37.25 | 2.000 | 11.67 | 17.34 | 8.31 |
| nlms | E+X | 3 | 58.46 | 49.27 | 36.62 | 1.892 | 10.28 | 14.79 | 8.66 |
| nlms | E+X+D | 3 | 59.78 | 50.38 | 37.36 | 1.966 | 11.42 | 16.96 | 8.30 |
| nlms | E+X+D+Y | 3 | 59.74 | 50.14 | 37.62 | 1.987 | 11.51 | 16.93 | 8.59 |
| nlms | E+X+Y | 3 | 59.20 | 49.61 | 36.70 | 1.986 | 11.65 | 17.78 | 8.06 |
| nlms | E+Y | 3 | 58.78 | 47.52 | 33.18 | 1.889 | 10.66 | 16.28 | 7.86 |

## nlms: Δ = (E+X) − (E+D)

- strong NL · erle_post: -1.908 [-2.787, -1.084] (n=180; seeds -0.812, -2.490, -2.421)
- strong NL · pesq_dt: -0.046 [-0.057, -0.035] (n=180; seeds -0.033, -0.056, -0.049)
- pre-convergence · erle_pre: -1.250 [-1.662, -0.857] (n=540; seeds -1.197, -1.432, -1.121)
- after path change · erle_chg: -0.987 [-1.997, -0.019] (n=161; seeds -0.422, -0.598, -1.939)
- after path change · pesq_dt: -0.069 [-0.081, -0.058] (n=270; seeds -0.065, -0.069, -0.073)
- delay error >= 10 ms · erle_post: -0.238 [-1.166, +0.694] (n=400; seeds +0.640, -1.347, -0.007)
- delay error >= 10 ms · pesq_dt: -0.045 [-0.051, -0.038] (n=400; seeds -0.041, -0.054, -0.040)
- T60 0.9 s, converged, no NL · erle_post: -0.687 [-2.274, +0.798] (n=30; seeds -1.471, +1.058, -1.647)
- T60 0.9 s, converged, no NL · pesq_dt: -0.048 [-0.069, -0.028] (n=30; seeds -0.038, -0.055, -0.052)

P1 check (nlms): pesq_dt: spread 0.068 (threshold 0.05); erle_post: spread 4.284 (threshold 1.0)
  pesq_dt stratum means: NL none -0.077, NL mild -0.079, NL strong -0.046, T60 0.2 -0.088, T60 0.9 -0.051, path change -0.069, no change -0.065, delay 0 ms -0.071, delay 10 ms -0.070, delay 30 ms -0.020
  erle_post stratum means: NL none -0.316, NL mild -0.876, NL strong -1.908, T60 0.2 -0.744, T60 0.9 -1.560, path change -0.805, no change -1.262, delay 0 ms -0.990, delay 10 ms +1.904, delay 30 ms -2.380

## nlms: Y on top of E+D (C2)
- ΔSNR noisy: +0.101 [+0.052, +0.149] (n=540; seeds +0.262, +0.090, -0.050)
- PESQ DT clean: +0.042 [+0.035, +0.048] (n=540; seeds +0.052, +0.039, +0.034)
- ERLE post clean: -0.325 [-0.613, -0.028] (n=540; seeds -0.405, -0.388, -0.181)


## Verdicts

```
{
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
 "nlms C2": false
}
```