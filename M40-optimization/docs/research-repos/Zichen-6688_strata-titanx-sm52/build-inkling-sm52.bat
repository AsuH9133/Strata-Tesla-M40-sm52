@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" || (
  echo CMAKE_FAIL: vcvars64
  exit /b 1
)
set "PATH=%APPDATA%\Python\Python312\Scripts;%PATH%"
set "CUDA_PATH=C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.6"
set "PATH=%CUDA_PATH%\bin;%PATH%"
cd /d "%~dp0"
if not exist build-cuda12 (
  echo CMAKE_FAIL: missing build-cuda12
  exit /b 1
)
cmake --build build-cuda12 --target strata-inkling -j
if errorlevel 1 (
  echo BUILD_FAIL
  exit /b 1
)
if exist "build-cuda12\src\inkling2\strata-inkling.exe" (
  echo BUILD_OK
  exit /b 0
)
if exist "build-cuda12\strata-inkling.exe" (
  echo BUILD_OK
  exit /b 0
)
echo BUILD_MISSING_EXE
exit /b 1
