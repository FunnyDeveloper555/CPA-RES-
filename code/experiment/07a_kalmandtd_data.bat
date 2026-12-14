@echo off
REM Helper started by 07_followups.bat: linear-stage outputs of Kalman + ideal double-talk freeze for every clip (CPU).
cd /d %~dp0
call settings.bat
%PY% -u add_alg.py --data %DATA% --alg kalmandtd --params_from kalman --workers 4 > logs\followup_addalg.txt 2>&1
if errorlevel 1 echo failed > %DATA%\kalmandtd_FAILED
