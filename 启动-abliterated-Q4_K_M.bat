@echo off
title Strata Qwen4-35B abliterated Q4_K_M
cd /d "D:\Program Files\Strata-M40\control"
"D:\Program Files\Strata-M40\control\python\python.exe" "D:\Program Files\Strata-M40\control\serve\server.py" --engine strata --config "D:\VibeCoding\Strata-Tesla-M40-sm52\M40-optimization\configs\strata-qwen4-35b-a3b-abliterated-q4_k_m.json" --port 8080 --open
if errorlevel 1 pause
