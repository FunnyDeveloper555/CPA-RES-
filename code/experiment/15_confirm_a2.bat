@echo off
REM Held-out recordings (300 GUIDs, real_confirm) for A2 beta 4 on NSLMS and wRLS, seeds 0-5.
REM 13_full_study.bat scored only RES E, E+X and E+D on this set: its run filter left out the A2 runs.
REM Waits until the blind test set scoring (14_blind_after_full.bat) has finished, so the two jobs do not share the PC.
REM Progress: logs\status_full.txt and logs\full_confirm_a2.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo held-out A2 scoring waiting for the blind scoring %date% %time% >> logs\status_full.txt
:wait
findstr /c:"blind scoring ALL DONE" logs\status_full.txt >nul 2>&1
if not errorlevel 1 goto go
timeout /t 120 /nobreak >nul
goto wait
:go
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% --guids %DATA%\real_confirm_guids.json --tag confirm --algs "nslms,wrls" --include "(nslms|wrls)_EXD-padr_nogate-a2b4_s[0-9]+" >> logs\full_confirm_a2.txt 2>&1
echo held-out A2 scoring exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
echo held-out A2 scoring ALL DONE %date% %time% >> logs\status_full.txt
echo.
echo Held-out A2 scoring finished.
pause
