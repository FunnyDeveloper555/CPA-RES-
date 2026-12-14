@echo off
REM beta = 4 confirmation (PLAN v2.2): A2 with beta 4 on Kalman, new seeds 2-5, scored on a held-out set of
REM 300 AEC Challenge real recordings that no earlier step used (selected and downloaded by select_real_confirm.py).
REM About 2.5-3 hours, resumable. Progress: logs\status_b4.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
echo b4 confirmation started %date% %time% >> logs\status_b4.txt
%PY% -u select_real_confirm.py --root %AECROOT% --data %DATA% --n 300 >> logs\b4_fetch.txt 2>&1
set FETCH=!ERRORLEVEL!
echo held-out real recordings exit !FETCH! !date! !time! >> logs\status_b4.txt
for %%S in (2 3 4 5) do (
  %PY% -u train.py --data %DATA% --alg kalman --inputs "E,X,D" --arch padr_nogate --beta 4 --aug 1 --seed %%S --out %RUNS%\method >> logs\b4_train.txt 2>&1
  echo train seed %%S exit !ERRORLEVEL! !date! !time! >> logs\status_b4.txt
)
%PY% -u evaluate.py --data %DATA% --runs %RUNS%\method\* --workers %WORKERS% >> logs\b4_eval.txt 2>&1
echo synthetic evaluation exit !ERRORLEVEL! !date! !time! >> logs\status_b4.txt
if not "!FETCH!"=="0" goto nofetch
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% --guids %DATA%\real_confirm_guids.json --tag confirm --algs kalman --include "kalman_(E|EX|ED|EXD)(-(padr|padr_nogate|res_wide|padr_nogate-a2b[0-9]+))?_s[0-9]+" >> logs\b4_real.txt 2>&1
echo held-out real scoring exit !ERRORLEVEL! !date! !time! >> logs\status_b4.txt
goto finish
:nofetch
echo held-out real recordings could not be prepared, real scoring skipped >> logs\status_b4.txt
:finish
echo b4 confirmation ALL DONE %date% %time% >> logs\status_b4.txt
echo.
echo beta 4 confirmation finished.
pause
