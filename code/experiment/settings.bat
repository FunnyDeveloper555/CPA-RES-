@echo off
REM ---- edit these lines if your folders differ ----
REM AEC Challenge clone (its clean near-end speech is downloaded with Git LFS by fetch_speech.py)
set AECROOT=C:\data\AEC-Challenge
REM Clean speech folder(s): the AEC Challenge near-end speech (speaker ids come from its meta.csv) or LibriSpeech
set SPEECH=C:\data\AEC-Challenge\datasets\synthetic\nearend_speech
REM Where simulated data (~9 GB) and trained runs go
set DATA=C:\data\res_study_data
set RUNS=C:\data\res_study_runs
REM Python: the same interpreter as the earlier experiments (torch with CUDA); falls back to "python" on PATH
set PY=python
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
set WORKERS=6
REM unpack the bundled pyroomacoustics wheel once (no pip install needed)
if not exist "%~dp0vendor\pyroomacoustics\__init__.py" %PY% -m zipfile -e "%~dp0pyroomacoustics-0.10.1-cp312-cp312-win_amd64.whl" "%~dp0vendor"
REM code folder + bundled pyroomacoustics wheel (no pip install needed)
set PYTHONPATH=%~dp0;%~dp0vendor
REM one BLAS thread per worker process (the workers already use all cores)
set PYTHONIOENCODING=utf-8
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
