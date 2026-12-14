@echo off
cd /d %~dp0
call settings.bat
REM Copies the small result files (no audio, no model weights) into results.zip so you can upload it to the chat
powershell -NoProfile -Command "$src='%RUNS%'; $dst=Join-Path $env:TEMP 'res_results'; if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }; Get-ChildItem -Path $src -Recurse -Include eval.csv,log.json,config.json,analysis.md,DONE | ForEach-Object { $rel=$_.FullName.Substring($src.Length).TrimStart('\'); $t=Join-Path $dst $rel; New-Item -ItemType Directory -Force -Path (Split-Path $t) | Out-Null; Copy-Item $_.FullName $t }; Copy-Item p0_linear.json,p0_linear_log.txt $dst -ErrorAction SilentlyContinue; Compress-Archive -Path (Join-Path $dst '*') -DestinationPath '%~dp0results.zip' -Force"
echo Created results.zip
pause
