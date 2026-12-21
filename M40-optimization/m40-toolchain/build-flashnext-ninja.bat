@echo off
rem The Flash-Next-geometry engine (Qwen3.8-Flash-Next / Swift / Unsloth / Coder / Gyro i-quant packs) for Tesla M40 (sm_52),
rem v0.2.30 source.  Same sm_52 patch and CUDA 12.9 toolchain as the q4_lite build; only the geometry differs (default
rem flash_next: no -DSTRATA_GEOMETRY).  Compiler environment is built by hand by _toolchain.bat (vcvars64.bat is blocked here).
setlocal
call "%~dp0_toolchain.bat" || exit /b 1

set "BUILD=%STRATA_HOME%\build-flashnext-v0230"
"%CMAKE_EXE%" -S "%STRATA_ENGINE%" -B "%BUILD%" -G Ninja ^
  -DCMAKE_BUILD_TYPE=Release ^
  -DSTRATA_ENABLE_CUDA=ON ^
  -DSTRATA_EXPERIMENTAL_SM60=ON ^
  -DCMAKE_CUDA_ARCHITECTURES=52 ^
  -DSTRATA_NATIVE_EXPERTS=ON ^
  -DCMAKE_CUDA_COMPILER="%CUDA_HOME%\bin\nvcc.exe" ^
  -DSTRATA_BUILD_TESTS=OFF
if errorlevel 1 exit /b 1

"%CMAKE_EXE%" --build "%BUILD%" --target strata
exit /b %errorlevel%
