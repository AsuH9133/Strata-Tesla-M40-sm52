"""多线程分段下载 HF 模型分片，带断点续传。"""
import os
import sys
import time
import urllib.request
import threading

URL = ("https://hf-mirror.com/PurpleYoba/"
       "swift-qwen4-35b-a3b-heretic-cyber-lora-gsq-rco-iq3-s/resolve/main/"
       "Swift-Qwen4-35B-A3B-HERETIC-CYBER-LORA-GSQ-RCO-IQ3_S-00001-of-00002.gguf")
OUT = r"D:\models\models\qwen4-35b-a3b\Swift-Qwen4-35B-A3B-HERETIC-CYBER-LORA-GSQ-RCO-IQ3_S-00001-of-00002.gguf"
TOTAL = 17280057568
NTHREAD = 8
CHUNK = 4 * 1024 * 1024
PARTS = os.path.dirname(OUT) + r"\_parts_swift_heretic"
os.makedirs(PARTS, exist_ok=True)


def download_range(idx, start, end, prog):
    part = os.path.join(PARTS, f"part{idx:04d}")
    have = os.path.getsize(part) if os.path.exists(part) else 0
    if have > end - start + 1:
        have = 0
    cur = start + have
    if cur > end:
        prog[idx] = 1.0
        return
    req = urllib.request.Request(URL, headers={"Range": f"bytes={cur}-{end}", "User-Agent": "curl/8.0"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(part, "ab") as f:
                while True:
                    buf = r.read(256 * 1024)
                    if not buf:
                        break
                    f.write(buf)
                    have += len(buf)
                    prog[idx] = min(1.0, have / (end - start + 1))
            break
        except Exception as e:
            print(f"  part{idx} retry {attempt+1}: {e}", flush=True)
            time.sleep(3)
            req = urllib.request.Request(URL, headers={"Range": f"bytes={start+os.path.getsize(part) if os.path.exists(part) else start}-{end}", "User-Agent": "curl/8.0"})
    else:
        print(f"  part{idx} FAILED", flush=True)


def main():
    nseg = (TOTAL + CHUNK - 1) // CHUNK
    prog = [0.0] * nseg
    threads = []
    for i in range(nseg):
        start = i * CHUNK
        end = min(start + CHUNK - 1, TOTAL - 1)
        t = threading.Thread(target=download_range, args=(i, start, end, prog), daemon=True)
        t.start()
        threads.append(t)
        if len(threads) >= NTHREAD:
            threads[0].join()
            threads.pop(0)
    for t in threads:
        t.join()
    done = sum(os.path.getsize(os.path.join(PARTS, f"part{i:04d}")) for i in range(nseg) if os.path.exists(os.path.join(PARTS, f"part{i:04d}")))
    print(f"downloaded bytes: {done} / {TOTAL}")
    if done != TOTAL:
        print("INCOMPLETE - rerun to resume")
        sys.exit(1)
    with open(OUT, "wb") as out:
        for i in range(nseg):
            with open(os.path.join(PARTS, f"part{i:04d}"), "rb") as f:
                while True:
                    b = f.read(8 * 1024 * 1024)
                    if not b:
                        break
                    out.write(b)
            print(f"  merged {i+1}/{nseg}", flush=True)
    print("DONE", OUT, os.path.getsize(OUT))


if __name__ == "__main__":
    main()
