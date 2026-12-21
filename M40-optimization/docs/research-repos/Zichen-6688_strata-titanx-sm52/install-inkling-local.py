"""Install the local sm_52 Inkling-2-Mini engine as the inkling2 shape component and pin it."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD_CANDIDATES = (
    ROOT / "build-cuda12" / "src" / "inkling2" / "strata-inkling.exe",
    ROOT / "build-cuda12" / "strata-inkling.exe",
)
STAGE = ROOT / "engine-inkling-sm52"
CUDA_BIN = Path(r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.6\bin")
COMPONENTS = Path(os.environ.get("LOCALAPPDATA", "")) / "Strata" / "components"
SHAPE_ROOT = COMPONENTS / "shapes" / "inkling2"
PKG_NAME = "0.1.77-windows-x86_64-cuda-local"
DLLS = ("cudart64_12.dll", "cublas64_12.dll", "cublasLt64_12.dll")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    exe = next((p for p in BUILD_CANDIDATES if p.is_file()), None)
    if exe is None:
        print("missing strata-inkling.exe", file=sys.stderr)
        return 2
    STAGE.mkdir(parents=True, exist_ok=True)
    shutil.copy2(exe, STAGE / "strata-inkling.exe")
    for name in DLLS:
        src = CUDA_BIN / name
        if not src.is_file():
            print(f"missing {src}", file=sys.stderr)
            return 2
        shutil.copy2(src, STAGE / name)
    build = {
        "source": "local",
        "version": "0.1.77",
        "archs": [52],
        "backend": "cuda",
        "toolkit": 12,
        "cuda": "12.6",
        "shape": "inkling2",
        "entrypoint": "strata-inkling.exe",
    }
    (STAGE / "BUILD.json").write_text(json.dumps(build, indent=2) + "\n", encoding="utf-8")

    env = dict(os.environ)
    env["PATH"] = str(STAGE) + os.pathsep + env.get("PATH", "")
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    ver = subprocess.run(
        [str(STAGE / "strata-inkling.exe"), "--version"],
        capture_output=True,
        text=True,
        errors="replace",
        timeout=20,
        env=env,
        cwd=str(STAGE),
        creationflags=flags,
    )
    first = ((ver.stdout or ver.stderr).strip().splitlines() or [""])[0]
    print("version:", first)
    if ver.returncode != 0 or not first.startswith("strata-inkling"):
        print("strata-inkling --version failed", file=sys.stderr)
        return 5

    dest_dir = SHAPE_ROOT / "engine"
    dest_dir.mkdir(parents=True, exist_ok=True)
    final = dest_dir / PKG_NAME
    if final.exists():
        shutil.rmtree(final)
    staging = Path(tempfile.mkdtemp(prefix=".add-", dir=dest_dir))
    names = ["strata-inkling.exe", "BUILD.json", *DLLS]
    entries = []
    try:
        for name in names:
            src = STAGE / name
            dst = staging / name
            shutil.copy2(src, dst)
            entries.append({"path": name, "sha256": sha256(dst), "bytes": dst.stat().st_size})
        manifest = {
            "schema_version": 2,
            "id": "strata-inkling",
            "name": "strata-inkling",
            "version": "0.1.77",
            "platform": "windows-x86_64",
            "backend": "cuda",
            "archs": ["sm_52"],
            "min_driver": {},
            "build_id": "local:inkling2-sm52",
            "min_runtime": None,
            "entrypoint": "strata-inkling.exe",
            "files": entries,
            "signature": None,
            "local": True,
            "shape": "inkling2",
            "notes": "built on this computer for GTX TITAN X sm_52; not signed by Strata",
        }
        (staging / "engine-component.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
        os.replace(staging, final)
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)

    state_dir = SHAPE_ROOT / ".updates"
    state_dir.mkdir(parents=True, exist_ok=True)
    state_path = state_dir / "state.json"
    state = {}
    if state_path.is_file():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8-sig"))
        except ValueError:
            state = {}
    if not isinstance(state, dict):
        state = {}
    engine = state.get("engine") if isinstance(state.get("engine"), dict) else {}
    engine["active"] = PKG_NAME
    engine["pinned"] = PKG_NAME
    state["engine"] = engine
    state.setdefault("schema_version", 1)
    state_path.write_text(json.dumps(state, indent=1) + "\n", encoding="utf-8")
    print("installed", final)
    print("pinned", PKG_NAME)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
