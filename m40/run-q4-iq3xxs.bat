@echo off
chcp 65001 >nul
rem Serve Qwen4-35B-A3B at IQ3_XXS (q4_lite engine, for the bandwidth A/B in ab-*.txt) on http://127.0.0.1:8080
rem
rem No path is written here: _toolchain.bat finds this PC's Python and CUDA, make_profile.py fills run-q4-iq3xxs.template.json and writes
rem run-q4-iq3xxs.local.json.  The PLE table of this build is its own file: set STRATA_PLE_GGUF in run-q4-iq3xxs.env.bat, or let
rem make_profile.py look for it.
setlocal
call "%~dp0_toolchain.bat" || exit /b 1
if exist "%~dp0run-q4-iq3xxs.env.bat" call "%~dp0run-q4-iq3xxs.env.bat"
if exist "%STRATA_HOME%\run-q4-iq3xxs.env.bat" call "%STRATA_HOME%\run-q4-iq3xxs.env.bat"

set "PORT=%~1"
if "%PORT%"=="" set "PORT=8080"

set "PROFILE=%STRATA_HOME%\run-q4-iq3xxs.local.json"
"%PY%" "%~dp0make_profile.py" "%~dp0run-q4-iq3xxs.template.json" "%PROFILE%" --root "%STRATA_HOME%" || (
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
