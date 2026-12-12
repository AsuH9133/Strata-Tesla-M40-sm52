@echo off
setlocal
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
if errorlevel 1 exit /b 1
set "PATH=D:\VibeCoding\Strata-Tesla-M40-sm52\Strata-Tesla-M40-sm52-main\.venv\Scripts;%PATH%"
cmake -S "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\src\engine" -B "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\build-m40" -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_CUDA_ARCHITECTURES=52 -DCMAKE_CUDA_COMPILER="C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\bin\nvcc.exe" -DSTRATA_BUILD_TESTS=OFF
if errorlevel 1 exit /b 1
cmake --build "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\build-m40" --target strata
exit /b %errorlevel%
