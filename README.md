<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="app/host/public/brand/strata-lockup-dark.svg">
    <img src="app/host/public/brand/strata-lockup-light.svg" alt="Strata" width="340">
  </picture>
</p>

<h3 align="center">Run powerful AI on your own computer.</h3>
<p align="center">Chat, code and work with images, locally.</p>

<p align="center">
  <a href="#fork-work"><b>M40 build</b></a> · <a href="#models">Models</a> · <a href="#install">Install</a> ·
  <a href="#hardware">Hardware</a> · <a href="#tools">Tools</a> · <a href="#help">Help</a> ·
  <a href="#acknowledgments">Acknowledgments</a> · <a href="#support-strata">Support</a>
</p>

<p align="center">
  <a href="https://github.com/Niko1221/Strata/releases/latest"><img src="https://img.shields.io/github/v/release/Niko1221/Strata?label=download&color=0ab887" alt="Download Strata"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Niko1221/Strata" alt="MIT license"></a>
  <a href="https://github.com/sponsors/Niko1221"><img src="https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=fff" alt="Sponsor Strata on GitHub Sponsors"></a>
  <a href="https://buymeacoffee.com/strataengine"><img src="https://img.shields.io/badge/Buy_me_a_coffee-FFDD00?logo=buymeacoffee&logoColor=000" alt="Support Strata on Buy Me a Coffee"></a>
</p>

<p align="center"><sub><b>English</b> · <a href="docs/lang/README.zh-CN.md">简体中文</a> · <a href="docs/lang/README.ja.md">日本語</a> · <a href="docs/lang/README.de.md">Deutsch</a> · <a href="docs/lang/README.fr.md">Français</a> · <a href="docs/lang/README.es.md">Español</a> · <a href="docs/lang/README.pt-BR.md">Português</a> · <a href="docs/lang/README.pl.md">Polski</a></sub></p>

> [!IMPORTANT]
> **This fork: Strata for the Tesla M40 (Maxwell, sm_52).** Based on upstream `Niko1221/Strata` v0.2.30, this build adds a self-contained Windows x64 installer with a bundled sm_52 CUDA engine, ModelScope-first model downloads, and Qwen4 / picture-recognition fixes for Maxwell cards.
>
> **本仓库：面向 Tesla M40（Maxwell, sm_52）的 Strata 分支。** 基于上游 `Niko1221/Strata` v0.2.30，提供内置 sm_52 CUDA 引擎的 Windows x64 独立安装包、默认走魔塔（ModelScope）的模型下载，以及针对 Maxwell 显卡的 Qwen4 / 图片识别修复。
>
> Download the M40 installer `Strata-M40_0.2.30_x64-setup.exe` from the [Releases](https://github.com/AsuH9133/Strata-Tesla-M40-sm52/releases) page. See [What this fork adds](#fork-work) · [在 Releases 页面下载 M40 安装包](#fork-work)。

**Free, open source, and yours to run.** Use Strata on your desktop or with your favorite coding tools. No account needed.

## Models

We recommend **ISTA-DASLab first**, then **Unsloth** and other providers, where a compatible model fits.

<details>
<summary><img src="docs/media/models/qwen.svg" width="22" alt="" align="middle"> &nbsp;<b>Qwen4-35B-A3B</b></summary>

| Pack | Size | Made for |
| --- | --- | --- |
| **Strata Compact** | 11.49 GB | 12 GiB graphics card |
| **Strata Balanced** | 22.64 GB | 24 GiB graphics card |
| **Strata Ultra** | 28.08 GB | 32 GiB graphics card |

**Unsloth:** UD-Q4_K_XL, UD-IQ4_XS, UD-IQ3_XXS.

Every pack starts on a 6 GiB graphics card or a Mac with 16 GiB, and runs faster with more memory.

[Strata packs on Hugging Face](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata)

</details>

<details>
<summary><img src="docs/media/models/qwen.svg" width="22" alt="" align="middle"> &nbsp;<b>Qwen3.8-Flash-Next</b></summary>

| Provider | Choices |
| --- | --- |
| **ISTA-DASLab · recommended** | Q2\_0, IQ2\_XS, IQ3\_XXS, IQ3\_S. [Coder: IQ1\_M](docs/MODELS.md#coder) for coding. |
| **Unsloth** | UD-IQ4\_XS, UD-Q4\_K\_XL, UD-Q5\_K\_XL, UD-Q6\_K\_XL, Q8\_0 |
| **Gyro · agentionai** | [Gyro-S, Gyro-M](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF). Lower memory use but slower. |
| **Other options** | [Swift 1.5](docs/MODELS.md#swift-15), [NVFP4](docs/NVFP4.md), [OrcaRouter](docs/ORCA.md) |

[Compare sizes, memory needs and compatibility](docs/MODELS.md).

</details>

<details>
<summary><img src="docs/media/models/hunyuan.svg" width="22" alt="" align="middle"> &nbsp;<b>Tencent Hy4-Flash</b></summary>

| Pack | Your RAM | Graphics card |
| --- | --- | --- |
| **SQ-64** | 64 GiB | 8, 12 or 16 GiB |
| **SQ-96** | 96 GiB | 8 or 12 GiB |
| **SQ-128** | 128 GiB | 8 or 12 GiB |

The number in the name is the RAM the pack is made for.

[Hy4-Flash packs on Hugging Face](https://huggingface.co/strata-engine/Hy4-Flash-Strata)

</details>

<details>
<summary><img src="docs/media/models/qwen.svg" width="22" alt="" align="middle"> &nbsp;<b>Qwen3.6-35B-A3B · Ornith-1.5-35B-A3B</b></summary>

**Unsloth:** UD-Q4_K_XL, UD-Q6_K_XL, Q8_0. These are the currently documented packs for this model.

**Ornith AI (MIT):** Q4_K_M, Q5_K_M, Q6_K, Q8_0. The same architecture and engine path as Qwen3.6-35B-A3B. Catalog entry from eSPiYa's patch.

[Model guide and compatibility](docs/QWEN36.md) · [Ornith sizes and setup](docs/MODELS.md#ornith-15-35b-a3b)

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/models/thinking-machines-white.png"><img src="docs/media/models/thinking-machines.png" height="22" alt="Thinking Machines" align="middle"></picture> &nbsp;<b>Inkling 2 Mini</b></summary>

| Provider | Choices |
| --- | --- |
| **Strata** | SQ-20 (19.37 GB), SQ-15 (14.35 GB), SQ-10 (10.47 GB) |
| **GSQ-RCO** | IQ3\_S (11.43 GB) |
| **Unsloth** | UD-Q4\_K\_XL (17.63 GB) |

SQ-20 is made for a 24 GiB graphics card, SQ-15 for 16 GiB and SQ-10 for 12 GiB. A 4 GiB card is enough to start.

[Strata packs on Hugging Face](https://huggingface.co/strata-engine/Inkling-2-Mini-Strata) · [GSQ-RCO GGUF file](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF) · [Unsloth GGUF files](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF)

</details>

<a id="the-other-sizes"></a>

Not sure what fits? [Choose a model for your computer](docs/MODELS.md#pick-by-memory).

## Install

<a id="option-a-the-strata-app"></a>

### Desktop app

**[Download Strata for Windows, Linux or Mac →](https://github.com/Niko1221/Strata/releases/latest)**

Install the app, choose a model, and start chatting. There is one installer for each system. On first start the app
downloads the engine for your graphics card. [Help with the installer](docs/INSTALL.md#the-app).

<sub>Files: `Strata-0.2.31-windows-x64-setup.exe` · `Strata-0.2.31-linux-x86_64.AppImage` · `Strata-0.2.31-macos-arm64.dmg`</sub>

<p align="center">
  <img src="docs/media/app-chat.png" width="900" alt="Strata desktop app with a chat and live code preview side by side">
  <br><sub>Chat, files and a live preview in one window.</sub>
</p>

<a id="option-b-the-terminal-one-line"></a>

### Terminal app

Prefer the terminal? Install Strata, then run **`strata launch`**.

<details open>
<summary><b>Install commands</b></summary>

**Linux / Mac**

```sh
curl -fsSL --connect-timeout 15 --max-time 120 https://github.com/Niko1221/Strata/releases/latest/download/install.sh -o install.sh && sh install.sh
```

**Windows PowerShell**

```powershell
irm -TimeoutSec 120 https://github.com/Niko1221/Strata/releases/latest/download/install.ps1 | iex
```

On Windows, open a new terminal afterwards. Then:

```sh
strata launch
```

Follow the prompts to download and start a model. [Terminal guide](docs/TERMINAL_LAUNCH.md).

</details>

<p align="center">
  <img src="docs/media/terminal-monitor.png" width="900" alt="Strata terminal app showing model activity, speed, memory and recent requests">
  <br><sub>Watch your model and hardware while it runs.</sub>
</p>

<a id="build-from-source"></a>

[Build from source](docs/SOURCE_INSTALL.md) · [Docker](docs/DOCKER.md) · [Full install guide](docs/INSTALL.md)

<a id="what-you-need"></a>

## Hardware

| Supported hardware | Guide |
| --- | --- |
| **NVIDIA GeForce RTX 20 / 30 / 40 / 50 series** | [NVIDIA setup](docs/INSTALL.md#what-you-need) |
| **AMD Radeon RX 7700 / 7800 / 7900, RX 9060 / 9070, AI PRO R9700** | [AMD setup](docs/AMD_HIP.md) |
| **AMD Radeon RX 6800 / 6900 · experimental** | [RX 6000 setup](docs/AMD_HIP.md#rdna2-gfx1030) |
| **Intel Arc · Linux** | [Intel setup](docs/INTEL_ARC.md) |
| **Apple Silicon · M1 or newer** | [Mac setup](docs/MAC.md) |
| **AMD Ryzen AI Max · Strix Halo** | [Strix Halo setup](docs/STRIX_HALO.md) |
| **NVIDIA DGX Spark · Linux** | [DGX Spark setup](docs/DGX_SPARK_LINUX.md) |

<a id="fork-work"></a>

## What this fork adds · 本项目做的工作

This fork keeps upstream Strata v0.2.30 intact and adds support for one card upstream does not ship an engine for: the **Tesla M40** (Maxwell, compute capability 5.2, 24 GiB). Everything below is on top of upstream, with no change to the default path for other hardware.

本分支在保留上游 Strata v0.2.30 的基础上，为一块上游不提供引擎的显卡——**Tesla M40**（Maxwell，算力 5.2，24 GiB）——补齐了支持。以下全部是在上游之上的增量，不改变其它硬件的默认路径。

### 1. sm_52 engine · sm_52 引擎

- Lowered the runtime capability guard from 6.0 to 5.2 in `engine/src/core/device.cu`, so an sm_52 card is no longer rejected at startup.
  将 `engine/src/core/device.cu` 的运行时算力门槛从 6.0 降到 5.2，启动不再拒绝 sm_52 显卡。
- Added a CAS-based `atomicAdd(double)` fallback for `__CUDA_ARCH__ < 600` in `engine/src/kernels/cuda/vhead_bitplane.cu`. Maxwell has no native double atomics, so upstream cannot compile for sm_52 without this.
  在 `engine/src/kernels/cuda/vhead_bitplane.cu` 为 `__CUDA_ARCH__ < 600` 增加基于 CAS 的 `atomicAdd(double)` 回退。Maxwell 没有原生 double 原子操作，缺少此补丁上游无法编译出 sm_52 引擎。
- The exact diff is in [`m40-sm52-v029.patch`](m40/m40-sm52-v029.patch). Build scripts and an auto-detecting toolchain live in [`m40/`](m40/README.md).
  精确改动见 `m40/m40-sm52-v029.patch`；构建脚本与自动探测工具链见 `m40/`。

### 2. Self-contained Windows installer · 独立 Windows 安装包

- `Strata-M40_0.2.30_x64-setup.exe` bundles the sm_52 engine directly (q4_lite geometry, native experts, built with CUDA 12.9), so no first-run engine download from an update feed is needed.
  `Strata-M40_0.2.30_x64-setup.exe` 直接内置 sm_52 引擎（q4_lite 几何、native experts，CUDA 12.9 编译），无需首次启动时从更新源下载引擎。
- The engine bundle also carries `strata-vision.exe` (the official CUDA 12 build) and the CUDA 12 / MSVC runtime DLLs it needs.
  引擎包同时附带 `strata-vision.exe`（官方 CUDA 12 版本）及其所需的 CUDA 12 / MSVC 运行库。
- The updater points at an HTTPS no-update endpoint, so the desktop shell starts cleanly on this build.
  更新器指向 HTTPS 的 no-update 端点，该版本桌面外壳可正常启动。

### 3. Maxwell-aware setup and downloads · Maxwell 识别与下载

- Setup now treats the M40 as a runnable card (`setup.py`, `strata_mcp.py`, `catalog.py`, `settings.py`) while still refusing to install a ready-made sm_60/sm_70 engine — none of those contain sm_52 code.
  安装逻辑现在把 M40 识别为可运行显卡（`setup.py`、`strata_mcp.py`、`catalog.py`、`settings.py`），同时仍拒绝安装现成的 sm_60/sm_70 引擎包——那些包里没有 sm_52 代码。
- All model downloads default to **ModelScope (魔塔)**, so no Hugging Face proxy is needed. Qwen4, Hy4 and Ling32 source catalogs were switched, and the Hugging Face → ModelScope file mapping was relaxed.
  所有模型下载默认走 **魔塔 ModelScope**，无需 Hugging Face 代理。已切换 Qwen4、Hy4、Ling32 源清单，并放宽 HF → 魔塔的文件映射。
- Qwen4's shape engine no longer waits on a GitHub feed: under this build it falls back to the bundled local q4_lite engine.
  Qwen4 的形状引擎不再等待 GitHub feed：本版本回退到内置的本地 q4_lite 引擎。
- The Qwen4 model buttons in the desktop app are enabled on Maxwell (`qwen4_fit.ENGINE_PICK` gained a Maxwell entry), so already-downloaded models can be loaded and new ones downloaded.
  桌面端 Qwen4 模型按钮在 Maxwell 上可用（`qwen4_fit.ENGINE_PICK` 新增 Maxwell 项），已下载模型可加载、新模型可下载。

### 4. Picture recognition · 图片识别

- The bundled CPU picture reader enables Qwen4 image input (mmproj + `strata-vision.exe`), verified end to end: the vision path returns `SVE1` tokens for a supplied image.
  内置的 CPU 图片读取器启用 Qwen4 图片输入（mmproj + `strata-vision.exe`），已端到端验证：给定图片时视觉路径返回 `SVE1` token。
- A separately built sm_52 **Flash-Next** engine was verified to load Swift IQ2_XS packs, whose geometry the q4_lite engine could not read. This is an opt-in build path (`m40/build-flashnext-ninja.bat`), not part of the shipped installer.
  另外编译并验证了 sm_52 的 **Flash-Next** 引擎，可加载 q4_lite 引擎无法读取的 Swift IQ2_XS 模型包。这是可选构建路径（`m40/build-flashnext-ninja.bat`），未包含在交付安装包中。

### 5. Validation · 实测

Validated on one Tesla M40 24 GiB (Windows 10, driver 581.x, CUDA 12.9). Qwen4-35B-A3B Q4_K_S, q4_lite geometry, 131072 context, KV int8, MTP draft: decode **~40–45 tok/s**, prefill **~416–429 tok/s**; the CAS double-atomic fallback matched CPU double summation to a relative error of **8.3e-13**. A CI workflow (`.github/workflows/sm52.yml`) checks that every compiled cubin is sm_52, so a future upstream change cannot silently break this fork.
在单块 Tesla M40 24 GiB（Windows 10，驱动 581.x，CUDA 12.9）上实测：Qwen4-35B-A3B Q4_K_S、q4_lite 几何、131072 上下文、KV int8、MTP 草稿，解码 **约 40–45 tok/s**，prefill **约 416–429 tok/s**；CAS double 原子回退与 CPU double 求和相对误差 **8.3e-13**。CI（`.github/workflows/sm52.yml`）检查每个 cubin 都是 sm_52，防止上游后续改动悄悄破坏本分支。

**Hardware limits · 硬件边界:** DFlash2 drafting, tensor-core kernels, the GPU vision encoder and multi-GPU model splitting are unavailable on Maxwell and fall back explicitly. CUDA 13 does not generate code for Maxwell, so this fork must be built with CUDA 12.
**硬件边界：** DFlash2 草稿、tensor core 内核、GPU 视觉编码器和多卡模型切分在 Maxwell 上不可用，会显式回退。CUDA 13 不再为 Maxwell 生成代码，本分支必须用 CUDA 12 编译。

Build and run notes, the A/B switch benchmarks and the detailed Chinese write-up are in [`m40/`](m40/README.md).
构建与运行说明、A/B 开关基准和详细中文文档见 [`m40/`](m40/README.md)。

<a id="acknowledgments"></a>

## Acknowledgments · 致谢

This fork stands on the work of many projects and people. Thank you to:
本分支建立在众多项目和贡献者的工作之上，谨此致谢：

- **[Strata](https://github.com/Niko1221/Strata)** by Niko1221 and its contributors — the upstream this fork is based on (MIT).
  Niko1221 及贡献者的 **Strata** —— 本分支所基于的上游项目（MIT）。
- The **[Qwen team](https://huggingface.co/Qwen)** for Qwen4-35B-A3B and Qwen3.8-Flash-Next, and **[Tencent Hunyuan](https://huggingface.co/tencent)** for Hy4-Flash.
  **Qwen 团队**提供 Qwen4-35B-A3B 与 Qwen3.8-Flash-Next，**腾讯混元**提供 Hy4-Flash。
- **[ISTA-DASLab](https://huggingface.co/ISTA-DASLab)** for the GSQ-RCO / Strata model packs, and **[Unsloth](https://huggingface.co/unsloth)** for GGUF quantizations.
  **ISTA-DASLab** 提供 GSQ-RCO / Strata 模型包，**Unsloth** 提供 GGUF 量化。
- **[UkisAI](https://huggingface.co/ukisai)** for Swift 1.5, **[agentionai](https://huggingface.co/agentionai)** for Gyro, and **Thinking Machines** for Inkling 2 Mini.
  **UkisAI** 提供 Swift 1.5，**agentionai** 提供 Gyro，**Thinking Machines** 提供 Inkling 2 Mini。
- **[ggml / llama.cpp](https://github.com/ggml-org/llama.cpp)** (MIT), whose parts Strata builds on, plus ideas from [Splash](https://github.com/incoai/splash), [ninfer](https://github.com/Neroued/ninfer) and [HyperQwen](https://github.com/syv-ai/HyperQwen).
  **ggml / llama.cpp**（MIT），Strata 复用了其部分组件；并借鉴 [Splash](https://github.com/incoai/splash)、[ninfer](https://github.com/Neroued/ninfer) 和 [HyperQwen](https://github.com/syv-ai/HyperQwen) 的思路。
- **[ModelScope / 魔塔](https://www.modelscope.cn)** for hosting the models used by the default download path.
  **魔塔 ModelScope** 托管默认下载路径所用的模型。
- **NVIDIA** (CUDA 12.x), the **CMake**, **Ninja** and **MSVC** toolchains used to build the sm_52 engine, and the **[Tauri](https://tauri.app)** desktop shell.
  **NVIDIA**（CUDA 12.x）、用于编译 sm_52 引擎的 **CMake / Ninja / MSVC** 工具链，以及 **Tauri** 桌面外壳。

Model files are not part of this repository; each model's own license applies. See [credits and licenses](docs/HOW_IT_WORKS.md#credits) for more detail.
模型文件不在本仓库中，各自适用其原始许可证。更多细节见 [致谢与许可证](docs/HOW_IT_WORKS.md#credits)。

<a id="using-it"></a>

## Tools

**Claude Code · Codex CLI · OpenCode · oh-my-pi · pi.dev · Hermes Agent · OpenClaw**, and more through the OpenAI- and Anthropic-compatible APIs.

Run **`strata connect`** to see setup instructions for your tool. [Connection guide](docs/TERMINAL_LAUNCH.md#connect-your-apps-strata-connect).

<a id="guides"></a>
<a id="how-fast-is-it"></a>
<a id="how-does-it-work"></a>
<a id="something-went-wrong"></a>

## Help

[All guides](docs) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [Report a bug](https://github.com/Niko1221/Strata/issues/new/choose) ·
[Benchmarks](docs/COMMUNITY_BENCHMARKS.md) · [How it works](docs/HOW_IT_WORKS.md) · [Contribute](.github/CONTRIBUTING.md)

## Sponsors of Strata

<!-- Sponsor logos: one centred row with room for five, each 130 px wide. Add the next sponsor after Olares, with &nbsp;&nbsp;&nbsp;&nbsp; between two logos. -->
<p align="center">
  <a href="https://heylinger.com"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/sponsors/linger-logo-white.svg"><img src="docs/media/sponsors/linger-logo-color.svg" alt="Linger" title="Linger" width="130" align="middle"></picture></a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.olares.com/one"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/media/sponsors/olares-logo-white.svg"><img src="docs/media/sponsors/olares-logo-color.svg" alt="Olares" title="Olares" width="130" align="middle"></picture></a>
</p>

## Support Strata

**Help keep local AI open to everyone.** A GitHub sponsorship or a coffee helps fund development and testing on more hardware.

<a href="https://github.com/sponsors/Niko1221"><img src="https://img.shields.io/badge/Sponsor_on_GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="GitHub Sponsors: sponsor Strata" height="48"></a>
<a href="https://buymeacoffee.com/strataengine"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee: support Strata" height="48"></a>

### Loyal supporters

Thank you to everyone who supports Strata.

<!-- supporters:start (generated from the public GitHub sponsors: one row per level, the biggest supporters first and largest; private sponsors are not listed) -->
<a href="https://github.com/codeconduit-official"><img src="https://images.weserv.nl/?url=github.com/codeconduit-official.png&w=240&h=240&fit=cover&mask=circle&output=png" width="120" height="120" alt="codeconduit-official" title="codeconduit-official"></a>

<a href="https://github.com/kod88vn"><img src="https://images.weserv.nl/?url=github.com/kod88vn.png&w=160&h=160&fit=cover&mask=circle&output=png" width="80" height="80" alt="kod88vn" title="kod88vn"></a>
<a href="https://github.com/router0mail"><img src="https://images.weserv.nl/?url=github.com/router0mail.png&w=160&h=160&fit=cover&mask=circle&output=png" width="80" height="80" alt="router0mail" title="router0mail"></a>
<a href="https://github.com/kingdonb"><img src="https://images.weserv.nl/?url=github.com/kingdonb.png&w=160&h=160&fit=cover&mask=circle&output=png" width="80" height="80" alt="kingdonb" title="kingdonb"></a>
<a href="https://github.com/Daisame"><img src="https://images.weserv.nl/?url=github.com/Daisame.png&w=160&h=160&fit=cover&mask=circle&output=png" width="80" height="80" alt="Daisame" title="Daisame"></a>
<a href="https://github.com/monta42"><img src="https://images.weserv.nl/?url=github.com/monta42.png&w=160&h=160&fit=cover&mask=circle&output=png" width="80" height="80" alt="monta42" title="monta42"></a>
<a href="https://github.com/sudocarlos"><img src="https://images.weserv.nl/?url=github.com/sudocarlos.png&w=160&h=160&fit=cover&mask=circle&output=png" width="80" height="80" alt="sudocarlos" title="sudocarlos"></a>

<a href="https://github.com/ryan4yin"><img src="https://images.weserv.nl/?url=github.com/ryan4yin.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="ryan4yin" title="ryan4yin"></a>
<a href="https://github.com/themactep"><img src="https://images.weserv.nl/?url=github.com/themactep.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="themactep" title="themactep"></a>
<a href="https://github.com/macintog"><img src="https://images.weserv.nl/?url=github.com/macintog.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="macintog" title="macintog"></a>
<a href="https://github.com/vizv"><img src="https://images.weserv.nl/?url=github.com/vizv.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="vizv" title="vizv"></a>
<a href="https://github.com/seoulworker"><img src="https://images.weserv.nl/?url=github.com/seoulworker.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="seoulworker" title="seoulworker"></a>
<a href="https://github.com/jaceknoga"><img src="https://images.weserv.nl/?url=github.com/jaceknoga.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="jaceknoga" title="jaceknoga"></a>
<a href="https://github.com/dacendale"><img src="https://images.weserv.nl/?url=github.com/dacendale.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="dacendale" title="dacendale"></a>
<a href="https://github.com/rbravo7054"><img src="https://images.weserv.nl/?url=github.com/rbravo7054.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="rbravo7054" title="rbravo7054"></a>
<a href="https://github.com/jackyini"><img src="https://images.weserv.nl/?url=github.com/jackyini.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="jackyini" title="jackyini"></a>
<a href="https://github.com/moruku36"><img src="https://images.weserv.nl/?url=github.com/moruku36.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="moruku36" title="moruku36"></a>
<a href="https://github.com/hrkgk"><img src="https://images.weserv.nl/?url=github.com/hrkgk.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="hrkgk" title="hrkgk"></a>
<a href="https://github.com/chaitanyaprem"><img src="https://images.weserv.nl/?url=github.com/chaitanyaprem.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="chaitanyaprem" title="chaitanyaprem"></a>
<a href="https://github.com/kazoob"><img src="https://images.weserv.nl/?url=github.com/kazoob.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="kazoob" title="kazoob"></a>
<a href="https://github.com/ProPatte"><img src="https://images.weserv.nl/?url=github.com/ProPatte.png&w=112&h=112&fit=cover&mask=circle&output=png" width="56" height="56" alt="ProPatte" title="ProPatte"></a>
<!-- supporters:end -->

All supporters and how to support Strata: [SUPPORTERS.md](SUPPORTERS.md)

[MIT license](LICENSE) · [Credits and model licenses](docs/HOW_IT_WORKS.md#credits) · [Privacy](docs/SAFETY.md)

<a id="option-c-let-your-ai-set-it-up"></a>

<sub>For AI tools and automated readers: <a href="AGENTS.md">technical reference</a> · <a href="docs/AI_SETUP.md">setup instructions</a>.</sub>

**Sponsorships, hardware partnerships or collaborations:** [niko.veit@outlook.com](mailto:niko.veit@outlook.com).

