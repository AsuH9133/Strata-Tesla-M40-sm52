@echo off
setlocal
set "VC=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207"
set "SDK=C:\Program Files (x86)\Windows Kits\10"
set "SDKVER=10.0.26100.0"
set "INCLUDE=%VC%\include;%SDK%\Include\%SDKVER%\ucrt;%SDK%\Include\%SDKVER%\shared;%SDK%\Include\%SDKVER%\um;%SDK%\Include\%SDKVER%\winrt;%SDK%\Include\%SDKVER%\cppwinrt"
set "LIB=%VC%\lib\x64;%SDK%\Lib\%SDKVER%\ucrt\x64;%SDK%\Lib\%SDKVER%\um\x64"
set "PATH=D:\VibeCoding\Strata-Tesla-M40-sm52\Strata-Tesla-M40-sm52-main\.venv\Scripts;%VC%\bin\Hostx64\x64;%SDK%\bin\%SDKVER%\x64;C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\bin;%PATH%"
set "CC=cl.exe"
set "CXX=cl.exe"
cmake -S "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\src\engine" -B "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\build-q4lite-ninja" -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTRATA_ENABLE_CUDA=ON -DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_CUDA_ARCHITECTURES=52 -DSTRATA_GEOMETRY=q4_lite -DSTRATA_NATIVE_EXPERTS=ON -DCMAKE_CUDA_COMPILER="C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9\bin\nvcc.exe" -DSTRATA_BUILD_TESTS=OFF
if errorlevel 1 exit /b 1
cmake --build "D:\VibeCoding\Strata-Tesla-M40-sm52\upstream-v0.2.29\build-q4lite-ninja" --target strata
exit /b %errorlevel%
