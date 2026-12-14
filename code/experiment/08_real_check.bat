@echo off
REM Real-recording check (PLAN 5-6): official AECMOS v4 on 300 AEC Challenge real recordings (st, dt, nst),
REM every trained RES run plus the unprocessed and AEC-only baselines. About 1-1.5 hours, resumable.
REM Progress: logs\status_real.txt
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo real check started %date% %time% >> logs\status_real.txt
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% > logs\real_eval.txt 2>&1
echo real_eval exit %ERRORLEVEL% %date% %time% >> logs\status_real.txt
%PY% -u real_analyze.py --runs %RUNS% --out %RUNS%\real\real_analysis.md > logs\real_analyze.txt 2>&1
echo real check ALL DONE %date% %time% >> logs\status_real.txt
echo.
echo Real-recording check finished.
pause
