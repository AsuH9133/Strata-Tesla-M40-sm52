@echo off
rem -------------------------------------------------------------------------------------------------------------------------------
rem Shared toolchain discovery for this fork's Tesla M40 (sm_52) scripts.
rem
rem Nothing in here names a drive, a Visual Studio version, a Windows SDK version or a CUDA version of the machine that wrote the
rem scripts: every value is found on this PC, and every value can be overridden from the environment before a script runs.
rem
rem   STRATA_ROOT     the checkout            (default: the folder above this file; accepts ...\Strata-repo\m40 too)
rem   STRATA_ENGINE   engine/ with CMakeLists (default: <root>\engine, then <root>\Strata-repo\engine)
rem   STRATA_TERMINAL terminal/ with strata.py(default: <root>\terminal, then <root>\Strata-repo\terminal)
rem   PY              the interpreter         (default: <terminal>\.venv\Scripts\python.exe, then python on PATH)
rem   CMAKE_EXE       cmake.exe               (default: cmake on PATH, then <terminal>\.venv\Scripts\cmake.exe)
rem   NINJA_DIR       the folder holding ninja(default: ninja on PATH, then the one beside cmake.exe)
rem   CUDA_HOME       the CUDA 12 toolkit     (default: CUDA_PATH, then the newest CUDA folder of the default install)
rem   VC_DIR          MSVC tools folder       (default: the newest one vswhere reports for C++ tools)
rem   SDK_DIR/SDKVER  Windows SDK             (default: the newest one under Windows Kits\10)
rem
rem Exports, for the caller: INCLUDE, LIB, PATH, CC, CXX - the same environment vcvars64.bat would set, built by hand because
rem vcvars64.bat calls reg.exe, which some machine policies block.
rem
rem Usage:   call "%~dp0_toolchain.bat"  ||  exit /b 1
rem -------------------------------------------------------------------------------------------------------------------------------

rem --- the checkout: this file may sit in the checkout or in <checkout>\Strata-repo\m40, so probe this folder, then its parent, then that one ---
if not defined STRATA_ROOT for %%I in ("%~dp0.") do set "HERE=%%~fI"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"
if not defined STRATA_ROOT call :probe_root "%HERE%"
if not defined STRATA_ROOT for %%I in ("%HERE%\..") do call :probe_root "%%~fI"
if not defined STRATA_ROOT for %%I in ("%HERE%\..\..") do call :probe_root "%%~fI"
if not defined STRATA_ROOT (
    echo [error] no engine folder above "%HERE%" - set STRATA_ROOT to the checkout that holds Strata-repo\engine
    exit /b 1
)

if not defined STRATA_ENGINE if exist "%STRATA_ROOT%\engine\CMakeLists.txt" set "STRATA_ENGINE=%STRATA_ROOT%\engine"
if not defined STRATA_ENGINE if exist "%STRATA_ROOT%\Strata-repo\engine\CMakeLists.txt" set "STRATA_ENGINE=%STRATA_ROOT%\Strata-repo\engine"

if not defined STRATA_TERMINAL if exist "%STRATA_ROOT%\terminal\strata.py" set "STRATA_TERMINAL=%STRATA_ROOT%\terminal"
if not defined STRATA_TERMINAL if exist "%STRATA_ROOT%\Strata-repo\terminal\strata.py" set "STRATA_TERMINAL=%STRATA_ROOT%\Strata-repo\terminal"

rem --- where the model files and the build folders go: the checkout itself, or the folder beside it that holds Strata-data ---
rem A clone used as a checkout only keeps everything inside itself; a checkout placed beside the data folder (D:\...\Strata-repo next to
rem D:\...\Strata-data) keeps the data and the builds there, which is how the published scripts are laid out.  The two ways agree in what
rem the scripts then do - nothing here writes into the data folder.
if not defined STRATA_HOME (
    if exist "%STRATA_ROOT%\Strata-data" set "STRATA_HOME=%STRATA_ROOT%"
    if not defined STRATA_HOME if exist "%STRATA_ROOT%\..\Strata-data" for %%I in ("%STRATA_ROOT%\..") do set "STRATA_HOME=%%~fI"
    if not defined STRATA_HOME set "STRATA_HOME=%STRATA_ROOT%"
)
if "%STRATA_HOME:~-1%"=="\" set "STRATA_HOME=%STRATA_HOME:~0,-1%"

rem The Program Files folders go into plain names first: "%ProgramFiles(x86)%" carries a closing parenthesis, and a parenthesis inside an
rem if ( ... ) block ends the block early ("命令语法不正确").
set "PF=%ProgramFiles%"
set "PF86=%ProgramFiles(x86)%"
if not defined PF86 set "PF86=%PF%"

rem --- python: the terminal's own environment first, so the engine and the server share one ---
if not defined PY if exist "%STRATA_TERMINAL%\.venv\Scripts\python.exe" set "PY=%STRATA_TERMINAL%\.venv\Scripts\python.exe"
if not defined PY set "PY=python"

rem --- cmake: on PATH, else the terminal's virtual environment, else say how to get one ---
if not defined CMAKE_EXE for /f "delims=" %%I in ('where cmake 2^>nul') do if not defined CMAKE_EXE set "CMAKE_EXE=%%I"
if not defined CMAKE_EXE if exist "%STRATA_TERMINAL%\.venv\Scripts\cmake.exe" set "CMAKE_EXE=%STRATA_TERMINAL%\.venv\Scripts\cmake.exe"
if not defined CMAKE_EXE (
    echo [error] cmake not found: put it on PATH, or "%PY%" -m pip install cmake ninja, or set CMAKE_EXE
    exit /b 1
)

rem --- ninja: beside cmake, else on PATH ---
for %%I in ("%CMAKE_EXE%") do if not defined NINJA_DIR if exist "%%~dpIninja.exe" set "NINJA_DIR=%%~dpI"
if not defined NINJA_DIR for /f "delims=" %%I in ('where ninja 2^>nul') do if not defined NINJA_DIR set "NINJA_DIR=%%~dpI"
if not defined NINJA_DIR (
    echo [error] ninja not found: put it on PATH, or "%PY%" -m pip install ninja, or set NINJA_DIR
    exit /b 1
)

rem --- CUDA: CUDA_HOME / CUDA_PATH, else the newest v* folder of the default install (v12.9 beats v12.6; the folder names sort) ---
if not defined CUDA_HOME if defined CUDA_PATH set "CUDA_HOME=%CUDA_PATH%"
if not defined CUDA_HOME for /f "delims=" %%I in ('dir /b /ad /o-n "%PF%\NVIDIA GPU Computing Toolkit\CUDA\v*" 2^>nul') do if not defined CUDA_HOME set "CUDA_HOME=%PF%\NVIDIA GPU Computing Toolkit\CUDA\%%I"
if not defined CUDA_HOME (
    echo [error] no CUDA toolkit found: install CUDA 12.x, or set CUDA_HOME to its folder
    exit /b 1
)
if not exist "%CUDA_HOME%\bin\nvcc.exe" (
    echo [error] "%CUDA_HOME%" holds no bin\nvcc.exe - set CUDA_HOME to a CUDA toolkit folder
    exit /b 1
)

rem --- MSVC: ask vswhere for the newest installation with the C++ tools, then take its newest MSVC version ---
rem This part is a subroutine, not an if ( ... ) block: a block expands %VSWHERE% before the set inside it has run, and cmd would then test an
rem empty path.  A label body expands each line as it runs, which is what the order here needs.
if not defined VSWHERE set "VSWHERE=%PF86%\Microsoft Visual Studio\Installer\vswhere.exe"
if not defined VC_DIR call :find_msvc
if not defined VC_DIR (
    echo [error] MSVC C++ tools not found: install Visual Studio Build Tools with "Desktop development with C++", or set VC_DIR to ...\VC\Tools\MSVC^<version^>
    exit /b 1
)

rem --- Windows SDK: the newest 10.x under Windows Kits\10 ---
if not defined SDK_DIR set "SDK_DIR=%PF86%\Windows Kits\10"
if not defined SDKVER for /f "delims=" %%I in ('dir /b /ad /o-n "%SDK_DIR%\Include" 2^>nul') do if not defined SDKVER set "SDKVER=%%I"
if not defined SDKVER (
    echo [error] Windows SDK not found under "%SDK_DIR%\Include" - install it, or set SDK_DIR / SDKVER
    exit /b 1
)

set "INCLUDE=%VC_DIR%\include;%SDK_DIR%\Include\%SDKVER%\ucrt;%SDK_DIR%\Include\%SDKVER%\shared;%SDK_DIR%\Include\%SDKVER%\um;%SDK_DIR%\Include\%SDKVER%\winrt;%SDK_DIR%\Include\%SDKVER%\cppwinrt"
set "LIB=%VC_DIR%\lib\x64;%SDK_DIR%\Lib\%SDKVER%\ucrt\x64;%SDK_DIR%\Lib\%SDKVER%\um\x64"
set "PATH=%NINJA_DIR%;%VC_DIR%\bin\Hostx64\x64;%SDK_DIR%\bin\%SDKVER%\x64;%CUDA_HOME%\bin;%PATH%"
set "CC=cl.exe"
set "CXX=cl.exe"
exit /b 0

:probe_root
rem %~1: a candidate folder.  A checkout is a folder holding engine\CMakeLists.txt, or Strata-repo\engine\CMakeLists.txt.
if defined STRATA_ROOT exit /b 0
if exist "%~1\engine\CMakeLists.txt" set "STRATA_ROOT=%~1" & exit /b 0
if exist "%~1\Strata-repo\engine\CMakeLists.txt" set "STRATA_ROOT=%~1" & exit /b 0
exit /b 0

:find_msvc
rem The newest MSVC tools folder of the newest Visual Studio that has the C++ workload.  vswhere writes one line; set /p reads it.
if not exist "%VSWHERE%" exit /b 0
set "VSROOT="
"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath > "%TEMP%\strata_vsroot.txt" 2>nul
if exist "%TEMP%\strata_vsroot.txt" set /p VSROOT=<"%TEMP%\strata_vsroot.txt"
del "%TEMP%\strata_vsroot.txt" 2>nul
if not defined VSROOT exit /b 0
for /f "delims=" %%I in ('dir /b /ad /o-n "%VSROOT%\VC\Tools\MSVC" 2^>nul') do if not defined VC_DIR set "VC_DIR=%VSROOT%\VC\Tools\MSVC\%%I"
exit /b 0
