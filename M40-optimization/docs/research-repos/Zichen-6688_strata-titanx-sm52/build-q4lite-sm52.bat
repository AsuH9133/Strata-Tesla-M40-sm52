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
if not exist build-q4lite-sm52 mkdir build-q4lite-sm52
cmake -S engine -B build-q4lite-sm52 -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_BUILD_TESTS=OFF -DSTRATA_Q6K_EXPERTS=ON -DSTRATA_NATIVE_EXPERTS=ON -DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_CUDA_ARCHITECTURES=52 -DSTRATA_GEOMETRY=q4_lite "-DCMAKE_CUDA_COMPILER=%CUDA_PATH%\bin\nvcc.exe" "-DCUDAToolkit_ROOT=%CUDA_PATH%"
if errorlevel 1 (
  echo CMAKE_FAIL
  exit /b 1
)
cmake --build build-q4lite-sm52 --target strata -j
if errorlevel 1 (
  echo BUILD_FAIL
  exit /b 1
)
if exist "build-q4lite-sm52\strata.exe" (
  echo BUILD_OK
  exit /b 0
)
echo BUILD_MISSING_EXE
exit /b 1
