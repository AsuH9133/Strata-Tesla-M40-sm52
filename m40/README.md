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

Requires CUDA 12.x and MSVC 2022 Build Tools. The scripts use Ninja with a manually
set MSVC/SDK environment (`vcvars64.bat` calls `reg.exe`, which some security
policies block).

- `build-m40-ninja.bat` — Qwen3.8-Flash-Next engine (default geometry).
- `build-q4lite-ninja.bat` — Qwen4-35B-A3B engine (`-DSTRATA_GEOMETRY=q4_lite`,
  `-DSTRATA_NATIVE_EXPERTS=ON`).

Both pass `-DSTRATA_EXPERIMENTAL_SM60=ON -DCMAKE_CUDA_ARCHITECTURES=52`. Copy
`cudart64_12.dll`, `cublas64_12.dll`, `cublasLt64_12.dll`, `nvblas64_12.dll` next to
`strata.exe`.

## Run

The `run-*.json` profiles contain absolute Windows paths from the machine this was
developed on (`D:\VibeCoding\...`). Adjust the paths (exe, pack, model, log) to your
own layout, then:

```bat
python strata.py serve --profile <json> --port 8080
```

| Profile | Model | Quant | Context |
| --- | --- | --- | --- |
| `run-q2_0-v029.json` | Qwen3.8-Flash-Next | Q2_0 | 32k |
| `run-q4-iq3xxs.json` | Qwen4-35B-A3B | IQ3_XXS | 32k |
| `run-q4-q4ks.json` | Qwen4-35B-A3B | Q4_K_S | 256k |

The Qwen4 profiles need a q4_lite engine plus a converted model pack
(`tools/qwen4_split_gguf.py` → `tools/iq_pack.py --compat-bf16` →
`tools/make_profile.py` → `tools/qwen4_mtp_rt.py`).

## Notes

- `M40-sm52-功能限制与升级方案.md` — a detailed Chinese write-up: which sm_75+
  features are unavailable on sm_52, the build recipe, A/B results for the sm_75
  kernel switches (none gave a stable win), and the Qwen4 deployment.
- `ab_bench.py`, `ab-*.txt`, `ab-results.jsonl` — the A/B harness, raw results and
  summaries for the sm_75 switch tests.

## Status

Experimental. Validated on one Tesla M40 24GB (Windows 10, CUDA 12.9): Qwen3.8 and
Qwen4 both run; Q4_K_S at 256k measured ~40–45 tok/s decode. Not broadly validated.
