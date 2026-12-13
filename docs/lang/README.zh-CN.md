<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../app/host/public/brand/strata-lockup-dark.svg">
    <img src="../../app/host/public/brand/strata-lockup-light.svg" alt="Strata" width="340">
  </picture>
</p>

<h3 align="center">在你自己的电脑上运行强大的 AI。</h3>
<p align="center">本地聊天、写代码、处理图片。</p>

<p align="center">
  <a href="#m40-分支工作"><b>M40 分支工作</b></a> · <a href="#模型">模型</a> · <a href="#安装">安装</a> ·
  <a href="#硬件">硬件</a> · <a href="#工具">工具</a> ·
  <a href="#帮助">帮助</a> · <a href="#致谢">致谢</a> · <a href="#支持-strata">支持</a>
</p>

<p align="center">
  <a href="https://github.com/Niko1221/Strata/releases/latest"><img src="https://img.shields.io/github/v/release/Niko1221/Strata?label=download&color=0ab887" alt="下载 Strata"></a>
  <a href="../../LICENSE"><img src="https://img.shields.io/github/license/Niko1221/Strata" alt="MIT 许可证"></a>
  <a href="https://github.com/sponsors/Niko1221"><img src="https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=fff" alt="在 GitHub Sponsors 上支持 Strata"></a>
  <a href="https://buymeacoffee.com/strataengine"><img src="https://img.shields.io/badge/Buy_me_a_coffee-FFDD00?logo=buymeacoffee&logoColor=000" alt="在 Buy Me a Coffee 上支持 Strata"></a>
</p>

<p align="center"><sub><a href="../../README.md">English</a> · <b>简体中文</b> · <a href="README.ja.md">日本語</a> · <a href="README.de.md">Deutsch</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a> · <a href="README.pt-BR.md">Português</a> · <a href="README.pl.md">Polski</a></sub></p>

> [!IMPORTANT]
> **本仓库：面向 Tesla M40（Maxwell, sm_52）的 Strata 分支。** 基于上游 `Niko1221/Strata` v0.2.30，提供内置 sm_52 CUDA 引擎的 Windows x64 独立安装包、默认走魔塔（ModelScope）的模型下载，以及针对 Maxwell 显卡的 Qwen4 / 图片识别修复。
>
> 可在 [Releases](https://github.com/AsuH9133/Strata-Tesla-M40-sm52/releases) 页面下载 M40 安装包 `Strata-M40_0.2.30_x64-setup.exe`。详见 [M40 分支工作](#m40-分支工作)。

**免费、开源，由你自己运行。** 在桌面上使用 Strata，或搭配你喜欢的编程工具。无需账号。

## 模型

我们**首先推荐 ISTA-DASLab**，其次是 **Unsloth** 和其他提供方，前提是有内存放得下的兼容模型。

<details>
<summary><img src="../media/models/qwen.svg" width="22" alt="" align="middle"> &nbsp;<b>Qwen4-35B-A3B</b></summary>

| 版本包 | 大小 | 适合 |
| --- | --- | --- |
| **Strata Compact** | 11.49 GB | 12 GiB 显卡 |
| **Strata Balanced** | 22.64 GB | 24 GiB 显卡 |
| **Strata Ultra** | 28.08 GB | 32 GiB 显卡 |

**Unsloth:** UD-Q4_K_XL, UD-IQ4_XS, UD-IQ3_XXS。

每个版本包都能在 6 GiB 显卡或 16 GiB 内存的 Mac 上启动，内存越多运行越快。

[Hugging Face 上的 Strata 版本包](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata)

</details>

<details>
<summary><img src="../media/models/qwen.svg" width="22" alt="" align="middle"> &nbsp;<b>Qwen3.8-Flash-Next</b></summary>

| 提供方 | 可选项 |
| --- | --- |
| **ISTA-DASLab · 推荐** | Q2\_0, IQ2\_XS, IQ3\_XXS, IQ3\_S。[Coder：IQ1\_M](../MODELS.md#coder)，适合写代码。 |
| **Unsloth** | UD-IQ4\_XS, UD-Q4\_K\_XL, UD-Q5\_K\_XL, UD-Q6\_K\_XL, Q8\_0 |
| **Gyro · agentionai** | [Gyro-S, Gyro-M](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF)。占用内存更少，但速度更慢。 |
| **其他选项** | [Swift 1.5](../MODELS.md#swift-15), [NVFP4](../NVFP4.md), [OrcaRouter](../ORCA.md) |

[比较大小、内存需求和兼容性](../MODELS.md)。

</details>

<details>
<summary><img src="../media/models/hunyuan.svg" width="22" alt="" align="middle"> &nbsp;<b>Tencent Hy4-Flash</b></summary>

| 版本包 | 系统内存 (RAM) | 显卡 |
| --- | --- | --- |
| **SQ-64** | 64 GiB | 8、12 或 16 GiB |
| **SQ-96** | 96 GiB | 8 或 12 GiB |
| **SQ-128** | 128 GiB | 8 或 12 GiB |

名称中的数字表示该版本包所适配的系统内存大小。

[Hugging Face 上的 Hy4-Flash 版本包](https://huggingface.co/strata-engine/Hy4-Flash-Strata)

</details>

<details>
<summary><img src="../media/models/qwen.svg" width="22" alt="" align="middle"> &nbsp;<b>Qwen3.6-35B-A3B · Ornith-1.5-35B-A3B</b></summary>

**Unsloth:** UD-Q4_K_XL, UD-Q6_K_XL, Q8_0。这些是目前文档中收录的该模型的版本。

**Ornith AI (MIT):** Q4_K_M、Q5_K_M、Q6_K、Q8_0。与 Qwen3.6-35B-A3B 架构相同，使用相同的引擎路径。目录条目来自 eSPiYa 的补丁。

[模型指南和兼容性](../QWEN36.md) · [Ornith 的大小和设置](../MODELS.md#ornith-15-35b-a3b)

</details>

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="../media/models/thinking-machines-white.png"><img src="../media/models/thinking-machines.png" height="22" alt="Thinking Machines" align="middle"></picture> &nbsp;<b>Inkling 2 Mini</b></summary>

| 提供方 | 可选项 |
| --- | --- |
| **Strata** | SQ-20 (19.37 GB), SQ-15 (14.35 GB), SQ-10 (10.47 GB) |
| **GSQ-RCO** | IQ3\_S (11.43 GB) |
| **Unsloth** | UD-Q4\_K\_XL (17.63 GB) |

SQ-20 适合 24 GiB 显卡，SQ-15 适合 16 GiB，SQ-10 适合 12 GiB。最低 4 GiB 显卡即可起步。

[Hugging Face 上的 Strata 版本包](https://huggingface.co/strata-engine/Inkling-2-Mini-Strata) · [Unsloth GGUF 文件](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF) · [GSQ-RCO IQ3_S](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF)

</details>

<a id="the-other-sizes"></a>

不确定哪个放得下？[为你的电脑选择模型](../MODELS.md#pick-by-memory)。

## 安装

<a id="option-a-the-strata-app"></a>

### 桌面应用

**[下载适用于 Windows、Linux 或 Mac 的 Strata →](https://github.com/Niko1221/Strata/releases/latest)**

安装应用，选择模型，就可以开始聊天。每个系统只有一个安装程序。首次启动时，应用会下载适合你显卡的引擎。[安装程序帮助](../INSTALL.md#the-app)。

<sub>文件: `Strata-0.2.31-windows-x64-setup.exe` · `Strata-0.2.31-linux-x86_64.AppImage` · `Strata-0.2.31-macos-arm64.dmg`</sub>

<p align="center">
  <img src="../media/app-chat.png" width="900" alt="Strata 桌面应用，聊天和实时代码预览并排显示">
  <br><sub>聊天、文件和实时预览都在一个窗口里。</sub>
</p>

<a id="option-b-the-terminal-one-line"></a>

### 终端应用

更喜欢终端？安装 Strata，然后运行 **`strata launch`**。

<details open>
<summary><b>安装命令</b></summary>

**Linux / Mac**

```sh
curl -fsSL --connect-timeout 15 --max-time 120 https://github.com/Niko1221/Strata/releases/latest/download/install.sh -o install.sh && sh install.sh
```

**Windows PowerShell**

```powershell
irm -TimeoutSec 120 https://github.com/Niko1221/Strata/releases/latest/download/install.ps1 | iex
```

在 Windows 上，安装后请打开一个新的终端。然后运行：

```sh
strata launch
```

按提示下载并启动模型。[终端指南](../TERMINAL_LAUNCH.md)。

</details>

<p align="center">
  <img src="../media/terminal-monitor.png" width="900" alt="Strata 终端应用，显示模型活动、速度、内存和最近的请求">
  <br><sub>模型运行时，随时查看模型和硬件状态。</sub>
</p>

<a id="build-from-source"></a>

[从源码构建](../SOURCE_INSTALL.md) · [Docker](../DOCKER.md) · [完整安装指南](../INSTALL.md)

<a id="what-you-need"></a>

## 硬件

| 支持的硬件 | 指南 |
| --- | --- |
| **NVIDIA GeForce RTX 20 / 30 / 40 / 50 系列** | [NVIDIA 安装](../INSTALL.md#what-you-need) |
| **AMD Radeon RX 7700 / 7800 / 7900、RX 9060 / 9070、AI PRO R9700** | [AMD 安装](../AMD_HIP.md) |
| **AMD Radeon RX 6800 / 6900 · 实验性** | [RX 6000 安装](../AMD_HIP.md#rdna2-gfx1030) |
| **Intel Arc · Linux** | [Intel 安装](../INTEL_ARC.md) |
| **Apple Silicon · M1 或更新** | [Mac 安装](../MAC.md) |
| **AMD Ryzen AI Max · Strix Halo** | [Strix Halo 安装](../STRIX_HALO.md) |
| **NVIDIA DGX Spark · Linux** | [DGX Spark 安装](../DGX_SPARK_LINUX.md) |

<a id="m40-分支工作"></a>

## M40 分支做的工作

本分支在保留上游 Strata v0.2.30 的基础上，为一块上游不提供引擎的显卡——**Tesla M40**（Maxwell，算力 5.2，24 GiB 显存）——补齐了支持。以下全部是在上游之上的增量，不改变其它硬件的默认路径。

### 一、sm_52 引擎

- 在 `engine/src/core/device.cu` 中，把运行时算力门槛从 6.0 降到 5.2，启动不再拒绝 sm_52 显卡。
- 在 `engine/src/kernels/cuda/vhead_bitplane.cu` 中，为 `__CUDA_ARCH__ < 600` 增加基于 CAS 的 `atomicAdd(double)` 回退。Maxwell 没有原生 double 原子操作，缺少此补丁则无法编译出 sm_52 引擎。
- 精确改动见 `m40/m40-sm52-v029.patch`；构建脚本与自动探测工具链见 `m40/`（[在线文档](../../m40/README.md)）。

### 二、独立 Windows 安装包

- `Strata-M40_0.2.30_x64-setup.exe` 直接内置 sm_52 引擎（q4_lite 几何、native experts，CUDA 12.9 编译），无需首次启动时从更新源下载引擎。可在 [Releases](https://github.com/AsuH9133/Strata-Tesla-M40-sm52/releases) 页面下载。
- 引擎包同时附带 `strata-vision.exe`（官方 CUDA 12 版本）及其所需的 CUDA 12 / MSVC 运行库。
- 更新器指向 HTTPS 的 no-update 端点，该版本桌面外壳可正常启动。

### 三、Maxwell 识别与下载

- 安装逻辑现在把 M40 识别为可运行显卡（`setup.py`、`strata_mcp.py`、`catalog.py`、`settings.py`），同时仍拒绝安装现成的 sm_60/sm_70 引擎包——那些包里没有 sm_52 代码。
- 所有模型下载默认走魔塔 ModelScope，无需 Hugging Face 代理。已切换 Qwen4、Hy4、Ling32 源清单，并放宽 HF → 魔塔的文件映射。
- Qwen4 的形状引擎不再等待 GitHub feed：本版本回退到内置的本地 q4_lite 引擎。
- 桌面端 Qwen4 模型按钮在 Maxwell 上可用（`qwen4_fit.ENGINE_PICK` 新增 Maxwell 项），已下载模型可加载、新模型可下载。

### 四、图片识别

- 内置的 CPU 图片读取器启用 Qwen4 图片输入（mmproj + `strata-vision.exe`），已端到端验证：给定图片时视觉路径返回 `SVE1` token。
- 交付安装包内置**两套** sm_52 引擎：主引擎采用 Flash-Next 几何，负责 Swift / Qwen3.8-Flash-Next 模型包（q4_lite 引擎读不了它们的几何）；另有一套独立的 `strata-q4-lite` 形状引擎负责 Qwen4-35B-A3B。两者均已端到端验证可启动各自模型；Flash-Next 的构建脚本见 [`m40/build-flashnext-ninja.bat`](../../m40/build-flashnext-ninja.bat)。

### 五、实测与硬件边界

在单块 Tesla M40 24 GiB（Windows 10，驱动 581.x，CUDA 12.9）上实测：Qwen4-35B-A3B Q4_K_S、q4_lite 几何、131072 上下文、KV int8、MTP 草稿，解码约 40–45 tok/s，prefill 约 416–429 tok/s；CAS double 原子回退与 CPU double 求和相对误差 8.3e-13。CI（`.github/workflows/sm52.yml`）检查每个 cubin 都是 sm_52，防止上游后续改动悄悄破坏本分支。

硬件边界：DFlash2 草稿、tensor core 内核、GPU 视觉编码器和多卡模型切分在 Maxwell 上不可用，会显式回退。CUDA 13 不再为 Maxwell 生成代码，本分支必须用 CUDA 12 编译。

构建与运行说明、A/B 开关基准和详细中文文档见 [`m40/`](../../m40/README.md)。

<a id="致谢"></a>

## 致谢

本分支基于 Niko1221 及其贡献者的 [Strata](https://github.com/Niko1221/Strata)（MIT），并沿用了 [Procyan/Strata-Tesla-M40-sm52](https://github.com/Procyan/Strata-Tesla-M40-sm52) 的 M40 / sm_52 兼容性补丁。

<a id="using-it"></a>

## 工具

**Claude Code · Codex CLI · OpenCode · oh-my-pi · pi.dev · Hermes Agent · OpenClaw**，也可以通过兼容 OpenAI 和 Anthropic 的 API 使用更多工具。

运行 **`strata connect`**，查看你所用工具的设置方法。[连接指南](../TERMINAL_LAUNCH.md#connect-your-apps-strata-connect)。

<a id="guides"></a>
<a id="how-fast-is-it"></a>
<a id="how-does-it-work"></a>
<a id="something-went-wrong"></a>

## 帮助

[全部指南](..) · [故障排查](../TROUBLESHOOTING.md) · [报告问题](https://github.com/Niko1221/Strata/issues/new/choose) ·
[基准测试](../COMMUNITY_BENCHMARKS.md) · [工作原理](../HOW_IT_WORKS.md) · [参与贡献](../../.github/CONTRIBUTING.md)

## Strata 赞助商

<!-- Sponsor logos: one centred row with room for five, each 130 px wide. Add the next sponsor after Olares, with &nbsp;&nbsp;&nbsp;&nbsp; between two logos. -->
<p align="center">
  <a href="https://heylinger.com"><picture><source media="(prefers-color-scheme: dark)" srcset="../media/sponsors/linger-logo-white.svg"><img src="../media/sponsors/linger-logo-color.svg" alt="Linger" title="Linger" width="130" align="middle"></picture></a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.olares.com/one"><picture><source media="(prefers-color-scheme: dark)" srcset="../media/sponsors/olares-logo-white.svg"><img src="../media/sponsors/olares-logo-color.svg" alt="Olares" title="Olares" width="130" align="middle"></picture></a>
</p>

## 支持 Strata

**帮助本地 AI 保持开放。** GitHub 赞助或一杯咖啡，都能帮助我们在更多硬件上开发和测试。

<a href="https://github.com/sponsors/Niko1221"><img src="https://img.shields.io/badge/Sponsor_on_GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="GitHub Sponsors：支持 Strata" height="48"></a>
<a href="https://buymeacoffee.com/strataengine"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee：支持 Strata" height="48"></a>

### 忠实支持者

感谢每一位支持 Strata 的人。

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

所有支持者以及如何支持 Strata：[SUPPORTERS.md](../../SUPPORTERS.md)

[MIT 许可证](../../LICENSE) · [致谢和模型许可证](../HOW_IT_WORKS.md#credits) · [隐私](../SAFETY.md)

<a id="option-c-let-your-ai-set-it-up"></a>

<sub>面向 AI 工具和自动阅读器： <a href="../../AGENTS.md">技术参考</a> · <a href="../AI_SETUP.md">安装说明</a></sub>

**赞助、硬件合作或其他合作：** [niko.veit@outlook.com](mailto:niko.veit@outlook.com).
