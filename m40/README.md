# M40 (sm_52) adaptation for Strata v0.2.29

This directory holds the Tesla M40 (Maxwell, compute capability 5.2) adaptation of
Strata v0.2.29: the two source patches that let the engine build and run on sm_52,
plus the build/run scripts and notes used to validate it.

## Patches

- `engine/src/core/device.cu` — the runtime guard `kMinCc` lowered from 60 to 52.
- `engine/src/kernels/cuda/vhead_bitplane.cu` — a software `atomicAdd(double)` CAS
  fallback for `__CUDA_ARCH__ < 600` (Maxwell has no native double atomics).

The exact diff is in `m40-sm52-v029.patch` (apply from the repository root with
`git apply m40/m40-sm52-v029.patch`).

## Build

Requires CUDA 12.x and MSVC 2022 Build Tools; CMake and Ninja (a `cmake` and a `ninja`
on `PATH`, or the ones of `terminal/.venv` — `pip install cmake ninja`). The scripts use
Ninja with a manually set MSVC/SDK environment (`vcvars64.bat` calls `reg.exe`, which
some security policies block).

**No script names a drive, a Visual Studio version, a Windows SDK version or a CUDA
version.** `_toolchain.bat` finds them on the machine that runs it: `vswhere` for the
C++ tools, the newest folder under `Windows Kits\10`, the newest `CUDA\v*`, `cmake` and
`ninja` beside it or on `PATH`. Each value can be overridden from the environment
(`STRATA_ROOT`, `STRATA_HOME`, `STRATA_VC_DIR`, `STRATA_SDK_DIR`, `CUDA_HOME`,
`STRATA_CMAKE`, `PY`).

- `build-m40-ninja.bat` / `build-m40.bat` — Qwen3.8-Flash-Next engine (default geometry).
- `build-m40-vs.bat` — the same with the Visual Studio generator (A/B).
- `build-q4lite-ninja.bat` — Qwen4-35B-A3B engine (`-DSTRATA_GEOMETRY=q4_lite`,
  `-DSTRATA_NATIVE_EXPERTS=ON`).

All pass `-DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_CUDA_ARCHITECTURES=52` and write to
`%STRATA_HOME%\build-<name>` (the folder that holds `Strata-data`, or the repository
itself when the data folder is not beside it).

## Run

Profiles are **generated**, not written with absolute paths. `run-*.template.json` holds
`${ROOT}` / `${BUILD}` / `${DATA}` / `${CUDA_BIN}` / `${PLE_GGUF}` placeholders;
`make_profile.py` fills them from this computer and writes `*.local.json`, which is what
the server reads:

```bat
run-q4-q4ks.bat                 :: profile + server on port 8080
run-q4-q4ks.bat 8090            :: another port
```

Anything that is *this machine's own* (the PLE GGUF of a Hugging Face cache, a different
context, a different port) goes into a `*.env.bat` beside the script — the one place a
path of this computer is written down:

```bat
rem run-qwen4-q4ks.env.bat
set "STRATA_PLE_GGUF=D:\path\to\Qwen4-35B-A3B.Q4_K_S.gguf"
set "CONTEXT=262144"
```

| Script | Model | Quant | Context |
| --- | --- | --- | --- |
| `run-q2_0-v029.bat` | Qwen3.8-Flash-Next | Q2_0 | 32k |
| `run-q4-iq3xxs.bat` | Qwen4-35B-A3B | IQ3_XXS | 32k |
| `run-q4-q4ks.bat` | Qwen4-35B-A3B | Q4_K_S | 128k (256k with `CONTEXT`) |

The Qwen4 profiles need a q4_lite engine plus a converted model pack
(`tools/qwen4_split_gguf.py` → `tools/iq_pack.py --compat-bf16` →
`tools/make_profile.py` → `tools/qwen4_mtp_rt.py`).

One property the launcher and the engine must agree on: a Tesla M40 is compute
capability 5.2, so `terminal/` admits Maxwell cards (`setup.old_gpu_runnable`,
`Catalog._admit_old_nvidia`, `settings.old_nvidia_cards`) and still refuses to *install*
a ready-made engine for one — none holds sm_52 code, and the source build here is the
engine that does.

## Notes

- `M40-sm52-功能限制与升级方案.md` — a detailed Chinese write-up: which sm_75+
  features are unavailable on sm_52, the build recipe, A/B results for the sm_75
  kernel switches (none gave a stable win), and the Qwen4 deployment.
- `ab_bench.py`, `ab-*.txt`, `ab-results.jsonl` — the A/B harness, raw results and
  summaries for the sm_75 switch tests.

## Status

Experimental. Validated on one Tesla M40 24GB (Windows 10, CUDA 12.9): Qwen3.8 and
Qwen4 both run; Q4_K_S at 256k measured ~40–45 tok/s decode. Not broadly validated.
