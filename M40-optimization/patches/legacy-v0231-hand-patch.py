"""Apply M40 sm_52 performance patches to Strata v0.2.31 source.

1. runtime arch floor 60 -> 52 (device.cu)
2. STRATA_EXPERT_NIBBLE gate: allow sm_52 (generate.cpp)
3. STRATA_DOWN_WS gate: allow sm_52 (iq_kernels.cu)
Backs up each file to .orig before editing. Idempotent.
"""
from pathlib import Path

ROOT = Path(__file__).parent


def patch(rel, old, new, label):
    p = ROOT / rel
    txt = p.read_text(encoding="utf-8")
    if new in txt:
        print(f"[skip] {label}: already applied")
        return
    if old not in txt:
        print(f"[FAIL] {label}: pattern not found")
        return
    bak = p.with_suffix(p.suffix + ".orig")
    if not bak.exists():
        bak.write_text(txt, encoding="utf-8")
    p.write_text(txt.replace(old, new, 1), encoding="utf-8")
    print(f"[ok] {label}")


patch(
    "engine/src/core/device.cu",
    "    constexpr int kMinCc = 60;\n"
    '    const char* const kNeed = "6.0 or newer (this is the experimental Pascal / Volta build)";',
    "    constexpr int kMinCc = 52;\n"
    '    const char* const kNeed = "5.2 or newer (experimental Maxwell / Pascal / Volta build)";',
    "device.cu: arch floor 60->52",
)

patch(
    "engine/src/program/generate.cpp",
    "        if (p.major != 6 || p.minor != 0)\n"
    '            return "CUDA" + std::to_string(d) + " (" + p.name + ") is compute capability " + std::to_string(p.major) + "." +\n'
    '                   std::to_string(p.minor) + ": the 4-bit slots are for compute capability 6.0 (GP100) only";',
    "        const int cc = p.major * 10 + p.minor;\n"
    "        if (cc != 60 && cc != 52)\n"
    '            return "CUDA" + std::to_string(d) + " (" + p.name + ") is compute capability " + std::to_string(p.major) + "." +\n'
    '                   std::to_string(p.minor) + ": the 4-bit slots are for compute capability 6.0 (GP100) or 5.2 (Maxwell) only";',
    "generate.cpp: nibble gate allow sm_52",
)

patch(
    "engine/src/kernels/cuda/iq_kernels.cu",
    "        per_dev[dev] = major == 6 && minor == 0 ? 2 : 1;",
    "        per_dev[dev] = (major == 6 && minor == 0) || (major == 5 && minor == 2) ? 2 : 1;",
    "iq_kernels.cu: down_ws gate allow sm_52",
)
