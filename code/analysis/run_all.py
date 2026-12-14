"""Rebuild every result file, table and figure of the paper from the per-clip scores in results/runs.

    python run_all.py            (Python 3.9 or later with numpy, pandas, scipy and matplotlib)

The scripts run in this order because later ones read what earlier ones wrote. About one minute in total.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = [
    "01_synthetic_pesq.py",          # results/full_study/synthetic_dt_pesq_*.csv
    "02_full_study_2022.py",         # results/full_study/ (2022 blind set, held-out 300, F1/F2, report)
    "03_blind_tests_part4.py",       # results/part4_2023/ (pre-registered confirmation) and results/part4_2022/
    "04_secondary_intervals.py",     # results/secondary/ (Table 6)
    "05a_development_a2_pilot.py",   # results/development/ (A2 pilot gates)
    "05b_development_b4_confirm.py", # results/development/ (beta = 4 confirmation)
    "06_paper_tables.py",            # results/tables/ (Tables 1-6)
    "07_figures.py",                 # figures/ and results/figure_data/
    "08_recording_level.py",         # results/recording_level_intervals.csv (exploratory check)
    "09_window_sensitivity.py",      # results/window_sensitivity_2023.csv (rated-segment sensitivity)
]
ENV = dict(os.environ, PYTHONUTF8="1")   # UTF-8 file and console text on Windows too (labels contain β, D̂, −)
for s in SCRIPTS:
    print(f"==> {s}", flush=True)
    done = subprocess.run([sys.executable, os.path.join(HERE, s)], stdout=subprocess.DEVNULL, env=ENV)
    if done.returncode:
        sys.exit(f"{s} failed with exit code {done.returncode}")
print("all done")
