@echo off
REM Full study (PLAN v3.0): 38 new training runs, synthetic scoring, then AECMOS on the ICASSP 2022 blind test set
REM (Kalman, NSLMS, wRLS) and on the 300 held-out recordings (NSLMS, wRLS). About 20 hours, resumable.
REM Progress: logs\status_full.txt
setlocal enabledelayedexpansion
cd /d %~dp0
call settings.bat
if not exist logs mkdir logs
set OUTF=%RUNS%\full
echo full study started %date% %time% >> logs\status_full.txt
%PY% -u fetch_blind.py --root %AECROOT% >> logs\full_fetch.txt 2>&1
set FETCH=!ERRORLEVEL!
echo blind test set download exit !FETCH! !date! !time! >> logs\status_full.txt
REM 1) A2 beta 4 on NSLMS and wRLS, seeds 0-5
for %%S in (0 1 2 3 4 5) do (
  for %%A in (nslms wrls) do (
    %PY% -u train.py --data %DATA% --alg %%A --inputs "E,X,D" --arch padr_nogate --beta 4 --aug 1 --seed %%S --out %OUTF% >> logs\full_train.txt 2>&1
    echo train A2b4 %%A seed %%S exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
  )
)
REM 2) RES E+X and RES E+D, seeds 4-5, three linear stages
for %%S in (4 5) do (
  for %%A in (kalman nslms wrls) do (
    for %%I in ("E,X" "E,D") do (
      %PY% -u train.py --data %DATA% --alg %%A --inputs %%I --seed %%S --out %OUTF% >> logs\full_train.txt 2>&1
      echo train RES %%I %%A seed %%S exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
    )
  )
)
REM 3) Kalman ablations
for %%S in (0 1 2 3) do (
  %PY% -u train.py --data %DATA% --alg kalman --inputs "E,X,D" --arch padr_nogate --beta 4 --aug 0 --seed %%S --out %OUTF% >> logs\full_train.txt 2>&1
  echo train A2 no-aug seed %%S exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
  %PY% -u train.py --data %DATA% --alg kalman --inputs "E,X" --arch res --beta 4 --aug 1 --seed %%S --out %OUTF% >> logs\full_train.txt 2>&1
  echo train RES E+X loss+aug seed %%S exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
  %PY% -u train.py --data %DATA% --alg kalman --inputs "E,X,D" --arch res --beta 4 --aug 1 --seed %%S --out %OUTF% >> logs\full_train.txt 2>&1
  echo train RES E+X+D loss+aug seed %%S exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
)
for %%S in (2 3) do (
  %PY% -u train.py --data %DATA% --alg kalman --inputs "E,X,D" --arch padr_nogate --beta 1 --aug 1 --seed %%S --out %OUTF% >> logs\full_train.txt 2>&1
  echo train A2b1 seed %%S exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
)
echo training done !date! !time! >> logs\status_full.txt
%PY% -u evaluate.py --data %DATA% --runs %OUTF%\* --workers %WORKERS% >> logs\full_eval.txt 2>&1
echo synthetic evaluation exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
if not "!FETCH!"=="0" goto noblind
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% --set blind2022 --tag blind2022 --algs "kalman,nslms,wrls" --include "(kalman|nslms|wrls)_(E|EX|ED|EXD)(-.+)?_s[0-9]+" >> logs\full_blind.txt 2>&1
echo blind test set scoring exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
goto confirm
:noblind
echo blind test set could not be prepared, blind scoring skipped >> logs\status_full.txt
:confirm
%PY% -u real_eval.py --root %AECROOT% --data %DATA% --runs %RUNS% --workers %WORKERS% --guids %DATA%\real_confirm_guids.json --tag confirm --algs "nslms,wrls" --include "(nslms|wrls)_(E|EX|ED)(-.+)?_s[0-9]+" >> logs\full_confirm.txt 2>&1
echo held-out scoring exit !ERRORLEVEL! !date! !time! >> logs\status_full.txt
echo full study ALL DONE %date% %time% >> logs\status_full.txt
echo.
echo Full study finished.
pause
