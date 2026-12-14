@echo off
REM Confirmation on the ICASSP 2023 blind test set (PLAN v4.0, Part 4), fixed before any scoring.
REM Fixed models, no retraining: RES E+X, RES E+D and A2 (beta 4), seeds 0-5, on Kalman, NSLMS and wRLS,
REM plus the four Kalman ablations (reported only). About 5-6 hours, resumable. Progress: logs\status_c23.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo confirmation 2023 started %date% %time% >> logs\status_c23.txt
%PY% -u fetch_blind.py --root %AECROOT% --set 2023 >> logs\c23_fetch.txt 2>&1
set FETCH=!ERRORLEVEL!
echo blind 2023 download exit !FETCH! !date! !time! >> logs\status_c23.txt
if not "!FETCH!"=="0" goto finish
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% --set blind2023 --tag blind2023 --algs "kalman,nslms,wrls" --include "((kalman|nslms|wrls)_(EX|ED|EXD-padr_nogate-a2b4)|kalman_(EXD-padr_nogate-a2b4noaug|EXD-padr_nogate-a2b1|EX-res-a2b4|EXD-res-a2b4))_s[0-9]+" >> logs\c23_score.txt 2>&1
echo blind 2023 scoring exit !ERRORLEVEL! !date! !time! >> logs\status_c23.txt
:finish
echo confirmation 2023 ALL DONE %date% %time% >> logs\status_c23.txt
echo.
echo Confirmation scoring finished.
pause
