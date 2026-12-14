# Idea 1 — What Should a Neural Residual Echo Suppressor See?
Pre-registered experiment plan · v1.5 · 2026-12-03 · Part 2 (method) v2.2 · Part 3 (full study) v3.1 · 2026-12-08 · Part 4 (confirmation on the ICASSP 2023 blind set) v4.0 · 2026-12-09 (amendments in §10, all made before any RES training)

## 1. Question
Which signals should a neural residual echo suppressor (RES) receive after a linear AEC, and why do published studies disagree?

The 52-paper set contradicts itself:
- Far-end reference X helps most: [20]/[38] (E+X ERLE 19.3 dB vs E+Ŷ 16.5 dB), [51] (UCME-3R > UCME-3M).
- Echo estimate D̂ beats X: [26] (higher ERLE with D̂), [40] (linear echo better than the reference).
- [41] removes the reference from part of its network; [48] compares auxiliary signals.
None of them asks under which conditions each answer holds.

Signals: E = AEC output (always given), X = time-aligned far-end, D̂ = linear echo estimate, Y = microphone.

## 2. Mechanisms and hypotheses (fixed before any run)
- D̂ is X already passed through the linear echo path. It hands the RES the room's linear response, but carries no nonlinear echo and inherits every AEC error.
- X carries all the information, including what the nonlinearity did, but the RES must re-learn the echo path within its own receptive field.
- Y = E + D̂ exactly (linear STFT). With complex inputs Y adds no information; with magnitude inputs it only adds phase-relation information.

| ID | Hypothesis | Prediction |
|---|---|---|
| H1 | X is worth more when D̂ is wrong | Δ(E+X − E+D̂) > 0 under strong nonlinearity, before convergence, after an echo-path change, and with delay error |
| H2 | D̂ is worth more when the echo path is long | Δ(E+X − E+D̂) < 0 at T60 = 0.9 s with a converged filter and no nonlinearity |
| H3 | Y helps mainly with noise | gain of E+D̂+Y over E+D̂ appears in noisy strata, ~0 in noise-free strata |
| H4 | A better linear stage shrinks the gap | spread of DT PESQ across input sets is smaller for Kalman/wRLS than for NLMS |

## 3. Design
**Simulation (fully controlled, labelled factors), 16 kHz, 10-s clips**
- Speech: clean near-end / far-end utterances from the AEC Challenge synthetic set (or LibriSpeech); speakers disjoint across train/val/test.
- Echo path: pyroomacoustics image-method RIRs, random room/positions, loudspeaker–mic 5–30 cm.
- Factors:

| Factor | Train (sampled) | Test levels |
|---|---|---|
| Nonlinearity | none / mild / strong (uniform) | none; mild = clip 80 %; strong = clip 50 % + sigmoid (γ = 2, a = 4/0.5) |
| T60 | U[0.15, 1.0] s | 0.2, 0.5, 0.9 s |
| SER (double-talk) | U[−10, 10] dB | −10, 0, +10 dB |
| Echo-path change | 30 % of clips, at 4–7 s | with / without |
| Delay error (reference late) | 0 ms (70 %), U[0, 40] ms (30 %) | 0, 10, 30 ms (separate set) |
| Near-end noise | babble / coloured, SNR U[10, 40] dB, 50 % of clips | noisy / clean |

- Clip layout: far-end active throughout; near-end active in a 3–5 s window starting at 3–5 s → far-end single-talk (FE-ST) and double-talk (DT) in every clip; 10 % near-end-only clips (NE-ST).
- Convergence strata: 0–2 s (pre-convergence), 2 s → end (converged), 3 s after a path change.

**Linear stages (same structure, different adaptation rule)**
Oversampled STFT 512/128 (sqrt-Hann, 75 % overlap), convolutive transfer function with L = 16 taps per bin (~128 ms), oracle delay alignment plus the controlled delay error (see amendment §10).
1. NLMS (normalized, per bin)
2. NSLMS — normalized sign-error LMS [23]
3. Kalman — per-bin Kalman filter with full tap covariance and a-priori noise estimate [24][26]
4. wRLS — weighted RLS with super-Gaussian weight, β = 0.2 [52]

**RES (one backbone, fixed size for every input set)**
- Four input slots in fixed order (E, X, D̂, Y); each slot = normalized log-power, 161 bins; an absent signal is a zero slot, so every model has identical parameters.
- Linear 644→256 → LayerNorm/PReLU → 2-layer causal GRU (256) → Linear 256→161 → sigmoid magnitude mask on E (phase of E). ≈ 1.0 M parameters.
- Loss: MSE on power-law compressed magnitude (|·|^0.3) against clean near-end speech.
- Adam 1e-3, batch 16 × 4-s crops, ≤ 30 epochs, LR halving on plateau, early stop on validation loss.

**Input sets (8):** E · E+X · E+D̂ · E+Y · E+X+D̂ · E+X+Y · E+D̂+Y · E+X+D̂+Y

**Data volume:** 4,000 train / 400 val clips (11 h) per linear stage; test grid 3 NL × 3 T60 × 3 SER × 2 path-change × 20 clips = 1,080, plus 600 delay-error clips and 200 NE-ST clips. Real-recording check: AEC Challenge blind-test real clips, scored with AECMOS.

## 4. Runs and compute (GTX 1070, 8 GB)
| Stage | Runs | Purpose |
|---|---|---|
| P0 | – | Linear-stage sanity: ERLE curves, convergence speed |
| P1 pilot | 2 (E+X, E+D̂; NLMS; 1 seed; 1,000 clips) | Go/no-go |
| A | 8 input sets × NLMS × 3 seeds = 24 | H1–H3 |
| B | 3 other stages × 4 sets (E, E+X, E+D̂, best of A) × 2 seeds = 24 | H4 |
| C (conditional) | ≤ 6 | Learned input selector — only if the all-input model is significantly worse than the best subset in at least one stratum |
| D (optional) | ≤ 6 | Complex-input variant to test the Y-redundancy argument |
Estimated ≈ 30 min per run → A+B ≈ 24 GPU-hours (to be re-timed in P1).

## 5. Metrics and statistics
- FE-ST: ERLE (dB), from the mic-to-output power ratio, split into pre-/post-convergence.
- DT: PESQ (WB), SI-SDR, DSML and RESL [42].
- NE-ST: PESQ (speech preservation).
- Noisy clips: ΔSNR.
- Real clips: AECMOS (echo and other-degradation scores).
- Complexity: parameters, FLOPs, RTF (identical across input sets by design).
- Statistics: per-clip paired differences between input sets; 95 % bootstrap CI (10,000 resamples) per stratum; effects must have the same sign in every seed.

## 6. Success criteria (fixed now)
**C1 — sign flip (main claim).** For one primary metric (FE-ST ERLE or DT PESQ), Δ = (E+X) − (E+D̂) has a 95 % CI above 0 in at least one H1 stratum {strong NL, pre-convergence, post-path-change, delay error ≥ 10 ms} and below 0 in the H2 stratum {T60 = 0.9 s, converged, no NL}, with the same sign in all 3 seeds.
**C2 — Y.** E+D̂+Y over E+D̂: CI > 0 for ΔSNR on noisy strata, and |Δ| < 0.03 PESQ and < 0.5 dB ERLE on noise-free strata.
**C3 — linear stage.** The spread of DT PESQ across input sets is smaller for Kalman and wRLS than for NLMS (CI on the difference of spreads excludes 0).
**Real-data check.** The input set chosen by the derived rule loses to no fixed set on AECMOS (paired bootstrap).

| Outcome | Paper |
|---|---|
| C1 holds | Main paper: the right reference depends on AEC state, nonlinearity and path length, with a decision rule (target: EURASIP JASMP / Applied Sciences) |
| C1 fails, one input dominates everywhere | Paper: "X (or D̂) is the safer choice"; the literature conflict is explained by linear stage/metrics (C3) |
| All Δ below 0.03 PESQ and 0.5 dB in every stratum | Fall back to idea 3: reproducible benchmark using the same runs |

## 7. Go/no-go pilot (P0–P1, ~1 day)
- P0 passes if every linear stage reaches ≥ 15 dB steady-state ERLE on linear echo with T60 = 0.2 s, and Kalman/wRLS reach 10 dB ERLE faster than NLMS.
- P1 passes if Δ(E+X − E+D̂) differs by ≥ 0.05 PESQ or ≥ 1 dB ERLE between any two pre-specified strata.
- If P1 fails: widen ranges once (stronger nonlinearity, T60 up to 1.2 s, shorter filter L = 6), re-run P1, then decide.

## 8. Threats to validity
Synthetic training (mitigated by the real-clip AECMOS check); one backbone (optional short-context variant); dry near-end speech; oracle delay alignment plus controlled error, not a real delay estimator.

## 9. Paper outline (draft)
Working title: *What Should a Neural Residual Echo Suppressor See? Reconciling Reference-Signal Choices Across Linear Echo Cancellers.*
1 Introduction (conflicting findings [20][26][40][51]) · 2 Signal model and the information argument (D̂ = filtered X; Y = E + D̂) · 3 Experimental framework · 4 Results by factor · 5 Decision rule and real-recording validation · 6 Conclusion.

## 10. Amendment v1.1 (P0 smoke test, before any RES run)
- **Linear-stage resolution.** With 320/160 framing and L = 10, steady-state ERLE on linear echo stayed around 12–16 dB, failing the P0 criterion (≥ 15 dB) for some stages; cross-band leakage at 50 % overlap limits the convolutive-transfer-function model. Changed to 512/128 (75 % overlap) with L = 16 → 22–28 dB on synthetic speech, P0 passes. The RES still uses 320/160.
- **Kalman.** Diagonal covariance gave the lowest ERLE of the four; an a-posteriori noise estimate diverged on one clip. Changed to full per-bin tap covariance with an a-priori noise estimate.
- **Tuning.** Step sizes are tuned per stage on validation clips (score = far-end single-talk ERLE including the part after double-talk). Smoke-test values on synthetic speech: NLMS μ = 0.1, NSLMS μ = 0.03, Kalman A = 0.999, wRLS α = 0.995 (β = 0.2). P0 is re-run on real speech before data generation.
- **Implementation.** Code in `res_study/` (Windows runners `00`–`09`); smoke-tested end to end on CPU with synthetic speech.

### Amendment v1.2 (PC setup, before any RES run)
- **Speech source.** The AEC Challenge folders on the PC held Git-LFS placeholders, not audio. The study now uses the clean near-end speech of the AEC Challenge synthetic set (10,000 clips, 1,622 speakers, pulled with Git LFS). Train/val/test are split by speaker id from `meta.csv` (80/8/12 %, no speaker in two splits); far-end files flagged as noisy are never used. Factors, grid and RES are unchanged.
- **PESQ.** The `pesq` package has no Windows wheel; the same ludlows/PESQ C code is built as `pesq_score.dll` with identical input scaling (scores match the package to 4 decimals on test clips).
- **Runner.** `run_pilot.bat` runs fetch → checks → P0 → data → P1 unattended and stops if P0 fails.

### Amendment v1.3 (P0 on real speech failed, before any RES run)
P0 on the PC stopped the runner. Two causes, neither in the factors, grid or RES:
- **Silence in the speech clips.** The AEC Challenge near-end clips are 40–70 % digital zeros (padding around the talk spurts), so far-end signals had long silent stretches and the steady-state ERLE was undefined (−44 to −79 dB). Each utterance is now trimmed before level normalization: silent stretches longer than 150 ms are dropped (silent = more than 45 dB below the clip's loudest 20-ms frame); shorter pauses stay.
- **NLMS in double talk.** Plain NLMS diverged during double talk (segment ERLE down to −28 dB, i.e. echo amplified) and needed about 1.5 s to recover, which would turn the NLMS stage into a degenerate case. NLMS adaptation is now frozen while the near-end talker is active (ideal double-talk detector from the simulation labels, a standard idealization). NSLMS, Kalman and wRLS run without a detector; they are double-talk robust by design. Consequence: an echo-path change during double talk is tracked by NLMS only after double talk ends (falls in the post-path-change stratum, as with a real detector).
- **P0 measurement.** Steady-state ERLE = power ratio over the last 3 s (the mean of 0.25-s segment values is undefined in pauses). Time to 10 dB at 50-ms resolution, held for three active segments. The convergence rule reads "Kalman and wRLS not slower than NLMS" (was "faster", which ties at the measurement resolution). Tuning grids extended at the edges (NLMS μ = 0.5, wRLS α = 0.95).
- **Check on a 53-clip copy of the validation speech:** P0 passes. Steady-state ERLE NLMS 27.2, NSLMS 28.4, Kalman 23.5, wRLS 32.8 dB; time to 10 dB NLMS 0.29 s, Kalman 0.08 s, wRLS 0.13 s. Tuned: NLMS μ = 0.2, NSLMS μ = 0.03, Kalman A = 0.999, wRLS α = 0.98 (all interior to their grids).

### Amendment v1.4 (after the P1 pilot, before Stage A; analysis only)
- **Pilot (NLMS, 1 seed, 1,000 clips, 10 epochs).** E+D̂ beats E+X on DT PESQ in every stratum (overall −0.073 [−0.092, −0.054]; DSML −1.5 dB). The X penalty shrinks where D̂ is wrong: delay error 0 / 10 / 30 ms → −0.135 / −0.095 / −0.018; NL none / strong → −0.092 / −0.050; SER −10 dB → −0.005. No sign flip yet (C1 not met in the pilot).
- **P1 strata.** The pilot check left out the delay strata, which are pre-specified in H1; with them the DT-PESQ spread is 0.117 (threshold 0.05) → **P1 go** on PESQ alone. Without them it was 0.043.
- **ERLE cap.** Post-RES ERLE is unbounded when the output is nearly silent (75 % of pre-convergence clips > 60 dB in noise-free single talk), so a few near-zero outputs dominated stratum means. Each clip's ERLE is now capped at 60 dB in the analysis (raw values stay in eval.csv). PESQ, SI-SDR, DSML and RESL are unchanged.
- **Stage A runner** evaluates and analyses each seed as soon as its 8 runs finish.

### Amendment v1.5 (after Stage B; exploratory follow-ups, not pre-registered)
Stages A and B met none of C1–C3 (results in `docs/RESULTS_stageAB.md`). The preferred reference differed by linear stage (NLMS + ideal DTD → D̂; NSLMS → X; wRLS → X or tie; Kalman → seeds disagree), and the seed-to-seed swing of Δ(E+X − E+D̂) was up to ±0.07 PESQ. Two follow-ups, reported as exploratory:
- **More seeds:** seeds 2–3 of E+X and E+D̂ on NSLMS, Kalman and wRLS (2 → 4 seeds).
- **Detector confound:** NLMS is the only stage with the ideal double-talk freeze (v1.3), which keeps D̂ clean in double talk. "kalmandtd" = Kalman with the same freeze (filter and noise estimate held while the near-end window is active), run on the existing clips; E+X and E+D̂ × 2 seeds. If the D̂ preference appears with kalmandtd, the detector, not the adaptation rule, drives it.

---

# Part 2 — Method paper: phase-aware dual-reference RES (PADR), v2.0 · 2026-12-07
Motivation from Part 1: magnitude-only inputs cannot see the E↔D̂ phase relation (|Y| = |E + D̂| helped only through it), and on real recordings D̂ removes more echo while X keeps the near-end voice cleaner; stacking E+X+D̂ resolves neither.

**PADR.** Same trunk as the Part-1 RES (Linear → LayerNorm/PReLU → 2-layer GRU 256). Inputs: normalised log|E|, log|X|, log|D̂| plus, per bin and frame, causal short-time coherence E↔D̂ and E↔X (exponential smoothing α = 0.8, 32 frames) and the E↔D̂ cross-phase (cos, sin). Output: an X-based mask, a D̂-based mask and a per-bin gate g; mask = g·m_D + (1 − g)·m_X, applied to E. 1.20 M parameters (Part-1 RES: 1.00 M).

**Pilot (Kalman and NLMS, seeds 0–1, existing data and loss):** PADR; PADR without the gate (features only, 1.12 M); capacity-matched RES (hidden 284, 1.20 M) with E+X+D̂; plain RES E+X+D̂ on Kalman (NLMS already has it). Baselines from Part 1: E+D̂, E+X, E+X+D̂.

**Go criteria (fixed before the pilot):**
- G1 (synthetic): on both Kalman and NLMS, PADR − baseline in DT PESQ > +0.03 in every seed, for each baseline: RES E+D̂, RES E+X+D̂, capacity-matched RES E+X+D̂.
- G2 (real, AECMOS, Kalman): st echo MOS ≥ (RES E+D̂) − 0.05 and dt quality MOS ≥ (RES E+X) − 0.05, i.e. the trade-off is resolved.
- Go = G1 and G2 → full study (4 linear stages × 4 seeds, ablations). If only the gate-less model passes, keep the simpler model. No-go → option B (linear-stage-aware conditioning).

### Amendment v2.1 — A2 (after the PADR pilot, before any A2 run)
PADR pilot: G1 met (synthetic, +0.04 to +0.11 DT PESQ over every baseline incl. the capacity-matched one, every seed), G2 not met (real Kalman double-talk quality 3.18 vs 3.51 for E+X; every model that sees D̂ over-suppresses the near-end in real double talk). The gate added nothing → dropped.
**A2** = PADR without the gate (1.12 M) plus (i) an asymmetric loss: squared error of compressed magnitudes weighted β where the estimate is below the clean near-end (over-suppression), 1 elsewhere; (ii) training augmentation: joint level change U[−25, +5] dB on all signals, and an echo-estimate error (gain U[−4, 4] dB, delay 0–5 ms) on D̂ only. β ∈ {1, 4, 10}, Kalman and NLMS, seeds 0–1.
**Real-recording split (fixed now):** GUIDs with md5(guid) mod 3 = 0 form the dev set (about 100), the rest the test set (about 200). β is chosen per linear stage on dev only: highest double-talk quality MOS (Kalman) or near-end single-talk quality MOS (NLMS), subject to far-end single-talk echo MOS ≥ RES E+D̂ − 0.05 on dev.
**Go criteria for A2 (on the test GUIDs and synthetic test):** G1 as before (A2 − each baseline > +0.03 DT PESQ in every seed, both stages); G2 on test GUIDs, Kalman: st echo MOS ≥ RES E+D̂ − 0.05 and dt quality MOS ≥ RES E+X − 0.05.

### Amendment v2.2 — β = 4 confirmation (after the A2 pilot, before any v2.2 run)
A2 pilot: no-go as pre-registered (G1 not met for any β; β = 1 chosen on dev; G2 not met). Exploratory finding: β = 4 beat RES E+X in both far-end single-talk echo MOS and double-talk quality MOS on the dev and on the test GUIDs. This amendment tests that one finding on new data; it is a confirmation of a fixed model, not a new search.
- **Model (fixed):** A2 with β = 4 (PADR without gate, asymmetric loss β = 4, augmentation as in v2.1), Kalman linear stage, same training data and settings, **new seeds 2, 3, 4, 5**.
- **Baselines:** the existing RES E+X and RES E+D̂ on Kalman, seeds 0–3 (no retraining).
- **Held-out real set:** AEC Challenge `datasets/real` GUIDs eligible under the rule of the original selection (all seven files: far-end single talk with and without movement, near-end single talk, double talk; 2,894 GUIDs), excluding the 300 GUIDs used so far, sorted by md5(guid); the first 300 whose five files used here (double-talk mic and loopback, far-end single-talk mic and loopback, near-end single-talk mic) download and read as 16 kHz audio (`select_real_confirm.py`). Same alignment, Kalman stage and AECMOS v4 as before.
- **Primary criterion:** on the held-out set, each of the 4 new A2 seeds has a higher mean than the RES E+X mean over seeds 0–3 in **both** st echo MOS and dt quality MOS. Pass = all 8 comparisons hold.
- **Reported, not part of pass/fail:** differences to RES E+X and RES E+D̂ with seed-level standard errors; dt echo and nst quality; synthetic DT PESQ of the new seeds; the pilot seeds 0–1 on the held-out set.
- **Consequence:** pass → the method paper's central claim becomes "A2 dominates RES E+X on real recordings", and the next step is the full study (more linear stages and seeds). Fail → report as a negative result and move to option B.

---

# Part 3 — Full study, v3.0 · 2026-12-08 (fixed before any v3.0 run)
β = 4 confirmation (v2.2) passed 8/8 on 300 held-out recordings, but the gain over RES E+X was small (+0.05 echo, +0.06 double-talk quality MOS; seed-level p ≈ 0.07–0.10). Part 3 tests the claim on the official ICASSP 2022 blind test set, on three linear stages, with ablations.

**Real test set (primary, never used before):** AEC Challenge ICASSP 2022 blind test set (16 kHz): 300 double-talk clips (185 with talker movement), 300 far-end single-talk clips (with and without movement), 200 near-end single-talk clips. Movement clips count in their scenario. As the AECMOS readme requires for this set, AECMOS v4 scores the last half of far-end single-talk clips, the last (length − 15)/2 s of double-talk clips and the whole near-end clip; linear stages and suppressors run on the whole clip. Alignment and linear stages as before. Every file must download and read as 16 kHz audio.
**Linear stages:** Kalman, NSLMS, wRLS. NLMS is left out of the real-recording comparison (its ideal double-talk detector needs labels).
**Models (6 seeds each, s0–s5, unchanged data and training settings):** RES E+X, RES E+D̂, A2 β = 4 on all three stages; β stays at 4 everywhere (no re-tuning). New runs: E+X and E+D̂ seeds 4–5 on the three stages (12), A2 β = 4 seeds 0–5 on NSLMS and wRLS (12).
**Ablations (Kalman, seeds 0–3):** A2 without augmentation (β = 4, no augmentation); A2 without the asymmetric loss (β = 1 with augmentation, seeds 2–3 new); loss + augmentation on plain RES E+X; loss + augmentation on plain RES E+X+D̂. 14 new runs. Total new runs: 38.
**Statistics:** per model and stage, the seed mean of the clip-mean AECMOS; 95 % intervals by resampling seeds within each model and stage (10,000 resamples).
**F1 (main claim):** on the blind set, A2 − RES E+X in double-talk quality MOS, averaged over the three stages, has a 95 % interval above 0; the same difference in far-end single-talk echo MOS has a lower bound above −0.05.
**F2 (generality):** the double-talk quality difference A2 − RES E+X is above 0 on all three stages, with the 95 % interval above 0 on at least two.
**Ablation rule (Kalman, blind set):** a component is claimed to contribute only if removing it lowers double-talk quality MOS with a 95 % interval excluding 0 and changes far-end single-talk echo MOS by no more than 0.05. If loss + augmentation on a plain RES matches A2, the claim is the training recipe, not the PADR inputs.
**Reported without thresholds:** A2 − RES E+D̂ (trade-off), double-talk echo, near-end quality, the 300 held-out recordings for NSLMS and wRLS, synthetic double-talk PESQ.
**Outcome:** F1 and F2 met → method paper on the A2 recipe with the ablation result deciding what is claimed. F1 met, F2 not → claim limited to the stages where it holds. F1 not met → benchmark paper on the official set, reporting the negative result.

### Amendment v3.1 (2026-12-08, after the blind-set download, before any blind-set scoring)
The ICASSP 2022 blind test set files are 48 kHz (checked on downloaded files), not 16 kHz as v3.0 assumed, so the v3.0 download check rejected all 1,600 files and the runner skipped blind scoring. Change: the files are resampled to 16 kHz (polyphase, scipy resample_poly 1:3) when read, before alignment; everything else (rated segments, linear stages, models, AECMOS v4 16-kHz model, criteria F1/F2 and the ablation rule) is unchanged. Blind scoring runs after the rest of the full study (`14_blind_after_full.bat`).

**Result of Part 3 (2026-12-09):** F1 and F2 not met (A2 − RES E+X double-talk quality, mean of 3 stages, +0.042 [−0.005, +0.090]). Pre-registered outcome: benchmark paper. Note: `13_full_study.bat`'s run filter left the A2 runs on NSLMS/wRLS out of the held-out scoring; `15_confirm_a2.bat` scored them before any analysis (reported only).

---

# Part 4 — Confirmation of the echo claim on the ICASSP 2023 blind test set, v4.0 · 2026-12-09 (fixed before any download or scoring of this set)
**Why.** Part 3's pre-registered claim failed. The same data showed, outside the pre-registered criteria, that A2 removed much more echo than RES E+X (far-end single-talk echo MOS +0.387 [+0.328, +0.445], mean of 3 stages) with no measurable loss of near-end quality (double talk +0.042 [−0.005, +0.090], near-end single talk −0.007 [−0.022, +0.010]). Part 4 tests this post-hoc claim on data never used: **"A2 removes more echo than RES E+X with no loss of near-end quality."**
**Data.** AEC Challenge ICASSP 2023 blind test set (`datasets/blind_test_set_icassp2023`): 300 double-talk clips (117 with talker movement), 300 far-end single-talk clips (76 with movement), 200 near-end single-talk clips, 533 recording IDs. None is shared with the 2022 blind set or with the 600 real recordings used before (checked on file names before any download). Enrollment files are not used. Every mic and loopback file must download and read (else no scoring); files are resampled to 16 kHz as in v3.1. Rated segments: the ICASSP 2022 rule (last half of far-end single talk, last (length − 15)/2 s of double talk, whole near-end clip), because the 2023 set has the same design and the AECMOS readme gives no separate rule for it.
**Models (fixed, no retraining, no tuning):** RES E+X, RES E+D̂ and A2 (β = 4), seeds 0–5, on Kalman, NSLMS and wRLS: the 54 models of Part 3. The four Kalman ablations of Part 3 (seeds 0–3) are scored and reported only.
**Statistics (as v3.0):** per model and stage, the seed mean of clip-mean AECMOS v4; 95 % percentile intervals from 10,000 resamples of seeds within each model × stage, the two models of a difference resampled independently, differences averaged over the three stages within each resample; random seed 20261209.
**Criteria — all three must hold (A2 − RES E+X, mean of the three stages):**
- **E1 (echo):** far-end single-talk echo MOS, 95 % interval lower bound above 0.
- **Q1 (double-talk quality, non-inferiority):** double-talk quality (deg) MOS, lower bound above −0.05.
- **Q2 (near-end single-talk quality, non-inferiority):** near-end single-talk quality MOS, lower bound above −0.05.
The −0.05 margin is the one used in the v2.0/v2.1 go criteria.
**Reported without thresholds:** per-stage differences, double-talk echo, A2 − RES E+D̂, the Kalman ablations, model means, clip lengths.
**Outcome:** E1, Q1 and Q2 met → method paper: "A2 removes more echo than an X-reference RES with no loss of near-end quality, on two official blind test sets", with Part 3's failed double-talk-quality claim (F1/F2) reported as such. Any of them not met → benchmark paper on the 2022 blind set, as Part 3 prescribes, with this test reported.
**Runner:** `16_confirm2023.bat` (download, linear stages, scoring of the 70 models). The analysis reuses Part 3's code with the set and the three criteria above.
