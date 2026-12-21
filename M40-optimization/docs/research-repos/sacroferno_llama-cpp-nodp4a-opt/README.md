# llama-cpp-nodp4a-opt

Patch series for [`ggml-org/llama.cpp`](https://github.com/ggml-org/llama.cpp) (base commit `149f5641b931aaf33697d70f9abc90c3e5300247`, release `b12098`, 3 Nov 2026).

Primary targets:
- NVIDIA GPUs without native `__dp4a` (compute capability `< 6.1`: Maxwell GTX 9xx / Tesla M40 / M60, Pascal `sm_60` Tesla P100).
- General `llama.cpp` CUDA/server performance and bug fixes (batched multi-slot GPU sampling, stream-gap ubatches, recurrent op fusions, `ggml-alloc` output-flag fix, two-stage `ARGMAX`).
- Windows / WSL2 (WDDM) transfer latency and power-state fixes.

This repository is frozen against commit `149f564`. Patches are split into 6 sequential files so individual changes can be inspected, cherry-picked, or rebased onto newer `llama.cpp` commits.

## Benchmarks

Hardware: **GTX 970** (Maxwell `sm_52`, 4 GB VRAM, stock clocks, P0 memory 3505 MHz) under WSL2.  
Model: **Qwen3.5-2B** (`Q4_K_S`, `token_embd`/`output` `Q4_K`, `q8_0` KV cache, 128K context).

| Configuration | Single-slot decode | Verification |
|---|---|---|
| Stock `llama.cpp` (`149f564`) | `53.5 t/s` | Baseline (PPL `23.9151` on held-out text) |
| + `mmv-nodp4a.cuh` (register dequant + FMA) | `~72-80 t/s` | Bit-identical greedy output and PPL |
| + H2D batching, in-place recurrent read, `SSM_CONV` fusion, `GGML_CUDA_GRAPHS_PRE_VOLTA=1`, P0 profile | `~102-105 t/s` | Bit-identical greedy output and PPL |
| + shared-memory activation staging (`mv_xs`) | **`105.6 t/s`** (`106-107 t/s` in `llama-bench -n 256`) | Bit-identical greedy output and PPL |

Batched server (`llama-server -np 32 -c 65536 -cram 0`, GTX 970):
- Synthetic 32-slot load: **`350-376 t/s`** aggregate (`~13.9 t/s` per stream).
- GSM8K 32-slot load: `230 -> 281 t/s` with stream-gap ubatches, **`289 t/s`** with graph-signature rescheduling; batched GPU sampling adds **`+5-6%`** at 32 slots (byte-identical tokens).
- GSM8K 200-problem accuracy: 1-slot `114/200` vs 32-slot `117/200` (McNemar `p = 0.375`).

## Patch Series

Apply in order (`01` through `06`). On native Linux, skip `06` via `SKIP_WDDM=1`.

| File | Target | Summary |
|---|---|---|
| `patches/01-core-fixes.patch` | All GPUs | Track `GGML_TENSOR_FLAG_OUTPUT` in `ggml_gallocr_needs_realloc` (+ `test-alloc` test); two-stage CUDA `ARGMAX` / `TOP_K(k=1)` for long rows (+ `test-backend-ops` cases); allow `--spec-type none` to clear earlier `--spec-type` options. |
| `patches/02-cuda-nodp4a.patch` | CUDA `cc < 6.1` | `mmv-nodp4a.cuh` (`Q4_K`/`Q5_K`/`Q6_K`, `N = 1..4`, shared-memory activation staging), `mm-nodp4a.cuh` (`Q4_K`/`Q5_K`, `N = 5..256` tiled GEMM), `fattn-dec-nodp4a.cuh` (`q8_0` decode FlashAttention, `D = 128/256`, `GQA = 4/8`), `GGML_CUDA_GRAPHS_PRE_VOLTA=1` opt-in. |
| `patches/03-recurrent-fusions.patch` | All CUDA GPUs | Fuse `CONCAT -> CPY/SET_ROWS -> SSM_CONV (+SiLU)` into one kernel; read recurrent cache states in place on identity copy; fuse `ADD -> RMS_NORM -> MUL`. |
| `patches/04-batched-server-sampling.patch` | All GPUs | Batch `--backend-sampling` across slots with identical sampler chains into one matrix graph; support ubatch stream gaps (`build_attn_mha_streams`); add `LLAMA_TOKEN_SAMPLED` device token-feedback pipeline; add `--spec-draft-vocab` for MTP draft-head restriction. |
| `patches/05-sched-h2d-staging.patch` | All GPUs | Batch host-to-device input copies in `ggml_backend_sched` using a per-backend pinned staging buffer ordered by a backend event. |
| `patches/06-wddm-kernel-copy.patch` | Windows / WSL2 | Copy between device memory and pinned host memory with a stream kernel (`k_copy_words`) instead of `cudaMemcpyAsync`, avoiding WDDM copy-engine sync overhead (25-90 us per transfer on GTX 970 / WSL2). |

## How It Works

- **No-`dp4a` matvec (`mmv-nodp4a.cuh`)**: Upstream `mmvq` quantizes FP32 activations to `q8_1` and emulates `__dp4a` on `cc < 6.1`. Here K-quant weights are unpacked in registers and multiplied directly against FP32 activations via FMA. For `N = 1`, the activation vector is staged once per block in shared memory with `+4` padding per 64 floats (`XSB = QK + 16`) to avoid bank conflicts while keeping bit-identical reduction order.
- **No-`dp4a` decode attention (`fattn-dec-nodp4a.cuh`)**: One thread block serves all `G` query heads in a GQA group so each `q8_0` K/V row is read once. Int8 bytes are converted to float via `__byte_perm` into a `2^23` mantissa, scores are reduced with a compile-time transposing butterfly (one `exp2f` per lane per step), and K/V length splits across blocks via `launch_fattn(..., column_invariant = true)`.
- **Recurrent window fusion (`ssm-conv.cu`)**: Replaces the `CONCAT -> CPY/SET_ROWS -> SSM_CONV (+SiLU)` sequence with one kernel that reads the old state and new input directly, writes the updated window tail to cache, and outputs the convolved activations.
- **Batched GPU sampling (`llama-graph.cpp`, `llama-sampler.cpp`)**: Groups active slots sharing the same backend sampler signature (`llama_sampler_backend_signature`) so all rows execute in a single matrix chain (`[n_vocab, n_cols]`) instead of launching separate per-slot subgraphs.
- **WDDM transfer path (`ggml-backend.cpp`, `ggml-cuda.cu`)**: Copies all host inputs of a split into a pinned staging buffer and submits transfers via `k_copy_words` on the compute stream, eliminating per-input host-device round-trips and copy-engine stalls.

## Build and Usage

### 1. Apply patches

```bash
# Full series (Windows / WSL2):
./scripts/apply.sh /path/to/llama.cpp

# Native Linux (skip WDDM kernel copy):
SKIP_WDDM=1 ./scripts/apply.sh /path/to/llama.cpp
```

### 2. Build

Set `CMAKE_CUDA_ARCHITECTURES` to your GPU compute capability (`52` for Maxwell GTX 9xx / Tesla M40/M60, `60` for Tesla P100):

```bash
cd /path/to/llama.cpp
cmake -B build-cuda-nodp4a \
  -DGGML_CUDA=ON \
  -DCMAKE_CUDA_ARCHITECTURES=52 \
  -DCMAKE_BUILD_TYPE=Release

cmake --build build-cuda-nodp4a -j \
  --target llama-server llama-bench test-alloc test-backend-ops
```

### 3. Verify

```bash
./scripts/verify.sh /path/to/llama.cpp/build-cuda-nodp4a
```

Note: `verify.sh` filters `test-backend-ops -o MUL_MAT` to the covered K-quant shapes. On Maxwell, an unfiltered `MUL_MAT` run hits a pre-existing upstream failure on `n=9` in the cuBLAS fallback path (`convert_func != nullptr`).

### 4. Run / Benchmark

```bash
# Single-slot decode benchmark
GGML_CUDA_GRAPHS_PRE_VOLTA=1 ./build-cuda-nodp4a/bin/llama-bench \
  -m model.gguf -ngl 99 -fa 1 -ctk q8_0 -ctv q8_0 -p 0 -n 256

# Server
GGML_CUDA_GRAPHS_PRE_VOLTA=1 ./build-cuda-nodp4a/bin/llama-server \
  -m model.gguf -ngl 99 -fa on -ctk q8_0 -ctv q8_0 --backend-sampling
```

Notes:
- Do not set `GGML_CUDA_GRAPH_OPT=1` on Maxwell; it produced non-deterministic PPL across runs.
- Under WSL2, `libcuda.so` reads Linux application profiles rather than Windows NVIDIA Profile Inspector settings, so CUDA runs in P2 state (lower memory clock, ~7% slower). Install the included profile to restore stock P0 clocks:
  ```bash
  mkdir -p ~/.nv
  cp configs/nvidia-application-profiles-rc ~/.nv/nvidia-application-profiles-rc
  ```

## Limitations

- **Tested hardware**: Benchmarked and verified on GTX 970 (`sm_52`, WSL2). Dispatch uses `cc < GGML_CUDA_CC_DP4A` (`610`), which also covers Tesla M40/M60 (`sm_52`) and Tesla P100 (`sm_60`), but P100 has not been measured directly.
- **Recurrent architectures**: `03-recurrent-fusions.patch` was verified on Qwen3.5 (Gated DeltaNet). Shared recurrent paths used by Mamba/RWKV were not tested directly.
- **Kernel coverage** (uncovered shapes fall back to standard `llama.cpp` CUDA kernels):
  - `mmv-nodp4a.cuh`: `Q4_K`, `Q5_K`, `Q6_K`, `N = 1..4`, `K % 256 == 0`.
  - `mm-nodp4a.cuh`: `Q4_K`, `Q5_K`, `N = 5..256`, `K % 256 == 0`.
  - `fattn-dec-nodp4a.cuh`: `Q8_0` K/V cache, `D = 128` or `256`, `GQA = 4` or `8`, `N <= 4`, `max_bias == 0`, `logit_softcap == 0`.
- **WDDM kernel copy (`06`)**: Tuned for WDDM/WSL2 latency. On native Linux, `cudaMemcpyAsync` may perform better on large transfers; use `SKIP_WDDM=1`.

## License

MIT. See [LICENSE](LICENSE).
