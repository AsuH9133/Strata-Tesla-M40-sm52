@echo off
setlocal
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
set "PATH=%APPDATA%\Python\Python312\Scripts;%PATH%"
set "CUDA_PATH=C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.6"
set "PATH=%CUDA_PATH%\bin;%PATH%"
cd /d "%~dp0"
if not exist build-cuda12 mkdir build-cuda12
cmake -S engine -B build-cuda12 -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_BUILD_TESTS=OFF -DSTRATA_Q6K_EXPERTS=ON -DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_CUDA_ARCHITECTURES=52 "-DCMAKE_CUDA_COMPILER=%CUDA_PATH%\bin\nvcc.exe" "-DCUDAToolkit_ROOT=%CUDA_PATH%"
if errorlevel 1 exit /b 1
cmake --build build-cuda12 --target strata -j
if errorlevel 1 exit /b 1
if exist "build-cuda12\strata.exe" (
  echo BUILD_OK
  exit /b 0
)
echo BUILD_MISSING_EXE
exit /b 1
