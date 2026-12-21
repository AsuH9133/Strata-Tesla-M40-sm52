#!/usr/bin/env python3
"""Turn a run-config template into a profile this computer can start, so no profile in this repository names a drive.

A template is the JSON `strata serve --profile` takes, with `${NAME}` (or `${NAME:-fallback}`) where a path belongs:

    {"exe": "${ROOT}/build-q4lite-ninja/strata.exe",
     "args": ["--pack", "${MODEL}/pack-Q4KS", ...],
     "cwd": "${ROOT}", ...}

Values come from, in this order: `--set NAME=VALUE`, the environment, and the built-in names below.  A name nothing answers is an error
(the profile would start and fail at the first missing file, which is a worse way to learn about it).

Built-in names
    ROOT        the checkout (--root, else the folder holding this script's m40/, else the current folder)
    BUILD       ${ROOT}/build-q4lite-ninja          (STRATA_BUILD_DIR overrides)
    DATA        ${ROOT}/Strata-data                 (STRATA_DATA overrides)
    MODEL       ${DATA}/models/Qwen4-Q4K_S          (STRATA_MODEL overrides)
    CUDA_BIN    the CUDA 12 toolkit's bin folder    (CUDA_HOME / CUDA_PATH, else the newest default install)
    PLE_GGUF    the Qwen4-35B-A3B Q4_K_S GGUF the PLE rows are read from: $STRATA_PLE_GGUF, else searched under ${DATA}, a Hugging
                Face cache (HF_HOME, HUGGINGFACE_HUB_CACHE, %USERPROFILE%\\.cache\\huggingface), and ${DATA}'s sibling
                models\\hub; a cache outside all of those is this machine's own fact, so name it in STRATA_PLE_GGUF

Usage
    python make_profile.py TEMPLATE.json OUT.json --root <checkout> [--set NAME=VALUE]... [--print] [--allow-missing]

`--print` writes the profile to stdout instead of a file; `--allow-missing` keeps unresolved or absent paths and prints a warning for
each (for a machine that will fetch the files later).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}")


def default_cuda_bin() -> str:
    """The bin folder of the CUDA toolkit to link against: CUDA_HOME / CUDA_PATH, else the newest v* folder of the default install."""
    for name in ("CUDA_HOME", "CUDA_PATH"):
        home = os.environ.get(name)
        if home and (Path(home) / "bin" / "nvcc.exe").is_file():
            return str(Path(home) / "bin")
    base = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "NVIDIA GPU Computing Toolkit" / "CUDA"
    versions = sorted((p for p in base.glob("v*") if (p / "bin" / "nvcc.exe").is_file()),
                      key=lambda p: [int(x) for x in re.findall(r"\d+", p.name)] or [0], reverse=True)
    return str(versions[0] / "bin") if versions else ""


def find_ple_gguf(data: Path) -> str:
    """The Qwen4-35B-A3B GGUF that holds the PLE rows: asked for, else searched where the model files live.

    The pack next to it (pack-Q4KS) is Strata's own; this file is the plain GGUF the conversion read the PLE table from, so it lives
    outside the pack - in the data folder of whoever prepared it, or in a Hugging Face cache.
    """
    asked = os.environ.get("STRATA_PLE_GGUF")
    if asked and Path(asked).is_file():
        return asked
    roots = [data]
    for name in ("HF_HOME", "HUGGINGFACE_HUB_CACHE"):
        value = os.environ.get(name)
        if value:
            roots.append(Path(value) / ("hub" if name == "HF_HOME" else ""))
    roots.append(Path(os.environ.get("USERPROFILE", Path.home())) / ".cache" / "huggingface" / "hub")
    roots.append(data.parent / "models" / "hub")
    seen: set[str] = set()
    for root in roots:
        if not root.is_dir() or str(root).lower() in seen:
            continue
        seen.add(str(root).lower())
        hits = [p for p in root.glob("**/Qwen4-35B-A3B*Q4_K_S*.gguf") if p.is_file()]
        if not hits:
            hits = [p for p in root.glob("**/models--*Qwen4-35B-A3B*/snapshots/*/*Q4_K_S*.gguf") if p.is_file()]
        if hits:
            return str(sorted(hits, key=lambda p: p.stat().st_size, reverse=True)[0])
    return ""


def builtin_values(root: Path) -> dict[str, str]:
    data = Path(os.environ.get("STRATA_DATA") or root / "Strata-data").expanduser()
    model = Path(os.environ.get("STRATA_MODEL") or data / "models" / "Qwen4-Q4K_S").expanduser()
    build = Path(os.environ.get("STRATA_BUILD_DIR") or root / "build-q4lite-ninja").expanduser()
    return {
        "ROOT": str(root),
        "BUILD": str(build),
        "DATA": str(data),
        "MODEL": str(model),
        "CUDA_BIN": default_cuda_bin(),
        "PLE_GGUF": find_ple_gguf(data),
    }


def expand(value, values: dict[str, str], missing: set[str]):
    """Every string in the config, with ${NAME} / ${NAME:-fallback} replaced.  Lists and dicts are walked; other types pass through."""
    if isinstance(value, str):
        def one(m: re.Match) -> str:
            name, fallback = m.group(1), m.group(2)
            got = values.get(name)
            if got:
                return got
            if fallback is not None:
                return fallback
            missing.add(name)
            return m.group(0)
        return PLACEHOLDER.sub(one, value)
    if isinstance(value, list):
        return [expand(v, values, missing) for v in value]
    if isinstance(value, dict):
        return {k: expand(v, values, missing) for k, v in value.items()}
    return value


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("template", type=Path)
    ap.add_argument("output", type=Path, nargs="?")
    ap.add_argument("--root", type=Path, help="the checkout (default: two folders above this script, then the folder above it)")
    ap.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", help="a value the template asks for")
    ap.add_argument("--print", dest="to_stdout", action="store_true", help="write the profile to stdout, not to OUTPUT")
    ap.add_argument("--allow-missing", action="store_true", help="keep names nothing answers, with a warning")
    args = ap.parse_args(argv)

    root = args.root
    if root is None:
        for candidate in (args.template.resolve().parent.parent, args.template.resolve().parent.parent.parent):
            if (candidate / "Strata-repo" / "engine").is_dir() or (candidate / "engine").is_dir():
                root = candidate
                break
        root = root or Path.cwd()
    root = root.resolve()

    values = {k: v for k, v in os.environ.items() if k.isupper()}
    values.update({k: v for k, v in builtin_values(root).items() if v})
    for item in args.set:
        name, _, value = item.partition("=")
        if not name:
            ap.error(f"--set needs NAME=VALUE, got {item!r}")
        values[name.strip()] = value

    try:
        template = json.loads(args.template.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        print(f"[error] cannot read {args.template}: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"[error] {args.template} is not JSON: {exc}", file=sys.stderr)
        return 2

    missing: set[str] = set()
    cfg = expand(template, values, missing)
    if isinstance(cfg, dict):                       # a "_comment" (or any "_note") is for the person reading the template, not the server
        cfg = {k: v for k, v in cfg.items() if not str(k).startswith("_")}
    if missing:
        names = ", ".join(sorted(missing))
        tag = "[warn]" if args.allow_missing else "[error]"
        tail = " keeping them as written (--allow-missing)" if args.allow_missing else ""
        print(f"{tag} the template asks for {names}, and nothing answers: pass --set NAME=VALUE or set the variable{tail}",
              file=sys.stderr)
        if not args.allow_missing:
            return 2

    # The paths a profile must get right, reported before anything starts: a wrong one is a start-up error 20 lines into a log otherwise.
    bad = []
    for key in ("exe", "tokenizer", "cwd"):
        if isinstance(cfg.get(key), str) and not Path(cfg[key]).exists():
            bad.append(f"{key}: {cfg[key]}")
    for flag in ("--pack", "--native", "--ple-gguf", "--expert-profile", "--mtp"):
        args_list = cfg.get("args") or []
        for i, item in enumerate(args_list):
            if item == flag and i + 1 < len(args_list) and not Path(str(args_list[i + 1])).exists():
                bad.append(f"{flag}: {args_list[i + 1]}")
    for line in bad:
        print(f"[warn] not there yet: {line}", file=sys.stderr)
    if bad and not args.allow_missing:
        print("[error] the profile would start and fail: fix the paths, or pass --allow-missing", file=sys.stderr)
        return 3

    text = json.dumps(cfg, indent=1, ensure_ascii=False)
    target = args.template.parent / f"{args.template.stem}.local.json" if args.output is None else args.output
    if args.to_stdout:
        print(text)
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text + "\n", encoding="utf-8")
    print(f"[ok] {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
