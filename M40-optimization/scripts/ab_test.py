"""Automated A/B test of Strata env switches. Spawns server, waits ready, benchmarks, kills.

Usage: python ab_test.py trial_name key=val [key=val ...]
Appends one CSV line to ab_results.csv.
"""
import csv
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(r"D:\VibeCoding\Strata-Tesla-M40-sm52")
import os as _os
CFG = ROOT / (_os.environ.get("AB_CONFIG") or "M40-optimization/configs/strata-qwen4-35b-a3b-abliterated-q4_k_m.json")
LOG = ROOT / "ab_server.log"
CTL = pathlib.Path(r"D:\Program Files\Strata-M40\control")
PY = CTL / "python" / "python.exe"
SERVER = CTL / "serve" / "server.py"
RESULTS = ROOT / "M40-optimization" / "bench-results" / "ab_results.csv"

BASE_ENV = {
    "STRATA_SPEC_COST": "1", "STRATA_ADAPT_NOWAIT": "1", "STRATA_ADAPT_LAG": "2",
    "STRATA_SIDE_MIXER": "2", "STRATA_FUSE_WAIT": "2", "STRATA_B6_MMVQ_ROWS": "1",
    "STRATA_FUSE_DECODE": "1", "STRATA_GR_UP75": "1", "STRATA_TSUM": "1",
    "STRATA_EXPERT_V2": "1", "STRATA_EXPERT_V2K": "1",
}
ARG_BASE = {"--kv-resident": "32768", "--vram-reserve-mib": "512", "--spec": "2",
            "--prefill": "4096", "--max-context": "262144", "--kv": "int8"}

_SEG = (
    "人工智能正在深刻重塑软件开发的每一个环节。在需求分析阶段，智能助手能够快速梳理用户故事、"
    "识别隐含需求并生成结构化的规格说明，让产品经理与工程师之间的沟通成本大幅降低。"
    "在代码生成方面，基于大规模语料训练的模型可以根据自然语言描述直接产出函数、类乃至完整模块，"
    "同时遵循项目既有的编码规范与设计模式，使开发者得以把精力集中在架构决策和业务本质上。"
    "调试环节同样受益显著：模型能够阅读堆栈轨迹、定位异常根因，甚至给出可执行的修复补丁，"
    "从而将平均故障恢复时间压缩到原来的几分之一。在测试领域，智能系统可以自动推导边界条件、"
    "生成高覆盖率的单元测试与属性测试，并针对历史缺陷回归构造专门的测试用例。"
    "此外在文档撰写、代码审查、性能优化和跨平台迁移中，人机协作都展现出前所未有的效率提升。"
)
import os as _ose
_REPEAT = int(_ose.environ.get("AB_REPEAT", "16"))
PROMPT = _SEG * _REPEAT + "\n\n请用一句话总结上文的核心观点。"


def build_config(overrides):
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    env = dict(cfg.get("env", {}))
    args = list(cfg["args"])
    for k, v in overrides.items():
        if k.startswith("STRATA_"):
            if v in (None, "DEL", "0-off"):
                env.pop(k, None)
            else:
                env[k] = str(v)
        elif k.startswith("cfg:"):
            cfg[k[4:]] = v
        elif k.startswith("flag:"):
            flag = k[5:]
            if flag not in args:
                args.append(flag)
        elif k.startswith("arg:"):
            flag = k[4:]
            if flag in args:
                i = args.index(flag)
                args[i + 1] = str(v)
    # force off the conversation/prefix cache so every run does a real prefill
    for flag, val in (("--conversation-cache-mib", "0"), ("--prompt-cache", "0")):
        if flag in args:
            i = args.index(flag)
            args[i + 1] = val
        else:
            args += [flag, val]
    cfg["env"] = env
    cfg["args"] = args
    tmp = ROOT / "ab_config_active.json"
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return tmp, env, args


def wait_ready(log, proc, timeout=150):
    end = time.time() + timeout
    while time.time() < end:
        if proc.poll() is not None:
            return False, "proc exited"
        try:
            txt = log.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            txt = ""
        if "ready: http" in txt:
            return True, ""
        if "Traceback" in txt or "no GPU kernels" in txt.lower():
            return False, txt[-800:]
        time.sleep(1)
    return False, "timeout"


def bench(runs=3):
    import statistics
    rows = []
    for _ in range(runs):
        body = json.dumps({
            "model": "qwen4-35b-a3b-abliterated-q4_k_m",
            "messages": [{"role": "user", "content": PROMPT}],
            "max_tokens": 300, "reasoning_effort": "none", "temperature": 0,
        }).encode()
        req = urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions",
                                     data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=180) as r:
            d = json.load(r)
        t = d["timings"]
        rows.append((t["predicted_per_second"], t["prompt_per_second"],
                     t.get("draft_n_accepted", 0), t.get("draft_n", 0), t["prompt_n"]))
    return (round(statistics.median(x[0] for x in rows), 2),
            round(statistics.median(x[1] for x in rows), 2),
            sum(x[2] for x in rows), sum(x[3] for x in rows),
            int(statistics.median(x[4] for x in rows)))


def kill_tree(proc):
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                   capture_output=True)


def main():
    name = sys.argv[1]
    overrides = {}
    for a in sys.argv[2:]:
        if "=" in a:
            k, v = a.split("=", 1)
            overrides[k] = v
        else:
            overrides[a] = "1"
    cfg_path, env, args = build_config(overrides)
    if LOG.exists():
        LOG.unlink()
    cmd = [str(PY), str(SERVER), "--engine", "strata", "--config", str(cfg_path), "--port", "8080"]
    with LOG.open("w", encoding="utf-8") as lf:
        proc = subprocess.Popen(cmd, stdout=lf, stderr=subprocess.STDOUT, cwd=str(CTL))
        try:
            ok, why = wait_ready(LOG, proc)
            if not ok:
                print(f"{name}: FAILED to start: {why}")
                return
            decode, prompt, acc, draft, pn = bench(3)
            rate = round(acc / draft * 100, 1) if draft else 0
            print(f"{name}: prompt_n={pn} decode={decode} prompt={prompt} draft={acc}/{draft} ({rate}%)")
            hdr = not RESULTS.exists()
            with RESULTS.open("a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if hdr:
                    w.writerow(["name", "prompt_n", "decode_tps", "prompt_tps", "draft_acc", "draft_n", "draft_rate", "overrides"])
                w.writerow([name, pn, decode, prompt, acc, draft, rate, json.dumps(overrides)])
        finally:
            kill_tree(proc)
            time.sleep(2)


if __name__ == "__main__":
    main()
