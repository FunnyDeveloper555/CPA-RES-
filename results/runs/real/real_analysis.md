# Real-recording check: official AECMOS v4 on AEC Challenge real recordings

st = far-end single talk (echo MOS matters), dt = double talk (echo and degradation MOS), nst = near-end single talk
(degradation MOS). Higher is better. Seed means per clip, then mean over clips. NLMS: st and nst only.

## st

| linear AEC | set | seeds | echo MOS | deg MOS | clips |
|---|---|---|---|---|---|
| kalman | AEC only | 1 | 3.907 | 4.999 | 300 |
| kalman | E | 2 | 4.348 | 4.999 | 300 |
| kalman | E+D | 4 | 4.411 | 4.999 | 300 |
| kalman | E+D+Y | 2 | 4.412 | 4.998 | 300 |
| kalman | E+X | 4 | 4.288 | 4.999 | 300 |
| kalman | E+X+D | 2 | 4.373 | 4.999 | 300 |
| kalman | E+X+D padr | 2 | 4.413 | 4.998 | 300 |
| kalman | E+X+D padr_nogate | 2 | 4.360 | 4.998 | 300 |
| kalman | E+X+D padr_nogate-a2b1 | 2 | 4.368 | 4.998 | 300 |
| kalman | E+X+D padr_nogate-a2b10 | 2 | 4.270 | 4.999 | 300 |
| kalman | E+X+D padr_nogate-a2b4 | 2 | 4.325 | 4.998 | 300 |
| kalman | E+X+D res_wide | 2 | 4.424 | 4.999 | 300 |
| nlms | AEC only | 1 | 3.657 | 4.999 | 300 |
| nlms | E | 3 | 4.233 | 4.999 | 300 |
| nlms | E+D | 3 | 4.487 | 4.998 | 300 |
| nlms | E+D+Y | 3 | 4.474 | 4.998 | 300 |
| nlms | E+X | 3 | 4.377 | 4.999 | 300 |
| nlms | E+X+D | 3 | 4.467 | 4.998 | 300 |
| nlms | E+X+D padr | 2 | 4.454 | 4.998 | 300 |
| nlms | E+X+D padr_nogate | 2 | 4.455 | 4.998 | 300 |
| nlms | E+X+D padr_nogate-a2b1 | 2 | 4.436 | 4.998 | 300 |
| nlms | E+X+D padr_nogate-a2b10 | 2 | 4.345 | 4.999 | 300 |
| nlms | E+X+D padr_nogate-a2b4 | 2 | 4.399 | 4.998 | 300 |
| nlms | E+X+D res_wide | 2 | 4.462 | 4.998 | 300 |
| nlms | E+X+D+Y | 3 | 4.422 | 4.998 | 300 |
| nlms | E+X+Y | 3 | 4.380 | 4.999 | 300 |
| nlms | E+Y | 3 | 4.421 | 4.998 | 300 |
| none | mic | 1 | 2.224 | 5.000 | 300 |
| nslms | AEC only | 1 | 3.602 | 4.999 | 300 |
| nslms | E | 2 | 4.227 | 4.999 | 300 |
| nslms | E+D | 4 | 4.453 | 4.999 | 300 |
| nslms | E+D+Y | 2 | 4.450 | 4.999 | 300 |
| nslms | E+X | 4 | 4.131 | 4.999 | 300 |
| wrls | AEC only | 1 | 3.695 | 4.999 | 300 |
| wrls | E | 2 | 4.282 | 4.999 | 300 |
| wrls | E+D | 4 | 4.439 | 4.998 | 300 |
| wrls | E+D+Y | 2 | 4.457 | 4.998 | 300 |
| wrls | E+X | 4 | 4.265 | 4.999 | 300 |

## dt

| linear AEC | set | seeds | echo MOS | deg MOS | clips |
|---|---|---|---|---|---|
| kalman | AEC only | 1 | 3.875 | 3.908 | 300 |
| kalman | E | 2 | 4.399 | 1.931 | 300 |
| kalman | E+D | 4 | 4.375 | 3.307 | 300 |
| kalman | E+D+Y | 2 | 4.362 | 3.473 | 300 |
| kalman | E+X | 4 | 4.325 | 3.507 | 300 |
| kalman | E+X+D | 2 | 4.325 | 3.176 | 300 |
| kalman | E+X+D padr | 2 | 4.383 | 3.182 | 300 |
| kalman | E+X+D padr_nogate | 2 | 4.341 | 3.363 | 300 |
| kalman | E+X+D padr_nogate-a2b1 | 2 | 4.375 | 3.371 | 300 |
| kalman | E+X+D padr_nogate-a2b10 | 2 | 4.247 | 3.681 | 300 |
| kalman | E+X+D padr_nogate-a2b4 | 2 | 4.294 | 3.616 | 300 |
| kalman | E+X+D res_wide | 2 | 4.355 | 3.200 | 300 |
| none | mic | 1 | 2.688 | 3.987 | 300 |
| nslms | AEC only | 1 | 3.490 | 3.817 | 300 |
| nslms | E | 2 | 4.204 | 2.234 | 300 |
| nslms | E+D | 4 | 4.306 | 2.953 | 300 |
| nslms | E+D+Y | 2 | 4.328 | 2.880 | 300 |
| nslms | E+X | 4 | 4.163 | 3.347 | 300 |
| wrls | AEC only | 1 | 3.693 | 3.897 | 300 |
| wrls | E | 2 | 4.473 | 1.783 | 300 |
| wrls | E+D | 4 | 4.316 | 3.380 | 300 |
| wrls | E+D+Y | 2 | 4.303 | 3.346 | 300 |
| wrls | E+X | 4 | 4.263 | 3.420 | 300 |

## nst

| linear AEC | set | seeds | echo MOS | deg MOS | clips |
|---|---|---|---|---|---|
| kalman | AEC only | 1 | 4.999 | 3.472 | 300 |
| kalman | E | 2 | 4.997 | 2.108 | 300 |
| kalman | E+D | 4 | 4.998 | 3.595 | 300 |
| kalman | E+D+Y | 2 | 4.998 | 3.668 | 300 |
| kalman | E+X | 4 | 4.998 | 3.634 | 300 |
| kalman | E+X+D | 2 | 4.998 | 3.671 | 300 |
| kalman | E+X+D padr | 2 | 4.998 | 3.653 | 300 |
| kalman | E+X+D padr_nogate | 2 | 4.998 | 3.714 | 300 |
| kalman | E+X+D padr_nogate-a2b1 | 2 | 4.998 | 3.715 | 300 |
| kalman | E+X+D padr_nogate-a2b10 | 2 | 4.998 | 3.627 | 300 |
| kalman | E+X+D padr_nogate-a2b4 | 2 | 4.998 | 3.651 | 300 |
| kalman | E+X+D res_wide | 2 | 4.998 | 3.631 | 300 |
| nlms | AEC only | 1 | 4.999 | 3.472 | 300 |
| nlms | E | 3 | 4.998 | 2.736 | 300 |
| nlms | E+D | 3 | 4.998 | 3.643 | 300 |
| nlms | E+D+Y | 3 | 4.998 | 3.655 | 300 |
| nlms | E+X | 3 | 4.998 | 3.584 | 300 |
| nlms | E+X+D | 3 | 4.998 | 3.691 | 300 |
| nlms | E+X+D padr | 2 | 4.998 | 3.692 | 300 |
| nlms | E+X+D padr_nogate | 2 | 4.998 | 3.643 | 300 |
| nlms | E+X+D padr_nogate-a2b1 | 2 | 4.998 | 3.691 | 300 |
| nlms | E+X+D padr_nogate-a2b10 | 2 | 4.998 | 3.638 | 300 |
| nlms | E+X+D padr_nogate-a2b4 | 2 | 4.998 | 3.674 | 300 |
| nlms | E+X+D res_wide | 2 | 4.998 | 3.649 | 300 |
| nlms | E+X+D+Y | 3 | 4.998 | 3.653 | 300 |
| nlms | E+X+Y | 3 | 4.998 | 3.634 | 300 |
| nlms | E+Y | 3 | 4.998 | 3.481 | 300 |
| none | mic | 1 | 4.999 | 3.472 | 300 |
| nslms | AEC only | 1 | 4.999 | 3.472 | 300 |
| nslms | E | 2 | 4.998 | 2.476 | 300 |
| nslms | E+D | 4 | 4.998 | 3.609 | 300 |
| nslms | E+D+Y | 2 | 4.998 | 3.618 | 300 |
| nslms | E+X | 4 | 4.998 | 3.574 | 300 |
| wrls | AEC only | 1 | 4.999 | 3.472 | 300 |
| wrls | E | 2 | 4.993 | 2.089 | 300 |
| wrls | E+D | 4 | 4.998 | 3.626 | 300 |
| wrls | E+D+Y | 2 | 4.998 | 3.686 | 300 |
| wrls | E+X | 4 | 4.998 | 3.596 | 300 |

## Contrasts (paired by clip; CI = clip bootstrap of seed means; SE = across seeds)

- nlms E+X − E+D · st echo_mos: -0.110 [-0.140, -0.084], seeds -0.189, -0.030, -0.113, SE 0.046 (n=300)
- nlms E+X − E+D · nst deg_mos: -0.059 [-0.083, -0.036], seeds -0.062, -0.073, -0.042, SE 0.009 (n=300)
- nlms E+D+Y − E+D · st echo_mos: -0.014 [-0.028, -0.000], seeds -0.003, -0.024, -0.014, SE 0.006 (n=300)
- nlms E+D+Y − E+D · nst deg_mos: +0.012 [+0.002, +0.022], seeds +0.041, +0.019, -0.025, SE 0.020 (n=300)
- nlms E+D − E · st echo_mos: +0.254 [+0.218, +0.292], seeds +0.314, +0.321, +0.127, SE 0.064 (n=300)
- nlms E+D − E · nst deg_mos: +0.907 [+0.831, +0.984], seeds +0.890, +0.686, +1.145, SE 0.133 (n=300)
- nslms E+X − E+D · st echo_mos: -0.322 [-0.379, -0.268], seeds -0.297, -0.382, -0.424, -0.185, SE 0.053 (n=300)
- nslms E+X − E+D · dt echo_mos: -0.143 [-0.171, -0.115], seeds -0.154, -0.153, -0.210, -0.055, SE 0.032 (n=300)
- nslms E+X − E+D · dt deg_mos: +0.395 [+0.324, +0.462], seeds +0.330, +0.392, +0.620, +0.237, SE 0.081 (n=300)
- nslms E+X − E+D · nst deg_mos: -0.035 [-0.052, -0.020], seeds -0.095, -0.024, -0.063, +0.041, SE 0.029 (n=300)
- nslms E+D+Y − E+D · st echo_mos: -0.010 [-0.024, +0.005], seeds +0.020, -0.040, SE 0.030 (n=300)
- nslms E+D+Y − E+D · dt echo_mos: +0.013 [-0.002, +0.027], seeds +0.003, +0.023, SE 0.010 (n=300)
- nslms E+D+Y − E+D · dt deg_mos: -0.107 [-0.157, -0.055], seeds -0.123, -0.091, SE 0.016 (n=300)
- nslms E+D+Y − E+D · nst deg_mos: +0.032 [+0.013, +0.051], seeds +0.122, -0.057, SE 0.090 (n=300)
- nslms E+D − E · st echo_mos: +0.233 [+0.185, +0.283], seeds +0.241, +0.225, SE 0.008 (n=300)
- nslms E+D − E · dt echo_mos: +0.111 [+0.074, +0.151], seeds +0.133, +0.089, SE 0.022 (n=300)
- nslms E+D − E · dt deg_mos: +0.753 [+0.656, +0.848], seeds +0.672, +0.833, SE 0.081 (n=300)
- nslms E+D − E · nst deg_mos: +1.110 [+1.034, +1.189], seeds +0.961, +1.258, SE 0.149 (n=300)
- kalman E+X − E+D · st echo_mos: -0.124 [-0.165, -0.085], seeds -0.123, -0.060, -0.124, -0.188, SE 0.026 (n=300)
- kalman E+X − E+D · dt echo_mos: -0.049 [-0.067, -0.032], seeds -0.014, -0.043, -0.082, -0.058, SE 0.014 (n=300)
- kalman E+X − E+D · dt deg_mos: +0.200 [+0.156, +0.243], seeds +0.156, -0.102, +0.550, +0.194, SE 0.134 (n=300)
- kalman E+X − E+D · nst deg_mos: +0.039 [+0.023, +0.056], seeds -0.012, +0.060, +0.105, +0.001, SE 0.027 (n=300)
- kalman E+D+Y − E+D · st echo_mos: +0.021 [+0.005, +0.038], seeds +0.033, +0.010, SE 0.011 (n=300)
- kalman E+D+Y − E+D · dt echo_mos: -0.001 [-0.013, +0.011], seeds +0.008, -0.011, SE 0.009 (n=300)
- kalman E+D+Y − E+D · dt deg_mos: +0.005 [-0.025, +0.034], seeds +0.038, -0.029, SE 0.033 (n=300)
- kalman E+D+Y − E+D · nst deg_mos: +0.058 [+0.040, +0.077], seeds +0.094, +0.022, SE 0.036 (n=300)
- kalman E+D − E · st echo_mos: +0.043 [+0.010, +0.079], seeds +0.025, +0.062, SE 0.019 (n=300)
- kalman E+D − E · dt echo_mos: -0.036 [-0.068, -0.003], seeds -0.085, +0.013, SE 0.049 (n=300)
- kalman E+D − E · dt deg_mos: +1.537 [+1.436, +1.642], seeds +1.507, +1.568, SE 0.031 (n=300)
- kalman E+D − E · nst deg_mos: +1.502 [+1.422, +1.580], seeds +1.503, +1.500, SE 0.001 (n=300)
- wrls E+X − E+D · st echo_mos: -0.174 [-0.221, -0.132], seeds -0.231, -0.242, -0.103, -0.120, SE 0.036 (n=300)
- wrls E+X − E+D · dt echo_mos: -0.053 [-0.072, -0.034], seeds -0.093, -0.049, -0.071, +0.000, SE 0.020 (n=300)
- wrls E+X − E+D · dt deg_mos: +0.040 [+0.002, +0.078], seeds -0.026, +0.169, +0.057, -0.038, SE 0.048 (n=300)
- wrls E+X − E+D · nst deg_mos: -0.030 [-0.044, -0.018], seeds -0.065, -0.073, +0.048, -0.032, SE 0.028 (n=300)
- wrls E+D+Y − E+D · st echo_mos: +0.012 [+0.001, +0.023], seeds +0.028, -0.004, SE 0.016 (n=300)
- wrls E+D+Y − E+D · dt echo_mos: -0.017 [-0.031, -0.003], seeds -0.041, +0.008, SE 0.024 (n=300)
- wrls E+D+Y − E+D · dt deg_mos: -0.036 [-0.067, -0.003], seeds -0.153, +0.081, SE 0.117 (n=300)
- wrls E+D+Y − E+D · nst deg_mos: +0.057 [+0.037, +0.080], seeds +0.054, +0.061, SE 0.004 (n=300)
- wrls E+D − E · st echo_mos: +0.162 [+0.117, +0.208], seeds +0.263, +0.061, SE 0.101 (n=300)
- wrls E+D − E · dt echo_mos: -0.153 [-0.190, -0.116], seeds +0.022, -0.327, SE 0.174 (n=300)
- wrls E+D − E · dt deg_mos: +1.599 [+1.495, +1.700], seeds +1.533, +1.664, SE 0.065 (n=300)
- wrls E+D − E · nst deg_mos: +1.540 [+1.450, +1.626], seeds +1.160, +1.921, SE 0.380 (n=300)
