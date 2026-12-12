@echo off
setlocal
set "PATH=D:\VibeCoding\Strata-Tesla-M40-sm52\Strata-Tesla-M40-sm52-main\.venv\Scripts;%PATH%"
cmake -S "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\src\engine" -B "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\build-m40-vs" -G "Visual Studio 17 2022" -A x64 -DSTRATA_ENABLE_CUDA=ON -DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_CUDA_ARCHITECTURES=52 -DCMAKE_CUDA_COMPILER="C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\bin\nvcc.exe" -DSTRATA_BUILD_TESTS=OFF
if errorlevel 1 exit /b 1
cmake --build "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\build-m40-vs" --config Release --target strata
exit /b %errorlevel%
