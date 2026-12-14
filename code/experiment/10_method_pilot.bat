@echo off
REM Method pilot (PLAN part 2): PADR = phase-aware dual-reference RES vs baselines, Kalman and NLMS, seeds 0-1.
REM Runs: padr, padr_nogate, res_wide (capacity-matched) with E,X,D on both stages; plain res E,X,D on Kalman.
REM Then synthetic evaluation, analysis, real-recording AECMOS for the new runs. About 5-6 hours, resumable.
REM Progress: logs\status_method.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo method pilot started %date% %time% >> logs\status_method.txt
for %%S in (0 1) do (
  for %%A in (kalman nlms) do (
    for %%R in (padr padr_nogate res_wide) do (
      %PY% -u train.py --data %DATA% --alg %%A --inputs "E,X,D" --arch %%R --seed %%S --out %RUNS%\method >> logs\method_train.txt 2>&1
      echo train seed %%S %%A %%R exit !ERRORLEVEL! !date! !time! >> logs\status_method.txt
    )
  )
  %PY% -u train.py --data %DATA% --alg kalman --inputs "E,X,D" --arch res --seed %%S --out %RUNS%\method >> logs\method_train.txt 2>&1
  echo train seed %%S kalman res exit !ERRORLEVEL! !date! !time! >> logs\status_method.txt
)
%PY% -u evaluate.py --data %DATA% --runs %RUNS%\method\* --workers %WORKERS% >> logs\method_eval.txt 2>&1
%PY% -u analyze.py --runs %RUNS%\stageA %RUNS%\stageB %RUNS%\followup %RUNS%\method --out %RUNS%\method\analysis.md >> logs\method_eval.txt 2>&1
echo synthetic evaluation done %date% %time% >> logs\status_method.txt
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% >> logs\method_real.txt 2>&1
%PY% -u real_analyze.py --runs %RUNS% --out %RUNS%\real\real_analysis.md >> logs\method_real.txt 2>&1
echo method pilot ALL DONE %date% %time% >> logs\status_method.txt
echo.
echo Method pilot finished.
pause
