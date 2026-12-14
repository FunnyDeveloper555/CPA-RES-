# Analysis (pre-registered criteria, PLAN.md)

## Mean metrics per linear stage and input set (test split, noise-free; ERLE capped at 60 dB per clip)

| alg | set | seeds | ERLE pre | ERLE post | ERLE chg | PESQ DT | SI-SDR DT | DSML | RESL |
|---|---|---|---|---|---|---|---|---|---|
| nlms | E+D | 1 | 59.67 | 50.31 | 38.96 | 1.686 | 7.65 | 10.82 | 9.62 |
| nlms | E+X | 1 | 58.65 | 49.42 | 37.82 | 1.612 | 5.89 | 9.29 | 9.21 |

## nlms: Δ = (E+X) − (E+D)

- strong NL · erle_post: -3.045 [-4.497, -1.626] (n=180; seeds -3.045)
- strong NL · pesq_dt: -0.050 [-0.064, -0.037] (n=180; seeds -0.050)
- pre-convergence · erle_pre: -1.015 [-1.471, -0.602] (n=540; seeds -1.015)
- after path change · erle_chg: -1.143 [-2.508, +0.180] (n=161; seeds -1.143)
- after path change · pesq_dt: -0.058 [-0.076, -0.043] (n=270; seeds -0.058)
- delay error >= 10 ms · erle_post: -0.264 [-1.414, +0.886] (n=400; seeds -0.264)
- delay error >= 10 ms · pesq_dt: -0.056 [-0.067, -0.046] (n=400; seeds -0.056)
- T60 0.9 s, converged, no NL · erle_post: +0.069 [-3.222, +3.163] (n=30; seeds +0.069)
- T60 0.9 s, converged, no NL · pesq_dt: -0.099 [-0.159, -0.048] (n=30; seeds -0.099)

P1 check (nlms): pesq_dt: spread 0.117 (threshold 0.05); erle_post: spread 9.199 (threshold 1.0)
  pesq_dt stratum means: NL none -0.092, NL mild -0.078, NL strong -0.050, T60 0.2 -0.088, T60 0.9 -0.053, path change -0.058, no change -0.089, delay 0 ms -0.135, delay 10 ms -0.095, delay 30 ms -0.018
  erle_post stratum means: NL none +0.108, NL mild +0.268, NL strong -3.045, T60 0.2 -0.796, T60 0.9 -1.246, path change -1.289, no change -0.491, delay 0 ms -1.216, delay 10 ms +4.336, delay 30 ms -4.864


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
 "nlms P1 go": true
}
```