@echo off
title Strata v0.2.29 sm_52 Q2_0
cd /d "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\src\terminal"
"D:\VibeCoding\Strata-Tesla-M40-sm52\Strata-Tesla-M40-sm52-main\.venv\Scripts\python.exe" "strata.py" serve --profile "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\run-q2_0-v029.json" --port 8080
if errorlevel 1 pause
