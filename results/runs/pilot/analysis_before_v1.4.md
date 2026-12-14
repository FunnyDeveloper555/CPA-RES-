# Analysis (pre-registered criteria, PLAN.md)

## Mean metrics per linear stage and input set (test split, noise-free)

| alg | set | seeds | ERLE pre | ERLE post | ERLE chg | PESQ DT | SI-SDR DT | DSML | RESL |
|---|---|---|---|---|---|---|---|---|---|
| nlms | E+D | 1 | 96.97 | 60.10 | 41.63 | 1.686 | 7.65 | 10.82 | 9.62 |
| nlms | E+X | 1 | 85.28 | 58.54 | 39.98 | 1.612 | 5.89 | 9.29 | 9.21 |

## nlms: Δ = (E+X) − (E+D)

- strong NL · erle_post: -5.258 [-7.491, -3.127] (n=180; seeds -5.258)
- strong NL · pesq_dt: -0.050 [-0.064, -0.037] (n=180; seeds -0.050)
- pre-convergence · erle_pre: -11.686 [-12.672, -10.736] (n=540; seeds -11.686)
- after path change · erle_chg: -1.654 [-3.648, +0.273] (n=161; seeds -1.654)
- after path change · pesq_dt: -0.058 [-0.076, -0.043] (n=270; seeds -0.058)
- delay error >= 10 ms · erle_post: +0.204 [-1.082, +1.503] (n=400; seeds +0.204)
- delay error >= 10 ms · pesq_dt: -0.056 [-0.067, -0.046] (n=400; seeds -0.056)
- T60 0.9 s, converged, no NL · erle_post: +4.020 [-0.972, +9.414] (n=30; seeds +4.020)
- T60 0.9 s, converged, no NL · pesq_dt: -0.099 [-0.159, -0.048] (n=30; seeds -0.099)

P1 check (nlms): pesq_dt: spread 0.043 (threshold 0.05); erle_post: spread 6.567 (threshold 1.0)
  pesq_dt stratum means: NL none -0.092, NL mild -0.078, NL strong -0.050, T60 0.2 -0.088, T60 0.9 -0.053, path change -0.058, no change -0.089
  erle_post stratum means: NL none +1.310, NL mild -0.712, NL strong -5.258, T60 0.2 -2.547, T60 0.9 -1.649, path change -3.629, no change +0.522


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