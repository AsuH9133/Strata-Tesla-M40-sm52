@echo off
rem A/B build (see ab-*.txt): the M40 engine with the DEFAULT geometry (Flash-Next), Ninja, CUDA 12.x.
rem No path is written here: _toolchain.bat finds this PC's Visual Studio, SDK, CUDA, CMake and Ninja.
setlocal
call "%~dp0_toolchain.bat" || exit /b 1

set "BUILD=%STRATA_HOME%\build-m40"
"%CMAKE_EXE%" -S "%STRATA_ENGINE%" -B "%BUILD%" -G Ninja ^
  -DCMAKE_BUILD_TYPE=Release ^
  -DSTRATA_ENABLE_CUDA=ON ^
  -DSTRATA_EXPERIMENTAL_SM60=ON ^
  -DCMAKE_CUDA_ARCHITECTURES=52 ^
  -DCMAKE_CUDA_COMPILER="%CUDA_HOME%\bin\nvcc.exe" ^
  -DSTRATA_BUILD_TESTS=OFF
if errorlevel 1 exit /b 1

"%CMAKE_EXE%" --build "%BUILD%" --target strata
exit /b %errorlevel%
