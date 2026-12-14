@echo off
REM Exploratory sensitivity check of the AECMOS windows on the ICASSP 2023 blind set (2026-12-10): double talk scored on
REM the final third, near-end single talk on the whole clip in 20-s pieces. 70 fixed models, no retraining. Resumable.
REM Progress: logs\status_s23.txt and logs\s23_score.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo sensitivity 2023 started %date% %time% >> logs\status_s23.txt
%PY% -u real_eval_sens.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% --include "((kalman|nslms|wrls)_(EX|ED|EXD-padr_nogate-a2b4)|kalman_(EXD-padr_nogate-a2b4noaug|EXD-padr_nogate-a2b1|EX-res-a2b4|EXD-res-a2b4))_s[0-9]+" >> logs\s23_score.txt 2>&1
echo sensitivity 2023 scoring exit !ERRORLEVEL! !date! !time! >> logs\status_s23.txt
echo sensitivity 2023 ALL DONE %date% %time% >> logs\status_s23.txt
echo.
echo Sensitivity scoring finished.
pause
