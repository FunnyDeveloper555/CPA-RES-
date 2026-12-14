@echo off
cd /d %~dp0
call settings.bat
REM Stage B: other linear stages x (E, E+X, E+D) x 2 seeds (the 4th set is added after Stage A)
for %%S in (0 1) do (
  for %%A in (nslms kalman wrls) do (
    for %%I in ("E" "E,X" "E,D") do (
      %PY% train.py --data %DATA% --alg %%A --inputs "%%~I" --seed %%S --out %RUNS%\stageB
    )
  )
)
%PY% evaluate.py --data %DATA% --runs %RUNS%\stageB\* --workers %WORKERS%
%PY% analyze.py --runs %RUNS%\stageA %RUNS%\stageB --out %RUNS%\stageB\analysis.md
echo Finished
pause
