@echo off
chcp 65001 >nul
cd /d "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\src\terminal"
"D:\VibeCoding\Strata-Tesla-M40-sm52\Strata-Tesla-M40-sm52-main\.venv\Scripts\python.exe" strata.py serve --profile "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\run-q4-iq3xxs.json" --port 8080
pause
