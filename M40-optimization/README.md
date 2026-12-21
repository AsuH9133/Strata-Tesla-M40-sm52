# Tesla M40 (sm_52) 优化与编译资产汇总

本目录把散落在各处的 M40 优化资产统一归集，并说明各来源项目的真实作用。所有内容自包含，不依赖 `D:\VibeCoding\Strata-src`（那份是早期手工重建，已归档在 `patches/` 作历史参考）。

## 一、各来源项目的真实作用（重新审视）

| 项目 | 位置 | 实际作用 |
|---|---|---|
| **本项目 GitHub** `AsuH9133/Strata-Tesla-M40-sm52` | 当前工作区 | **权威来源**。`m40-speedopt` 分支含 56 tok/s 的全部补丁和官方构建工具链。最初的判断「老版源码跑不了 Qwen4」是错的——那只是 `main` 分支；speedopt 在另一分支 |
| 本机安装版 `Strata-M40` | `D:\Program Files\Strata-M40` | 控制端 + 标准预编译引擎（0.1.79 q4_lite）。**无 sm_52 speedopt**，是 44 tok/s 的那份。控制端和 API 服务仍靠它 |
| `Scream-P100` | `D:\VibeCoding\Scream-P100` | **仅参考**。q4e/split 是双卡引擎，单卡 M40 用不了。价值在于指出「编译层优化」方向，但具体补丁不适用 |
| `Strata-src` | `D:\VibeCoding\Strata-src` | 早期手工克隆 v0.2.31 + 自制补丁。方向对但不完整（漏了 exp_mode mode-8 表），已被本目录的官方 v0.2.32 源码取代 |

关键结论：**56 tok/s 来自编译进内核的 mode-8 down-ws 表**，不是内容或缓存技巧。历史日志证据：21:41 切换本地编译引擎后，decode 中位数 49.2 → 60.4 tok/s，草稿接受率却是相同的 90.5% vs 89.6%。

## 二、目录结构

```
M40-optimization/
├── README.md                 本文件
├── engine-source/            官方 v0.2.32 引擎源码（从 m40-speedopt 分支导出）
│   ├── engine/               编译输入，-DSTRATA_GEOMETRY=q4_lite（入库）
│   └── build-m40-perf/       本机编译产物 strata.exe（114MB，被 .gitignore 排除，不入库）
├── m40-toolchain/            官方 m40/ 目录（25 个文件）
│   ├── _toolchain.bat        自动探测本机 VS/SDK/CUDA/CMake/Ninja
│   ├── build-q4lite-ninja.bat 官方 q4_lite 引擎构建脚本
│   ├── make_profile.py       用占位符生成本机 profile
│   ├── ab_bench.py           官方 A/B 测试工具
│   ├── ab-results.jsonl      官方实测原始记录
│   └── M40-sm52-*.md         中文技术留档
├── configs/                  启动配置 JSON（5 份）
├── scripts/                  启动 bat + 测试脚本（ab_test.py / bench_speed.py）
├── patches/                  历史手工补丁脚本（含构建脚本），仅作参考
├── bench-results/            优化测试汇总.md + ab_results.csv
├── docs/                     官方文档副本
│   └── research-repos/       深度复查时研究的 5 个仓库（去 .git，只留 README/patch/脚本/实测文档）
└── logs/                     实测日志（*.log 被 .gitignore 排除，不入库）
```

## 三、三个 speedopt 补丁（已编进 engine-source）

均在 `engine/` 源码内，来自 `m40-speedopt` 分支 commit `dcd802b3e`：

| 文件 | 改动 | 作用 |
|---|---|---|
| `iq_kernels.cu` `exp_mode()` | `p100 = (... \|\| major == 5)` | **mode-8 down-ws 表，+21% decode（主力）** |
| `iq_kernels.cu` `down_ws_on()` | `per_dev = (... \|\| major == 5)` | staged down-ws rows |
| `qsa_pattn.cu` `sm6x_device()` | `cc == 6 \|\| cc == 5` | sm_52 用 sm6x prompt-attention 内核 |
| `prefill/gemm.cu` `dense_f32_on()` | `cc >= 52` | cublasSgemm dense projections |

另有编译必需的 `vhead_bitplane.cu` atomicAdd(double) CAS 回退（见官方 `m40-sm52-v029.patch`）。

## 四、复现编译

官方脚本自动探测工具链，不硬编码路径：

```bat
cd M40-optimization\m40-toolchain
set STRATA_ROOT=<本目录的 engine-source 上级>
build-q4lite-ninja.bat
```

需要 CUDA 12.x（13 已移除 Maxwell）+ MSVC 2022 Build Tools + CMake + Ninja。CMake 选项见 `build-q4lite-ninja.bat`：`STRATA_GEOMETRY=q4_lite`、`STRATA_NATIVE_EXPERTS=ON`、`STRATA_EXPERIMENTAL_SM60=ON`、`CMAKE_CUDA_ARCHITECTURES=52`。

## 五、启动（56 tok/s）

双击 `scripts\启动-GSQ-RCO-56tok-speedopt版.bat`，或：

```
configs\strata-gsq-rco-iq3_s-speedopt.json
```

该配置指向本目录 `engine-source\build-m40-perf\strata.exe`。**必须用 GSQ-RCO IQ3_S 模型**——mode-8 表针对 IQ 量化，abliterated 是 Q4_K 专家吃不到这个收益。

实测（GSQ-RCO IQ3_S，speedopt 引擎）：关思考 63 tok/s、开思考 56 tok/s、重复文本 70 tok/s、真正冷启动首请求（0 缓存）52 tok/s。warm-up 从标准引擎 12:164ms 降到 12:127ms。

### 思考档位（reasoning_effort）

Qwen4-35B-A3B 的模板只认四档（见控制端 `serve/qwen4_dialect.py`）：

| 模板值 | 含义 | 客户端可用写法 |
|---|---|---|
| `xhigh` | 超高（思考最长，模板默认值） | `xhigh` / `max` / `maximum` |
| `high` | 高 | `high` / `medium` |
| `low` | 低 | `low` |
| `off` | 关闭思考 | `off` / `none` / `minimal` / `disabled` / `false`，或 `enable_thinking: false` |

配置里 `"effort": "high"` 不是最高档；要"超高"用 `xhigh`（或在请求里传 `reasoning_effort: "xhigh"`/`"max"`）。注意思考越长会占用更多 decode token——追求 tok/s 时关思考最快。

### Swift-Heretic Cyber-Lora 模型（2026-12-21 加入）

`启动-Swift-Heretic-IQ3_S-speedopt.bat` → `configs/strata-swift-heretic-iq3_s-speedopt.json`。来源 HF `PurpleYoba/swift-qwen4-35b-a3b-heretic-cyber-lora-gsq-rco-iq3-s`，同为 GSQ-RCO IQ3_S，走 mode-8 表。它是 Swift（思考更短）+ Heretic（去拒答）+ Cyber-Frost LoRA（安全/工具/数学）。

- 仓库 87GB 只需下 2 个分片：00001 主权重（16.1GB）+ 00002 PLE/ngram 表（10.7GB）。MTP 头、router、embedding、tokenizer 与本地原版字节一致，可复用 `mtp-rt-blk40`。
- 本地处理：`qwen4_split_gguf.py` → `trunk40-swift-heretic-IQ3_S.gguf`，`iq_pack.py --compat-bf16` → `D:\models\packs\qwen4-35b-a3b-swift-heretic-iq3_s`（2.2GB）。
- 实测（speedopt 引擎）：开思考 53.7、关思考 61.8、重复文本 72.1 tok/s（草稿 94%）——比原版 GSQ-RCO 略快，因 Swift 思考更短、草稿接受率更高。warm-up `12:122ms`。
- 下载脚本 `scripts/download_model.py`（8 线程断点续传）保留作备用。

## 六、克隆后必读

- 引擎二进制 `build-m40-perf/strata.exe`（114MB）**不入库**（GitHub 单文件 100MB 限制）。克隆后按第四节本机编译，或从项目 Release 下载对应引擎；配置里的 `exe`/`cwd`/`lib_dirs` 指向本机绝对路径，换机器需相应修改。
- 实测日志（`logs/*.log`）同样不入库。

## 七、版本说明

- 官方 speedopt 引擎 build_id `v0.2.32-sm52-local`，SHA256 `9e13959e8a...`（125743104 字节）
- 本目录 `build-m40-perf\strata.exe` 是用导出的 v0.2.32 源码在本机编译的 speedopt 引擎（114MB）——与官方同源，本机编译环境 CUDA 12.9
- 控制端仍用 `D:\Program Files\Strata-M40\control`（引擎只替换 `exe`/`cwd`/`lib_dirs` 三个字段）
