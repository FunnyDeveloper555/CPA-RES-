@echo off
REM Blind test set scoring for the full study (PLAN v3.1). Waits until 13_full_study.bat has finished,
REM then checks the downloaded ICASSP 2022 blind test set (48 kHz, resampled to 16 kHz in real_eval.py)
REM and scores every Kalman, NSLMS and wRLS model on it with AECMOS v4. Progress: logs\status_full.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo blind scoring waiting for the full study %date% %time% >> logs\status_full.txt
:wait
findstr /c:"full study ALL DONE" logs\status_full.txt >nul 2>&1
if not errorlevel 1 goto go
timeout /t 300 /nobreak >nul
goto wait
:go
%PY% -u fetch_blind.py --root %AECROOT% >> logs\full_fetch.txt 2>&1
set FETCH=!ERRORLEVEL!
echo blind test set check exit !FETCH! !date! !time! >> logs\status_full.txt
if not "!FETCH!"=="0" goto finish
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% --set blind2022 --tag blind2022 --algs "kalman,nslms,wrls" --include "(kalman|nslms|wrls)_(E|EX|ED|EXD)(-.+)?_s[0-9]+" >> logs\full_blind.txt 2>&1
echo blind test set scoring exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
:finish
echo blind scoring ALL DONE %date% %time% >> logs\status_full.txt
echo.
echo Blind test set scoring finished.
pause
