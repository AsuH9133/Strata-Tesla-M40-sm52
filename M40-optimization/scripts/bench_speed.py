"""Fixed-prompt decode speed benchmark for the local Strata server.

Measures prompt (prefill) and decode tok/s separately, N runs, prints median.
Usage: python bench_speed.py [url] [runs]
"""
import json
import sys
import statistics
import urllib.request

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080/v1/chat/completions"
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
MODEL = "qwen4-35b-a3b-abliterated-q4_k_m"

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
PROMPT = _SEG * 16 + "\n\n请用一句话总结上文的核心观点。"


def one():
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 300,
        "reasoning_effort": "none",
        "temperature": 0,
    }).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.load(r)
    t = d["timings"]
    ch = d["choices"][0]["message"]
    return {
        "prompt_tps": t["prompt_per_second"],
        "decode_tps": t["predicted_per_second"],
        "prompt_n": t["prompt_n"],
        "predicted_n": t["predicted_n"],
        "draft_n": t.get("draft_n", 0),
        "draft_acc": t.get("draft_n_accepted", 0),
        "text": (ch.get("content") or "")[:80],
    }


rows = []
for i in range(RUNS):
    try:
        r = one()
        rows.append(r)
        print(f"run {i+1}: prompt_n={r['prompt_n']} decode={r['decode_tps']:.1f} prompt={r['prompt_tps']:.1f} "
              f"n={r['predicted_n']} draft={r['draft_acc']}/{r['draft_n']} | {r['text']}")
    except Exception as e:
        print(f"run {i+1}: ERROR {e}")

if rows:
    print("\n--- median of %d runs ---" % len(rows))
    print("decode tok/s : %.2f" % statistics.median(r["decode_tps"] for r in rows))
    print("prompt tok/s : %.2f" % statistics.median(r["prompt_tps"] for r in rows))
    print("decode range : %.2f - %.2f" % (min(r["decode_tps"] for r in rows), max(r["decode_tps"] for r in rows)))
