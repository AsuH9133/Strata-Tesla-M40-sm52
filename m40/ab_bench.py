"""A/B benchmark for a local sm_52 build.

Every path is discovered from where this file sits, with an environment override for the odd layout:

  STRATA_HOME      the folder holding the data folder, the build folders and the generated *.local.json
                   (default: the repository's parent, which is how the published scripts are laid out)
  STRATA_TERMINAL  the terminal folder (default: <repo>/terminal, or <repo>/src/terminal on older checkouts)
  STRATA_PROFILE   the profile the server is started with (default: <STRATA_HOME>/run-qwen4-q4ks.local.json)
  PY               the Python that has the terminal's dependencies (default: this interpreter)
  AB_MODEL         the model name the request must carry (default: qwen4)

Usage:
  python ab_bench.py single baseline
  python ab_bench.py sweep GR_UP75=1,ATTN_V3=1,Q2_WARP=1,TOPK_SAMPLE=1
"""
from __future__ import annotations

import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

import psutil
import requests

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
ROOT = Path(os.environ.get("STRATA_HOME") or REPO.parent)


def _terminal() -> Path:
    named = os.environ.get("STRATA_TERMINAL")
    if named:
        return Path(named)
    for candidate in (REPO / "terminal", REPO / "src" / "terminal"):
        if (candidate / "strata.py").is_file():
            return candidate
    return REPO / "terminal"


TERMINAL = _terminal()
PY = os.environ.get("PY") or sys.executable
PROFILE = os.environ.get("STRATA_PROFILE") or str(ROOT / "run-qwen4-q4ks.local.json")
LOG = str(ROOT / "ab-serve.log")
RESULTS = str(ROOT / "ab-results.jsonl")
URL = "http://127.0.0.1:8080/v1/chat/completions"
MODEL = os.environ.get("AB_MODEL", "qwen4")

SHORT = "用一句话说明你是谁。"
MEDIUM = (
    "请解释为什么深度学习模型需要大量数据，并列举三个常见正则化方法，"
    "每点用一句话回答。"
) * 12
PROMPTS = [("short", SHORT, 128), ("medium", MEDIUM, 128)]


def wait_ready(timeout: int = 420) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = requests.get("http://127.0.0.1:8080/v1/models", timeout=5)
            if r.status_code == 200 and r.json().get("data"):
                return True
        except Exception:
            pass
        time.sleep(5)
    return False


def stop_server() -> None:
    pids = set()
    for conn in psutil.net_connections(kind="inet"):
        if conn.laddr and conn.laddr.port == 8080 and conn.status == psutil.CONN_LISTEN and conn.pid:
            pids.add(conn.pid)
    for pid in pids:
        try:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, timeout=30)
        except Exception:
            pass
    deadline = time.time() + 60
    while time.time() < deadline:
        if not any(c.laddr and c.laddr.port == 8080 and c.status == psutil.CONN_LISTEN for c in psutil.net_connections(kind="inet")):
            return
        time.sleep(2)
    raise RuntimeError("port 8080 still busy after stop_server")


def start_server(env_overrides: dict[str, str]):
    env = os.environ.copy()
    for key in list(env):
        if key.startswith("STRATA_") and key not in env_overrides:
            del env[key]
    env.update(env_overrides)
    log = open(LOG, "a", encoding="utf-8", errors="replace")
    log.write("\n===== START %s =====\n" % env_overrides)
    log.flush()
    proc = subprocess.Popen(
        [PY, "strata.py", "serve", "--profile", PROFILE, "--port", "8080"],
        cwd=TERMINAL,
        env=env,
        stdout=log,
        stderr=subprocess.STDOUT,
    )
    if not wait_ready():
        stop_server()
        raise RuntimeError("server did not become ready: %s" % env_overrides)
    return proc, log


def bench(label: str, rounds: int | None = None) -> None:
    rounds = rounds or int(os.environ.get("AB_ROUNDS", "3"))
    rows = []
    for pname, prompt, max_tokens in PROMPTS:
        for i in range(rounds):
            payload = {
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": 0,
            }
            r = requests.post(URL, json=payload, timeout=900)
            r.raise_for_status()
            d = r.json()
            msg = d["choices"][0]["message"]
            text = (msg.get("content") or "") + "\n---REASON---\n" + (msg.get("reasoning_content") or "")
            digest = hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:16]
            t = d.get("timings", {})
            row = {
                "label": label,
                "prompt": pname,
                "round": i + 1,
                "prompt_tokens": d["usage"]["prompt_tokens"],
                "completion_tokens": d["usage"]["completion_tokens"],
                "prompt_tps": round(float(t.get("prompt_per_second", 0)), 2),
                "decode_tps": round(float(t.get("predicted_per_second", 0)), 2),
                "draft_n": t.get("draft_n"),
                "draft_accepted": t.get("draft_n_accepted"),
                "hash": digest,
            }
            rows.append(row)
            with open(RESULTS, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(json.dumps(row, ensure_ascii=False), flush=True)
    summary = []
    for pname, _, _ in PROMPTS:
        sub = [r for r in rows if r["prompt"] == pname]
        summary.append({
            "label": label,
            "prompt": pname,
            "decode_median": statistics.median(r["decode_tps"] for r in sub),
            "prompt_median": statistics.median(r["prompt_tps"] for r in sub),
            "hashes": len(set(r["hash"] for r in sub)),
        })
    print("SUMMARY " + json.dumps(summary, ensure_ascii=False), flush=True)


def main() -> None:
    mode = sys.argv[1]
    if mode == "single":
        bench(sys.argv[2] if len(sys.argv) > 2 else "single")
        return
    if mode != "sweep":
        raise SystemExit("usage: ab_bench.py single LABEL | sweep KEY=VAL,...")
    specs = sys.argv[2].split(",")
    for spec in specs:
        if spec == "BASELINE":
            key, value, env_overrides = "baseline2", "", {}
        else:
            env_overrides = {}
            for part in spec.split("+"):
                k, v = part.split("=", 1)
                env_overrides[k] = v
            key = "+".join(env_overrides)
            value = "+".join(env_overrides.values())
        label = "_".join(env_overrides) if env_overrides else "baseline"
        print("=== SWITCH %s=%s ===" % (key, value or "none"), flush=True)
        stop_server()
        _, log = start_server(env_overrides)
        try:
            bench(label)
        finally:
            stop_server()
            log.close()
    print("SWEEP_DONE", flush=True)


if __name__ == "__main__":
    main()
