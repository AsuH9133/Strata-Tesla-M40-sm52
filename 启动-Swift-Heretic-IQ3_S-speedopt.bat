@echo off
title Strata Qwen4-35B Swift-Heretic IQ3_S speedopt
cd /d "D:\Program Files\Strata-M40\control"
"D:\Program Files\Strata-M40\control\python\python.exe" "D:\Program Files\Strata-M40\control\serve\server.py" --engine strata --config "D:\VibeCoding\Strata-Tesla-M40-sm52\M40-optimization\configs\strata-swift-heretic-iq3_s-speedopt.json" --port 8080 --open
if errorlevel 1 pause
