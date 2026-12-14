@echo off
cd /d %~dp0
call settings.bat
REM Simulated data for all stages (about 1-2 hours, ~9 GB). Safe to re-run: finished clips are skipped.
%PY% make_data.py --speech %SPEECH% --out %DATA% --split val    --n 400  --workers %WORKERS%
%PY% make_data.py --speech %SPEECH% --out %DATA% --split test   --n_per_cell 20 --workers %WORKERS%
%PY% make_data.py --speech %SPEECH% --out %DATA% --split delay  --n_per_cell 200 --workers %WORKERS%
%PY% make_data.py --speech %SPEECH% --out %DATA% --split neonly --n_per_cell 200 --workers %WORKERS%
%PY% make_data.py --speech %SPEECH% --out %DATA% --split train  --n 4000 --workers %WORKERS%
echo Finished
pause
