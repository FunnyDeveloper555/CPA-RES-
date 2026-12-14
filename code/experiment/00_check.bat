@echo off
cd /d %~dp0
call settings.bat
%PY% check_env.py
%PY% check_speech.py %SPEECH%
echo Finished
pause
