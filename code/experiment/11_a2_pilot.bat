@echo off
REM A2 pilot (PLAN part 2, v2.1): PADR without gate + augmentation (level, echo-estimate errors), with the asymmetric
REM loss beta = 1, 4, 10, on Kalman and NLMS, seeds 0-1 (12 runs). Then synthetic and real-recording evaluation.
REM About 4.5-5 hours, resumable. Progress: logs\status_a2.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo A2 pilot started %date% %time% >> logs\status_a2.txt
for %%S in (0 1) do (
  for %%A in (kalman nlms) do (
    for %%B in (1 4 10) do (
      %PY% -u train.py --data %DATA% --alg %%A --inputs "E,X,D" --arch padr_nogate --beta %%B --aug 1 --seed %%S --out %RUNS%\method >> logs\a2_train.txt 2>&1
      echo train seed %%S %%A beta %%B exit !ERRORLEVEL! !date! !time! >> logs\status_a2.txt
    )
  )
)
%PY% -u evaluate.py --data %DATA% --runs %RUNS%\method\* --workers %WORKERS% >> logs\a2_eval.txt 2>&1
%PY% -u analyze.py --runs %RUNS%\stageA %RUNS%\stageB %RUNS%\followup %RUNS%\method --out %RUNS%\method\analysis.md >> logs\a2_eval.txt 2>&1
echo synthetic evaluation done %date% %time% >> logs\status_a2.txt
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% >> logs\a2_real.txt 2>&1
%PY% -u real_analyze.py --runs %RUNS% --out %RUNS%\real\real_analysis.md >> logs\a2_real.txt 2>&1
echo A2 pilot ALL DONE %date% %time% >> logs\status_a2.txt
echo.
echo A2 pilot finished.
pause
