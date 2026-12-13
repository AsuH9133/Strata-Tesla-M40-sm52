"""Speed sweep for the Qwen4-35B-A3B Q4_K_S profile on this PC.

Unlike m40/ab_bench.py (which only flips environment variables), this rewrites the profile's engine
arguments, so flags can be added, replaced or removed between runs.

Usage:
  python m40/speed_sweep.py list
  python m40/speed_sweep.py run BASELINE
  python m40/speed_sweep.py run BASELINE,kv_grow,prefill32k

Every path is derived from this file's location; STRATA_HOME / STRATA_TERMINAL / PY override them.
"""
from __future__ import annotations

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
PORT = int(os.environ.get("SWEEP_PORT", "8080"))
URL = f"http://127.0.0.1:{PORT}/v1/chat/completions"
BASE_PROFILE = Path(os.environ.get("SWEEP_BASE") or ROOT / "run-qwen4-q4ks.local.json")
WORK = ROOT / "sweep"
RESULTS = ROOT / "sweep-results.jsonl"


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

# --- the variants: (name, {flag: value | True | None})  None removes the flag --------------------
VARIANTS: dict[str, dict] = {
    "BASELINE": {},
    # the elastic K/V: the conversation memory is mapped as it grows, so the expert cache keeps its slots
    "kv_grow": {"--kv-grow": True},
    # bigger prompt chunks: long code prompts are read faster
    "prefill16k": {"--prefill": "auto:16384"},
    "prefill32k": {"--prefill": "auto:32768"},
    # a wider speculative window (the profile ships 3; setup writes 4)
    "spec4": {"--spec": 4},
    "spec5": {"--spec": 5},
    # the control thread off the core that takes the GPU's interrupts
    "host_last": {"--host-core": "last"},
    # the draft layer's projections as 4-bit copies: fewer bytes per draft
    "mtp_q4": {"--mtp-q4": "proj"},
    # K/V formats that need less memory than int8, which the expert cache gets back
    "kv_k8v4": {"--kv": "k8v4"},
    "kv_q4": {"--kv": "q4_0"},
    # a checkpoint near the prompt's end, so the next turn of an agent reuses more
    "pc_tail": {"--prompt-cache-tail": True},
    # --- combinations on top of the elastic K/V ---------------------------------------------
    "grow_prefill16k": {"--kv-grow": True, "--prefill": "auto:16384"},
    "grow_prefill32k": {"--kv-grow": True, "--prefill": "auto:32768"},
    "grow_host_last": {"--kv-grow": True, "--host-core": "last"},
    "grow_mtp_q4": {"--kv-grow": True, "--mtp-q4": "proj"},
    "grow_pc_tail": {"--kv-grow": True, "--prompt-cache-tail": True},
    "grow_prefill32k_tail": {"--kv-grow": True, "--prefill": "auto:32768", "--prompt-cache-tail": True},
    # the last 64 tokens of a prompt are read through the decode windows by default (about 65 tok/s);
    # 0 sends every prompt through the batched path instead
    "grow_short0": {"--kv-grow": True, "--prefill": "auto:32768", "--short-read": 0},
    "grow_short0_alias": {"--kv-grow": True, "--prefill": "auto:32768", "--short-read": 0,
                          "--prefill-head-alias": True},
}

# --- the workload: a code review, the way a coding agent uses the model --------------------------
CODE_UNIT = '''
// src/engine/pipeline.cpp
#include "pipeline.hpp"

namespace engine {

Pipeline::Pipeline(Config cfg) : cfg_(std::move(cfg)) {
    stages_.reserve(cfg_.stage_count);
    for (int i = 0; i < cfg_.stage_count; ++i) {
        stages_.push_back(std::make_unique<Stage>(cfg_.stage_width, cfg_.stage_depth));
    }
    metrics_ = std::make_unique<Metrics>(cfg_.metrics_interval_ms);
}

Status Pipeline::run(std::span<const Token> input, std::vector<Token>& output) {
    if (input.empty()) return Status::InvalidArgument("empty input");
    if (stages_.empty()) return Status::FailedPrecondition("no stages");

    Timer timer;
    std::vector<Token> current(input.begin(), input.end());
    for (size_t i = 0; i < stages_.size(); ++i) {
        std::vector<Token> next;
        next.reserve(current.size());
        const Status s = stages_[i]->process(current, next);
        if (!s.ok()) {
            metrics_->record_failure(i, s.code());
            return s;
        }
        metrics_->record_stage(i, next.size(), timer.lap());
        current.swap(next);
    }

    output.assign(current.begin(), current.end());
    metrics_->record_run(input.size(), output.size(), timer.elapsed());
    return Status::OK();
}

void Pipeline::reset() {
    for (auto& stage : stages_) stage->reset();
    metrics_->reset();
}

}  // namespace engine
'''

PROMPT_LONG = (
    "下面是一个 C++ 项目的若干源文件片段。请通读全部代码，然后：\n"
    "1. 指出其中所有的并发与生命周期问题；\n"
    "2. 给出每个问题的具体修复代码；\n"
    "3. 说明这些修复对吞吐的影响。\n\n"
    + (CODE_UNIT * 14)
)

PROMPT_SHORT = "用一句话说明你是谁，并计算 17 × 23。"

CASES = [
    ("short", PROMPT_SHORT, 160),
    ("code", PROMPT_LONG, 400),
]
# SWEEP_LONG=1 adds a ~60k-token prompt, to see what a long conversation costs
if os.environ.get("SWEEP_LONG") == "1":
    CASES.append(("long", PROMPT_LONG * 12, 200))
ROUNDS = int(os.environ.get("SWEEP_ROUNDS", "3"))


def load_base() -> dict:
    return json.loads(BASE_PROFILE.read_text(encoding="utf-8-sig"))


def apply_variant(base: dict, overrides: dict) -> dict:
    cfg = json.loads(json.dumps(base))
    args = list(cfg.get("args") or [])
    for flag, value in overrides.items():
        keep: list = []
        skip_next = False
        for i, item in enumerate(args):
            if skip_next:
                skip_next = False
                continue
            if item == flag:
                # a value-taking flag: drop its argument too
                if value is not True and i + 1 < len(args) and not str(args[i + 1]).startswith("--"):
                    skip_next = True
                continue
            keep.append(item)
        args = keep
        if value is not None:
            args.append(flag)
            if value is not True:
                args.append(str(value))
    cfg["args"] = args
    cfg["port"] = PORT
    return cfg


def stop_server() -> None:
    pids = set()
    for conn in psutil.net_connections(kind="inet"):
        if conn.laddr and conn.laddr.port == PORT and conn.status == psutil.CONN_LISTEN and conn.pid:
            pids.add(conn.pid)
    for pid in pids:
        try:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, timeout=60)
        except Exception:
            pass
    deadline = time.time() + 120
    while time.time() < deadline:
        busy = any(c.laddr and c.laddr.port == PORT and c.status == psutil.CONN_LISTEN
                   for c in psutil.net_connections(kind="inet"))
        if not busy:
            return
        time.sleep(2)
    raise RuntimeError(f"port {PORT} still busy")


def wait_ready(timeout: int = 900) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = requests.get(f"http://127.0.0.1:{PORT}/v1/models", timeout=5)
            if r.status_code == 200 and r.json().get("data"):
                return True
        except Exception:
            pass
        time.sleep(5)
    return False


def start_server(name: str, cfg: dict):
    WORK.mkdir(parents=True, exist_ok=True)
    profile = WORK / f"{name}.json"
    profile.write_text(json.dumps(cfg, indent=1, ensure_ascii=False), encoding="utf-8")
    log = open(WORK / f"{name}.log", "w", encoding="utf-8", errors="replace")
    proc = subprocess.Popen([PY, "strata.py", "serve", "--profile", str(profile), "--port", str(PORT)],
                            cwd=TERMINAL, stdout=log, stderr=subprocess.STDOUT)
    if not wait_ready():
        stop_server()
        raise RuntimeError(f"{name}: the server did not become ready - see {WORK / (name + '.log')}")
    return proc, log, profile


def measure(name: str) -> list[dict]:
    rows = []
    model = None
    for _ in range(3):
        try:
            model = requests.get(f"http://127.0.0.1:{PORT}/v1/models", timeout=10).json()["data"][0]["id"]
            break
        except Exception:
            time.sleep(2)
    for cname, prompt, max_tokens in CASES:
        for i in range(ROUNDS):
            payload = {"model": model, "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": max_tokens, "temperature": 0}
            r = requests.post(URL, json=payload, timeout=3600)
            r.raise_for_status()
            d = r.json()
            t = d.get("timings", {})
            row = {"variant": name, "case": cname, "round": i + 1,
                   "prompt_tokens": d["usage"]["prompt_tokens"],
                   "completion_tokens": d["usage"]["completion_tokens"],
                   "prompt_tps": round(float(t.get("prompt_per_second", 0)), 2),
                   "decode_tps": round(float(t.get("predicted_per_second", 0)), 2),
                   "draft_n": t.get("draft_n"), "draft_accepted": t.get("draft_n_accepted")}
            rows.append(row)
            with open(RESULTS, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(json.dumps(row, ensure_ascii=False), flush=True)
    return rows


def summarise(rows: list[dict]) -> list[dict]:
    out = []
    for cname, _, _ in CASES:
        sub = [r for r in rows if r["case"] == cname]
        if not sub:
            continue
        out.append({"case": cname,
                    "prompt_median": statistics.median(r["prompt_tps"] for r in sub),
                    "decode_median": statistics.median(r["decode_tps"] for r in sub),
                    "decode_min": min(r["decode_tps"] for r in sub),
                    "prompt_tokens": sub[0]["prompt_tokens"]})
    return out


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    if mode == "list":
        print("variants:", ", ".join(VARIANTS))
        print("cases:", ", ".join(c[0] for c in CASES), f"({ROUNDS} rounds each)")
        return 0
    if mode != "run":
        print(__doc__)
        return 2

    names = [n for n in (sys.argv[2] if len(sys.argv) > 2 else "BASELINE").split(",") if n]
    base = load_base()
    report = []
    for name in names:
        if name not in VARIANTS:
            print(f"unknown variant {name!r}; known: {', '.join(VARIANTS)}", file=sys.stderr)
            return 2
        print(f"=== {name} ===", flush=True)
        stop_server()
        proc, log, profile = start_server(name, apply_variant(base, VARIANTS[name]))
        try:
            rows = measure(name)
            summary = summarise(rows)
            report.append({"variant": name, "overrides": {k: v for k, v in VARIANTS[name].items()},
                           "summary": summary})
            print("SUMMARY " + json.dumps({"variant": name, "summary": summary}, ensure_ascii=False), flush=True)
        finally:
            stop_server()
            log.close()
        # the slots the expert cache ended up with: the 256k trade-off lives here
        tail = (WORK / f"{name}.log").read_text(encoding="utf-8", errors="replace")
        for line in tail.splitlines():
            if "expert cache" in line and "slots" in line:
                print("  " + line.strip(), flush=True)
    print("SWEEP_DONE " + json.dumps(report, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
