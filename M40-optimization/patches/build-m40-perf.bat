@echo off
setlocal
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvarsall.bat" x64 || (echo CMAKE_FAIL: vcvars && exit /b 1)
set "CUDA_PATH=C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9"
set "WINKIT=C:/Program Files (x86)/Windows Kits/10/bin/10.0.26100.0/x64"
set "PATH=%CUDA_PATH%\bin;%WINKIT%;D:\VibeCoding\cmake-3.31\cmake-3.31.6-windows-x86_64\bin;D:\VibeCoding\ninja-tool;%PATH%"
set "LIB=C:\Program Files (x86)\Windows Kits\10\Lib\10.0.26100.0\um\x64;C:\Program Files (x86)\Windows Kits\10\Lib\10.0.26100.0\ucrt\x64;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\lib\x64;%LIB%"
set "INCLUDE=C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\ucrt;C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\um;C:\Program Files (x86)\Windows Kits\10\Include\10.0.26100.0\shared;C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\include;%INCLUDE%"
cd /d "%~dp0"
cmake -S engine -B build-m40-perf -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_BUILD_TESTS=OFF -DSTRATA_Q6K_EXPERTS=ON -DSTRATA_NATIVE_EXPERTS=ON -DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_CUDA_ARCHITECTURES=52 -DSTRATA_GEOMETRY=q4_lite "-DCMAKE_CUDA_COMPILER=%CUDA_PATH%\bin\nvcc.exe" "-DCUDAToolkit_ROOT=%CUDA_PATH%" > configure.log 2>&1
if errorlevel 1 (echo CMAKE_FAIL && tail -50 configure.log && exit /b 1)
echo CONFIGURE_OK
cmake --build build-m40-perf --target strata -j 4 > build.log 2>&1
if errorlevel 1 (echo BUILD_FAIL && tail -80 build.log && exit /b 1)
echo BUILD_OK
