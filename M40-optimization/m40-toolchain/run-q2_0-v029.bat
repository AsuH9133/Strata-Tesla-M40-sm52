@echo off
chcp 65001 >nul
title Strata sm_52 Q2_0
rem Serve Qwen3.8-Flash-Next at Q2_0 (default geometry engine) on http://127.0.0.1:8080
rem
rem No path is written here: _toolchain.bat finds this PC's Python and CUDA, make_profile.py fills run-q2_0.template.json and writes
rem run-q2_0.local.json.
setlocal
call "%~dp0_toolchain.bat" || exit /b 1
if exist "%~dp0run-q2_0.env.bat" call "%~dp0run-q2_0.env.bat"
if exist "%STRATA_HOME%\run-q2_0.env.bat" call "%STRATA_HOME%\run-q2_0.env.bat"

set "PORT=%~1"
if "%PORT%"=="" set "PORT=8080"

set "PROFILE=%STRATA_HOME%\run-q2_0.local.json"
"%PY%" "%~dp0make_profile.py" "%~dp0run-q2_0.template.json" "%PROFILE%" --root "%STRATA_HOME%" || (
    echo [error] the profile could not be written - nothing was started
    pause
    exit /b 1
)
if /i "%STRATA_PROFILE_ONLY%"=="1" (
    echo [ok] profile written; nothing started ^(STRATA_PROFILE_ONLY=1^)
    exit /b 0
)

cd /d "%STRATA_TERMINAL%"
"%PY%" strata.py serve --profile "%PROFILE%" --port %PORT%
pause
