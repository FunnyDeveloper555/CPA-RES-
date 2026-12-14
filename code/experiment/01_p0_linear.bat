@echo off
cd /d %~dp0
call settings.bat
REM P0: tune and sanity-check the four linear AEC stages on real speech (about 10 minutes)
%PY% p0_linear.py --speech %SPEECH% --n 18 --out p0_linear.json > p0_linear_log.txt 2>&1
type p0_linear_log.txt | findstr /C:"P0_pass" /C:"steady" /C:"time_to"
echo Finished
pause
