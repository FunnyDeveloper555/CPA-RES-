@echo off
REM Stage B (PLAN §4): NSLMS, Kalman, wRLS x (E, E+X, E+D, best of A) x 2 seeds = 24 runs, about 7 hours.
REM Waits until Stage A has finished, picks "best of A" by mean DT PESQ (pick_best.py), then trains and evaluates.
REM Resumable: finished runs are skipped. Progress: logs\status_stageB.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo stageB waiting for stage A %date% %time% >> logs\status_stageB.txt
:wait
findstr /C:"stageA ALL DONE" logs\status_stageA.txt > nul 2>&1
if errorlevel 1 (
  timeout /t 120 /nobreak > nul
  goto wait
)
%PY% -u pick_best.py --runs %RUNS%\stageA --out logs\best_of_A.txt >> logs\status_stageB.txt 2>&1
set BEST=E,D
for /f "usebackq delims=" %%B in ("logs\best_of_A.txt") do set BEST=%%B
echo stageB started, best of A = !BEST!, %date% %time% >> logs\status_stageB.txt
for %%S in (0 1) do (
  for %%A in (nslms kalman wrls) do (
    for %%I in ("E" "E,X" "E,D" "!BEST!") do (
      %PY% -u train.py --data %DATA% --alg %%A --inputs "%%~I" --seed %%S --out %RUNS%\stageB >> logs\stageB_train.txt 2>&1
      echo train seed %%S %%A %%~I exit !ERRORLEVEL! !date! !time! >> logs\status_stageB.txt
    )
  )
  %PY% -u evaluate.py --data %DATA% --runs %RUNS%\stageB\* --workers %WORKERS% >> logs\stageB_eval.txt 2>&1
  %PY% -u analyze.py --runs %RUNS%\stageA %RUNS%\stageB --out %RUNS%\stageB\analysis.md >> logs\stageB_eval.txt 2>&1
  echo seed %%S evaluated !date! !time! >> logs\status_stageB.txt
)
echo stageB ALL DONE %date% %time% >> logs\status_stageB.txt
echo.
echo Stage B finished.
pause
