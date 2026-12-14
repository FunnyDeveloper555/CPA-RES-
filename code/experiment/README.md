# res_study — Idea 1: What should a residual echo suppressor see?

Plan and success criteria: `PLAN.md` (fixed before any training).

## Run order on the GTX 1070 PC (installed in `C:\data\res_study`)
Double-click **`run_pilot.bat`** once. It runs everything up to the pilot decision without further input (about 3–5 hours) and writes one line per finished step to `logs\status.txt`:

1. downloads the clean near-end speech of the AEC Challenge synthetic set with Git LFS (10,000 files, 1,622 speakers, ~3.2 GB; train/val/test are speaker-disjoint via `meta.csv`)
2. checks packages, GPU, PESQ and the speech pool (`check_env.py`, `check_speech.py`)
3. P0: tunes and checks the four linear AEC stages → `p0_linear.json` (stops here if P0 fails)
4. simulates all clips and runs the four linear stages (resumable)
5. P1 pilot: E+X vs E+D on NLMS, 1 seed → `C:\data\res_study_runs\pilot\analysis.md`

No pip install is needed: pyroomacoustics is bundled in `vendor\` and PESQ comes from `pesq_score.dll`, built from the same C code as the `pesq` package (identical scores; the package has no Windows wheel).

Later stages (only if P0 and P1 pass): `04_stageA.bat` (~12 h), `05_stageB.bat` (~9 h). The single-step scripts `00`–`03` and `09_collect_results.bat` remain for manual use.

## Files
- `dsp.py` STFT, speech pool (speaker-disjoint splits from the AEC Challenge `meta.csv` or the LibriSpeech layout; skips Git-LFS placeholders and noisy far-end files), nonlinearity
- `fetch_speech.py` Git-LFS download of the clean speech; `pesq_compat.py` PESQ without a compiler
- `simulate.py` image-method early RIR + exponential tail with target T60, clip layout and factors
- `linear_aec.py` NLMS / NSLMS / Kalman / wRLS on one shared subband structure
- `make_data.py` data generation → `<DATA>/<split>/<id>_base.flac` (x, y, s, n) and `<id>_<alg>.flac` (e, d̂)
- `res_model.py`, `train.py` fixed-size causal GRU RES (≈ 1.0 M parameters; absent inputs are zero slots)
- `evaluate.py` per-clip ERLE (pre/post convergence, after path change), DT PESQ, SI-SDR, DSML/RESL, ΔSNR
- `analyze.py` stratum means, paired bootstrap CIs, criteria C1–C3 and the P1 check → `analysis.md`
