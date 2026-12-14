@echo off
cd /d %~dp0
call settings.bat
REM P1 pilot: E+X vs E+D on NLMS, 1 seed, 1000 clips, 10 epochs (about 1-2 hours)
for %%I in ("E,X" "E,D") do %PY% train.py --data %DATA% --alg nlms --inputs "%%~I" --seed 0 --n_train 1000 --epochs 10 --out %RUNS%\pilot
%PY% evaluate.py --data %DATA% --runs %RUNS%\pilot\* --splits test,delay --workers %WORKERS%
%PY% analyze.py --runs %RUNS%\pilot --out %RUNS%\pilot\analysis.md
echo Finished
pause
