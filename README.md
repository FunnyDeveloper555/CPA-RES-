# CPA-RES: coherence- and phase-aware neural residual echo suppression — code and results

This package holds the code and data behind the manuscript *Coherence- and Phase-Aware Neural Residual Echo
Suppression*: the experiment code that trained and scored every model, the per-clip scores of all 134 trained models,
the analysis scripts that turn those scores into every table, figure and number in the paper, and the figures.

**Two names differ between this package and the paper.**

- **A2 is CPA-RES.** `A2` (and `a2` in model names) is the internal tag the method had during the project. Code, file
  names and result files keep it, so that they stay exactly as they were run.
- **"Pre-registered" is "pre-specified".** The plan documents, code comments and reports say "pre-registered"; the
  paper says "pre-specified". Both mean the same thing: models, metrics, statistics and decision rules were fixed in
  dated internal plan documents (`docs/PLAN.md`) before each evaluation, and were not deposited in a public registry.

**Quick start.** With Python 3 and numpy, pandas, scipy and matplotlib (tested with Python 3.13, numpy 2.5.3, pandas
3.0.5, scipy 1.18.1, matplotlib 3.11.2):

```
python code/analysis/run_all.py
```

This rebuilds all result files, Tables 1–6, both figures and the two exploratory checks from `results/runs` in about
one minute.

## What was checked

- `run_all.py` was run on this package as it is (11 December 2026). Every result file and both figures came out
  byte-identical to the files the analysis produced for the paper
- All 232 numbers in the manuscript's Tables 1–6 were compared with `results/tables/*.csv` when the tables were made
  (9 December 2026), and all of them matched. The tables have not changed since.
- `08_recording_level.py` and `09_window_sensitivity.py` were written from the analysis cells that produced the two
  exploratory checks; only the paths changed. Their output is byte-identical to the result files of those cells.

## Folders

```
README.md                  this file
figures/                   Fig. 1 and Fig. 2 (6.3 in wide, 600 dpi)
results/
  runs/                    raw scores, copied from C:\data\res_study_runs (model weights left out, see below)
    <experiment>/<model>/  config.json (training settings), log.json (loss per epoch), eval.csv (per simulated clip)
    real*/                 per-recording AECMOS for every model on each real-recording set
    real_confirm_guids.json  the 300 held-out recordings (AEC Challenge datasets/real)
  part4_2023/              pre-registered confirmation on the ICASSP 2023 blind set (Tables 1–4)
  part4_2022/              the same analysis code on the ICASSP 2022 blind set (Tables 1, 4, 5)
  full_study/              first analysis of the 2022 set (pre-registered F1/F2 test), held-out 300 recordings,
                           simulated PESQ of every model, and the full-study report
  secondary/               intervals for Table 6 (held-out recordings, simulated PESQ)
  development/             earlier decision points: A2 pilot gates, choice and confirmation of beta = 4
  tables/                  Tables 1–6 as CSV (numbers and the printed text), seed SDs, tables.md
  figure_data/             fig2_points.csv, the numbers plotted in Fig. 2
code/
  experiment/              Python and batch files that ran on the PC (C:\data\res_study): data simulation, linear
                           echo cancellers, RES models, training, synthetic and real-recording scoring, Part 4 analysis
  analysis/                01–09 analysis scripts and run_all.py
logs/                      console logs of every step on the PC (training, scoring, downloads, status lines)
docs/                      PLAN.md (research plan and its dated amendments, v1.0–v4.0),
                           RESULTS_stageAB.md (results notes of the first two stages)
```

## Where each table, figure and number comes from

| In the paper | Result file(s) | Made by |
|---|---|---|
| Table 1, 2023 column | `results/part4_2023/blind2023_criteria.json` | `03_blind_tests_part4.py` |
| Table 1, 2022 column | `results/part4_2022/blind2022_criteria.json` | `03_blind_tests_part4.py` |
| Table 2 | `results/part4_2023/blind2023_model_summary.csv`, `blind2023_no_res_baselines.csv` | `03_blind_tests_part4.py` |
| Table 3 | `results/part4_2023/blind2023_A2_minus_baselines.csv` | `03_blind_tests_part4.py` |
| Table 4 | `results/part4_2023/blind2023_kalman_ablations.csv`, `results/part4_2022/blind2022_kalman_ablations.csv` | `03_blind_tests_part4.py` |
| Table 5 | `results/part4_2022/blind2022_A2_minus_baselines.csv` | `03_blind_tests_part4.py` |
| Table 6, held-out columns | `results/secondary/heldout300_A2_minus_EX.csv` (from `full_study/heldout_seed_means.csv`) | `02` then `04` |
| Table 6, simulated PESQ columns; PESQ of the ablations (Section 6.5) | `results/secondary/synthetic_pesq_differences.csv` (from `full_study/synthetic_dt_pesq_by_run.csv`) | `01` then `04` |
| Seed standard deviations (Section 6.2) | `results/tables/seed_sd.csv` | `06_paper_tables.py` |
| Fig. 1 (schematic, no data) | `figures/fig1_signal_flow.png` | `07_figures.py` |
| Fig. 2 | `figures/fig2_operating_points.png`; data in `results/figure_data/fig2_points.csv` | `07_figures.py` |
| Failed F1/F2 test on the 2022 set (Section 6.4) | `results/full_study/criteria.json`, `REPORT.md` | `02_full_study_2022.py` |
| Choice of beta = 4 and its confirmation (Section 5.6) | `results/development/*.csv` | `05a`, `05b` |
| Tables 1–6 as printed | `results/tables/table1_criteria.csv` … `table6_secondary.csv`, `tables.md` | `06_paper_tables.py` |
| Recording-level check, leave-one-seed-out (Sections 5.6, 6.1; exploratory) | `results/recording_level_intervals.csv` | `08_recording_level.py` |
| Sensitivity to the rated segment, 2023 set (Section 6.1) | `results/window_sensitivity_2023.csv`, scores in `results/runs/real_blind2023_sens/` | `code/experiment/real_eval_sens.py` (`17_sens2023.bat`), then `09_window_sensitivity.py` |

All intervals are 95 % percentile intervals from 10,000 resamples of the trained seeds (random seed 20261209), as
pre-registered in `docs/PLAN.md`. The 2022 set was analysed twice: first in the full study (`full_study/`, with the
pre-registered F1/F2 test), later with the Part 4 code (`part4_2022/`) so that both blind sets are reported by the same
code. The two give identical point estimates; their interval ends differ by up to 0.005 because the random draws come
in a different order. The paper's 2022 intervals are those in `part4_2022/`.

Each analysis script names the cells of the working notebook it came from (the notebook itself is not included).
Apart from the paths, four small edits were made: `01` reads folder names with pathlib so that it also runs on
Windows, `02` writes its report as UTF-8, `04` also writes to CSV what its cells printed, and `07` sets the figure style
directly instead of through a plotting helper. `code/experiment/part4_analyze.py`, the analysis code fixed before the
2023 scores existed, is unchanged.

## Running the experiments from scratch

The experiment ran on a Windows PC with a GTX 1070 (8 GB), Python 3.12.10, torch 2.7.1+cu118, numpy 2.5.4, scipy
1.18.1, pandas 3.1.0, soundfile 0.14.0 and pyroomacoustics 0.10.1 (`logs/2_check.txt`). Folders are set in
`code/experiment/settings.bat`. Each batch file is resumable and logs to `logs/`.

| Step | Batch file | What it does | Writes to `results/runs/` |
|---|---|---|---|
| Setup | `run_pilot.bat` (or `00`–`03`) | download near-end speech, check environment, P0 linear-stage check (`p0_linear.json`), simulate the data (~9 GB), P1 pilot | `pilot/` |
| Stage A | `04_stageA.bat` | 8 input sets on NLMS, 3 seeds | `stageA/` |
| Stage B | `06_stageB_after_A.bat` | E, E+X, E+D̂ and best of A on NSLMS, Kalman, wRLS, 2 seeds | `stageB/` |
| Follow-ups | `07_followups.bat` (+ `07a`) | seeds 2–3; Kalman with ideal double-talk freeze | `followup/` |
| Real check | `08_real_check.bat` | AECMOS on 300 real recordings, every model | `real/` |
| Method pilot | `10_method_pilot.bat` | phase-aware dual-reference variants | `method/` |
| A2 pilot | `11_a2_pilot.bat` | A2 with beta 1, 4, 10 on Kalman and NLMS | `method/` |
| beta = 4 confirmation | `12_b4_confirm.bat` | A2 beta 4, new seeds 2–5, on 300 held-out recordings | `method/`, `real_confirm/` |
| Full study | `13_full_study.bat`, `14_blind_after_full.bat`, `15_confirm_a2.bat` | 38 new models; ICASSP 2022 blind set; held-out recordings | `full/`, `real_blind2022/`, `real_confirm/` |
| Confirmation | `16_confirm2023.bat` | 70 fixed models on the ICASSP 2023 blind set | `real_blind2023/` |
| Segment sensitivity | `17_sens2023.bat` | the same 70 models rescored with other rated segments (double talk: final third; near-end single talk: whole clip) | `real_blind2023_sens/` |

Needed and not included: a clone of the AEC Challenge repository in `C:\data\AEC-Challenge`, which holds the AECMOS v4
model `Run_1663915512_Stage_0.onnx` and from which `fetch_speech.py`, `select_real_confirm.py` and `fetch_blind.py`
download the speech, the real recordings and the blind test sets; the pyroomacoustics 0.10.1 wheel, which
`settings.bat` unpacks into `vendor\`; and `pesq_score.dll`, built from the C code of the `pesq` Python package (its
licence is in `code/experiment/PESQ_LICENSE.txt`).

### Names in the result files

- Model folders and files: `<stage>_<inputs>[-<variant>]_s<seed>`. Stage: `nlms`, `nslms`, `kalman`, `wrls`,
  `kalmandtd` (Kalman with ideal double-talk freeze). Inputs: E (linear-stage output), X (far-end), D (echo estimate
  D̂), Y (microphone).
- **A2 is `EXD-padr_nogate-a2b4`**: E, X and D̂ with coherence and cross-phase features (`padr_nogate`), asymmetric
  loss with beta = 4 and training perturbations (`a2b4`). Baselines: `EX` (RES E+X), `ED` (RES E+D̂).
- Ablations: `a2b4noaug` (no perturbations), `a2b1` (beta = 1), `EX-res-a2b4` and `EXD-res-a2b4` (the A2 recipe on
  magnitude-input networks). Earlier variants: `padr` (with gate), `res_wide` (capacity-matched), `a2b10`.
- Real-recording CSVs: `guid`, `scen` (`st` far-end single talk, `dt` double talk, `nst` near-end single talk),
  `echo_mos`, `deg_mos` (AECMOS v4). `unprocessed.csv` is the microphone, and `linear_<stage>.csv` is the linear stage
  alone.
- `eval.csv`: one row per simulated clip and split. `pesq_dt` is wideband PESQ on the double-talk segment; the paper
  uses the `test` split with `noise == none`, 540 clips. Other columns hold ERLE, SI-SDR, DSML and RESL.

## Not included

- **Model weights**: 134 `best.pt` files, about 560 MB in total, on the PC at
  `C:\data\res_study_runs\<experiment>\<model>\best.pt`. Each sits beside the `config.json` that is in this package.
- Simulated audio (`C:\data\res_study_data`, about 9 GB), the AEC Challenge data and the third-party binaries listed
  above.
- `DONE` marker files.