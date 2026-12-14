@echo off
REM Stage A: 8 input sets x NLMS x 3 seeds (resumable; finished runs are skipped). About 18-24 hours.
REM Each seed is evaluated and analysed as soon as its 8 runs are trained, so partial results appear early.
REM Progress: logs\status_stageA.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo stageA started %date% %time% >> logs\status_stageA.txt
for %%S in (0 1 2) do (
  for %%I in ("E" "E,X" "E,D" "E,Y" "E,X,D" "E,X,Y" "E,D,Y" "E,X,D,Y") do (
    %PY% -u train.py --data %DATA% --alg nlms --inputs "%%~I" --seed %%S --out %RUNS%\stageA >> logs\stageA_train.txt 2>&1
    echo train seed %%S %%~I exit !ERRORLEVEL! !date! !time! >> logs\status_stageA.txt
  )
  %PY% -u evaluate.py --data %DATA% --runs %RUNS%\stageA\* --workers %WORKERS% >> logs\stageA_eval.txt 2>&1
  %PY% -u analyze.py --runs %RUNS%\stageA --out %RUNS%\stageA\analysis.md >> logs\stageA_eval.txt 2>&1
  echo seed %%S evaluated !date! !time! >> logs\status_stageA.txt
)
echo stageA ALL DONE %date% %time% >> logs\status_stageA.txt
echo.
echo Stage A finished.
pause
