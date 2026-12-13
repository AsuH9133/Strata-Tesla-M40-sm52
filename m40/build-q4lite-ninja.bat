@echo off
rem The q4_lite engine (Qwen4-35B-A3B) for Tesla M40, Ninja, compiler environment built by hand (vcvars64.bat calls reg.exe, which some
rem machine policies block).  No path is written here: _toolchain.bat finds this PC's Visual Studio, SDK, CUDA, CMake and Ninja.
setlocal
call "%~dp0_toolchain.bat" || exit /b 1

set "BUILD=%STRATA_HOME%\build-q4lite-ninja"
"%CMAKE_EXE%" -S "%STRATA_ENGINE%" -B "%BUILD%" -G Ninja ^
  -DCMAKE_BUILD_TYPE=Release ^
  -DSTRATA_ENABLE_CUDA=ON ^
  -DSTRATA_EXPERIMENTAL_SM60=ON ^
  -DCMAKE_CUDA_ARCHITECTURES=52 ^
  -DSTRATA_GEOMETRY=q4_lite ^
  -DSTRATA_NATIVE_EXPERTS=ON ^
  -DCMAKE_CUDA_COMPILER="%CUDA_HOME%\bin\nvcc.exe" ^
  -DSTRATA_BUILD_TESTS=OFF
if errorlevel 1 exit /b 1

"%CMAKE_EXE%" --build "%BUILD%" --target strata
exit /b %errorlevel%
