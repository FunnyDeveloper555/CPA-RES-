@echo off
REM Runs everything up to the pilot decision, unattended (about 3-5 hours):
REM   1 download clean speech  2 environment + speech check  3 P0 linear stages  4 simulated data  5 P1 pilot
REM Progress: logs\status.txt (one line per finished step). Safe to re-run: finished work is skipped.
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo pilot started %date% %time% > logs\status.txt

echo [1/5] Downloading clean speech with Git LFS (about 3 GB)...
%PY% -u fetch_speech.py --root %AECROOT% > logs\1_fetch.txt 2>&1
set RC=%ERRORLEVEL%
echo 1_fetch exit %RC% %date% %time% >> logs\status.txt
if not "%RC%"=="0" goto fail

echo [2/5] Checking Python packages, GPU, PESQ and speech...
%PY% -u check_env.py > logs\2_check.txt 2>&1
set RC=%ERRORLEVEL%
%PY% -u check_speech.py %SPEECH% >> logs\2_check.txt 2>&1
if "%RC%"=="0" set RC=%ERRORLEVEL%
echo 2_check exit %RC% %date% %time% >> logs\status.txt
if not "%RC%"=="0" goto fail

echo [3/5] P0: tuning and checking the four linear AEC stages...
%PY% -u p0_linear.py --speech %SPEECH% --n 18 --out p0_linear.json > logs\3_p0.txt 2>&1
set RC=%ERRORLEVEL%
echo 3_p0 exit %RC% %date% %time% >> logs\status.txt
if not "%RC%"=="0" goto fail

echo [4/5] Simulating data (val, test, delay, train, neonly)...
echo. > logs\4_data.txt
for %%S in (val test delay train neonly) do (
  if "%%S"=="val"    %PY% -u make_data.py --speech %SPEECH% --out %DATA% --split val    --n 400 --workers %WORKERS% >> logs\4_data.txt 2>&1
  if "%%S"=="test"   %PY% -u make_data.py --speech %SPEECH% --out %DATA% --split test   --n_per_cell 20 --workers %WORKERS% >> logs\4_data.txt 2>&1
  if "%%S"=="delay"  %PY% -u make_data.py --speech %SPEECH% --out %DATA% --split delay  --n_per_cell 200 --workers %WORKERS% >> logs\4_data.txt 2>&1
  if "%%S"=="train"  %PY% -u make_data.py --speech %SPEECH% --out %DATA% --split train  --n 4000 --workers %WORKERS% >> logs\4_data.txt 2>&1
  if "%%S"=="neonly" %PY% -u make_data.py --speech %SPEECH% --out %DATA% --split neonly --n_per_cell 200 --workers %WORKERS% >> logs\4_data.txt 2>&1
  echo 4_data %%S exit !ERRORLEVEL! >> logs\status.txt
)
findstr /C:"Traceback" logs\4_data.txt > nul
if not errorlevel 1 (
  echo 4_data FAILED: see logs\4_data.txt >> logs\status.txt
  goto fail
)
echo 4_data done %date% %time% >> logs\status.txt

echo [5/5] P1 pilot: training E+X and E+D on NLMS, then evaluating...
echo. > logs\5_pilot.txt
for %%I in ("E,X" "E,D") do %PY% -u train.py --data %DATA% --alg nlms --inputs "%%~I" --seed 0 --n_train 1000 --epochs 10 --out %RUNS%\pilot >> logs\5_pilot.txt 2>&1
%PY% -u evaluate.py --data %DATA% --runs %RUNS%\pilot\* --splits test,delay --workers %WORKERS% >> logs\5_pilot.txt 2>&1
set RC=%ERRORLEVEL%
%PY% -u analyze.py --runs %RUNS%\pilot --out %RUNS%\pilot\analysis.md >> logs\5_pilot.txt 2>&1
if "%RC%"=="0" set RC=%ERRORLEVEL%
echo 5_pilot exit %RC% %date% %time% >> logs\status.txt
if not "%RC%"=="0" goto fail

echo ALL DONE %date% %time% >> logs\status.txt
echo.
echo Pilot finished.
pause
exit /b 0

:fail
echo STOPPED %date% %time% >> logs\status.txt
echo.
echo A step failed or a pre-registered check did not pass. The logs are in %~dp0logs.
pause
exit /b 1
