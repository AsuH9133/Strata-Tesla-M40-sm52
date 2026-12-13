@echo off
chcp 65001 >nul
rem Serve Qwen4-35B-A3B (Q4_K_S, q4_lite engine) on http://127.0.0.1:8080
rem
rem No path is written here: _toolchain.bat finds this PC's Python and CUDA, make_profile.py fills run-qwen4-q4ks.template.json with the
rem folders of this computer and writes run-qwen4-q4ks.local.json (that file is what the server reads).
rem   run-q4-q4ks.bat             port 8080
rem   run-q4-q4ks.bat 8090        another port
setlocal
call "%~dp0_toolchain.bat" || exit /b 1
if exist "%~dp0run-qwen4-q4ks.env.bat" call "%~dp0run-qwen4-q4ks.env.bat"
if exist "%STRATA_HOME%\run-qwen4-q4ks.env.bat" call "%STRATA_HOME%\run-qwen4-q4ks.env.bat"

set "PORT=%~1"
if "%PORT%"=="" set "PORT=8080"

set "PROFILE=%STRATA_HOME%\run-qwen4-q4ks.local.json"
"%PY%" "%~dp0make_profile.py" "%~dp0run-qwen4-q4ks.template.json" "%PROFILE%" --root "%STRATA_HOME%" || (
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
