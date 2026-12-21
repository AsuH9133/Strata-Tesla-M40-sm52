import json
import pathlib
import statistics
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(r"D:\VibeCoding\Strata-Tesla-M40-sm52")
CTL = pathlib.Path(r"D:\Program Files\Strata-M40\control")
PY = CTL / "python" / "python.exe"
SERVER = CTL / "serve" / "server.py"
LOG = ROOT / "tau_server.log"
ACTIVE = ROOT / "ab_config_active.json"

cfg = json.loads((ROOT / "M40-optimization" / "configs" / "strata-gsq-rco-iq3_s-speedopt.json").read_text(encoding="utf-8"))
model = cfg["model_name"]
args = cfg["args"]
for f, v in (("--conversation-cache-mib", "0"), ("--prompt-cache", "0")):
    if f in args:
        args[args.index(f) + 1] = v
    else:
        args += [f, v]
cfg["args"] = args
ACTIVE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

if LOG.exists():
    LOG.unlink()
lf = LOG.open("w", encoding="utf-8", errors="ignore")
proc = subprocess.Popen(
    [str(PY), str(SERVER), "--engine", "strata", "--config", str(ACTIVE), "--port", "8080"],
    stdout=lf, stderr=subprocess.STDOUT, cwd=str(CTL))

ok = False
end = time.time() + 240
while time.time() < end:
    if proc.poll() is not None:
        print("server exited early")
        sys.exit(1)
    try:
        txt = LOG.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        txt = ""
    if "ready: http" in txt:
        ok = True
        break
    time.sleep(2)
if not ok:
    print("server timeout")
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
    sys.exit(1)
print("server ready", flush=True)

SEG = (
    "人工智能正在深刻重塑软件开发的每一个环节。在需求分析阶段，智能助手能够快速梳理用户故事、"
    "识别隐含需求并生成结构化的规格说明，让产品经理与工程师之间的沟通成本大幅降低。"
    "在代码生成方面，基于大规模语料训练的模型可以根据自然语言描述直接产出函数、类乃至完整模块，"
    "同时遵循项目既有的编码规范与设计模式，使开发者得以把精力集中在架构决策和业务本质上。"
    "调试环节同样受益显著：模型能够阅读堆栈轨迹、定位异常根因，甚至给出可执行的修复补丁，"
    "从而将平均故障恢复时间压缩到原来的几分之一。在测试领域，智能系统可以自动推导边界条件、"
    "生成高覆盖率的单元测试与属性测试，并针对历史缺陷回归构造专门的测试用例。"
    "此外在文档撰写、代码审查、性能优化和跨平台迁移中，人机协作都展现出前所未有的效率提升。"
)
PROMPT = SEG * 16 + "\n\n请将上面的文字完整逐字抄写一遍，不要总结、不要改写、不要省略。"
VALUES = [None, 0.3, 0.5, 0.7]
ROUNDS = 3
res = {v: [] for v in VALUES}


def one(v):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 300, "reasoning_effort": "none", "temperature": 0,
    }
    if v is not None:
        body["strata_tune"] = {"spec_min_p": v}
    body = json.dumps(body).encode()
    req = urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions",
                                 data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.load(r)
    t = d["timings"]
    return (t["predicted_per_second"], t["prompt_per_second"],
            t.get("draft_n_accepted", 0), t.get("draft_n", 0), t.get("predicted_n", 0))


for rnd in range(ROUNDS):
    order = VALUES[rnd:] + VALUES[:rnd]
    for v in order:
        try:
            dec, pre, acc, dn, n = one(v)
            res[v].append((dec, pre, acc, dn))
            print(f"r{rnd+1} p={v}: dec={dec:.1f} pre={pre:.1f} draft={acc}/{dn} n={n}", flush=True)
        except Exception as e:
            print(f"r{rnd+1} p={v}: ERR {e}", flush=True)

print("\n=== SUMMARY (median) ===", flush=True)
for v in VALUES:
    rows = res[v]
    if not rows:
        continue
    dm = statistics.median(x[0] for x in rows)
    pm = statistics.median(x[1] for x in rows)
    acc = sum(x[2] for x in rows)
    dn = sum(x[3] for x in rows)
    rate = acc / dn * 100 if dn else 0
    print(f"spec_min_p={v}: decode={dm:.1f} prefill={pm:.1f} draft_rate={rate:.1f}% ({acc}/{dn})", flush=True)

subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
print("done", flush=True)
