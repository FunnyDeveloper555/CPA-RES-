@echo off
REM Follow-ups after Stage B (exploratory, PLAN amendment v1.5), about 5-6 hours, resumable:
REM  1) seeds 2-3 of E+X and E+D on NSLMS, Kalman, wRLS (12 runs)
REM  2) Kalman with the same ideal double-talk freeze as NLMS ("kalmandtd"): linear outputs for all clips
REM     (CPU, in a second window, in parallel with 1), then E+X and E+D x seeds 0-1 (4 runs)
REM Progress: logs\status_followup.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo followup started %date% %time% >> logs\status_followup.txt
if not exist %DATA%\kalmandtd_DONE start "kalmandtd data (closes itself)" /min cmd /c 07a_kalmandtd_data.bat
for %%S in (2 3) do (
  for %%A in (nslms kalman wrls) do (
    for %%I in ("E,X" "E,D") do (
      %PY% -u train.py --data %DATA% --alg %%A --inputs "%%~I" --seed %%S --out %RUNS%\followup >> logs\followup_train.txt 2>&1
      echo train seed %%S %%A %%~I exit !ERRORLEVEL! !date! !time! >> logs\status_followup.txt
    )
  )
)
:waitdata
if exist %DATA%\kalmandtd_FAILED goto nodata
if not exist %DATA%\kalmandtd_DONE (
  timeout /t 120 /nobreak > nul
  goto waitdata
)
echo kalmandtd data done %date% %time% >> logs\status_followup.txt
for %%S in (0 1) do (
  for %%I in ("E,X" "E,D") do (
    %PY% -u train.py --data %DATA% --alg kalmandtd --inputs "%%~I" --seed %%S --out %RUNS%\followup >> logs\followup_train.txt 2>&1
    echo train seed %%S kalmandtd %%~I exit !ERRORLEVEL! !date! !time! >> logs\status_followup.txt
  )
)
goto evaluate
:nodata
echo kalmandtd data FAILED, see logs\followup_addalg.txt %date% %time% >> logs\status_followup.txt
:evaluate
%PY% -u evaluate.py --data %DATA% --runs %RUNS%\followup\* --workers %WORKERS% >> logs\followup_eval.txt 2>&1
%PY% -u analyze.py --runs %RUNS%\stageA %RUNS%\stageB %RUNS%\followup --out %RUNS%\followup\analysis.md >> logs\followup_eval.txt 2>&1
echo followup ALL DONE %date% %time% >> logs\status_followup.txt
echo.
echo Follow-ups finished.
pause
