# GTX TITAN X (Maxwell sm_52) patch

This tree is [Strata v0.2.29](https://github.com/Niko1221/Strata/releases/tag/v0.2.29) plus a local patch so Strata can compile and run on **NVIDIA GeForce GTX TITAN X** (GM200, compute capability 5.2, 12 GB, driver 560.94).

Upstream official engines and the signed update feed target newer cards (typically sm_75+ and NVIDIA driver 575+). They have **no** `sm_52` package for:

- the Flash-Next Strata engine
- the Qwen4-35B-A3B `q4_lite` shape engine
- the Inkling-2-Mini `strata-inkling` shape engine

This fork lowers the experimental CUDA floor to sm_52, compiles with **CUDA 12.6** (CUDA 13 cannot target Maxwell), and installs unsigned local engine packages that the desktop app can pin.

## What changed

- Runtime floor `kMinCc` 60 → 52 (`engine/src/core/device.cu`, SYCL twin).
- Setup / launcher admit Maxwell-only PCs and skip the ready-made CUDA 12 zip (`terminal/setup.py`, `catalog.py`).
- `atomicAdd(double)` CAS fallback for sm_52 (`vhead_bitplane.cu`, `ink_moe_cuda.cuh`).
- Inkling `__hfma2` software path on sm_52 (`ink_cuda.cuh`).
- Local install scripts for the `q4_lite` and `inkling2` shape engines (the stock `strata components add-build` path only registers the main engine).

## Build on Windows

Needs Visual Studio 2022, CMake 3.31.x, Ninja, **CUDA Toolkit 12.6**.

```bat
build-maxwell-sm52.bat
```

That produces `build-cuda12\strata.exe` (Flash-Next). Then:

```bat
build-q4lite-sm52.bat
python install-q4lite-local.py
```

```bat
build-inkling-sm52.bat
python install-inkling-local.py
```

Pin is written under `%LOCALAPPDATA%\Strata\components\`. After that, desktop **Download** uses the local engine instead of the empty feed. Do not click **Update engine** for the official zip: that package has no sm_52 code.

## Limits

- Maxwell has no native FP16; kernels fall back to FP32 / software half. Decode is slower than on Pascal or later.
- 12 GB VRAM + 16 GB system RAM is tight for Qwen4-35B-A3B. Inkling-2-Mini is the more realistic target on this card.
- Local packages are unsigned (`local: true`). `STRATA_REQUIRE_SIGNED_COMPONENTS=1` will refuse them.

## License

Same MIT license as upstream Strata. See `LICENSE`.
