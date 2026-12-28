"""The same question, the same model, only the effort changes. How often is it right, how long does it take, how much does it think?

    python3 count.py mine 10          your own question from tasks.py, ten times at each effort
    python3 count.py rota 10          the rota of the film
    python3 count.py rota 10 none,high
    python3 count.py table            what the runs say
"""
import json, statistics as st, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tasks

EFFORT = ["none", "low", "medium", "high"]
LOG = Path("runs.jsonl")


def ask(text, effort):
    t0 = time.time()
    out = subprocess.run(["./ai.sh", effort], input=text, capture_output=True, text=True, timeout=600).stdout
    took, answer, use = time.time() - t0, "", {}
    for line in out.splitlines():
        e = json.loads(line)
        if e.get("type") == "item.completed" and e["item"].get("type") == "agent_message": answer = e["item"]["text"]
        if e.get("type") == "turn.completed": use = e["usage"]
    if not use: raise RuntimeError(out[-300:])
    return answer, round(took, 1), use["reasoning_output_tokens"], use["output_tokens"]


def one(job):
    name, i, effort = job
    text, right = tasks.TASKS[name](i)
    try: answer, took, thought, wrote = ask(text, effort)
    except Exception as x: print("no answer", name, effort, str(x)[:120]); return
    row = dict(task=name, i=i, effort=effort, ok=right(answer), seconds=took, thought=thought, wrote=wrote, answer=answer[:600])
    with LOG.open("a") as f: f.write(json.dumps(row) + "\n")
    print(f"{name:8} {effort:7} {'right' if row['ok'] is True else 'wrong ' + str(row['ok'])[:40]:26} {took:6.1f} s   thinking {thought:6} tokens", flush=True)


def table(only=None):
    rows = [json.loads(l) for l in LOG.open()]
    for name in dict.fromkeys(r["task"] for r in rows if only in (None, r["task"])):
        print(name)
        for e in EFFORT:
            v = [r for r in rows if r["task"] == name and r["effort"] == e]
            if v: print(f"   {e:7} right {sum(r['ok'] is True for r in v):3} of {len(v):3}    middle time {st.median(r['seconds'] for r in v):5.1f} s    thinking " + (f"{st.median(t):6.0f} tokens" if (t := [r['thought'] for r in v if r['thought'] is not None]) else "not written down"))


if __name__ == "__main__":
    if sys.argv[1] == "table": table(); sys.exit()
    n = int(sys.argv[2]); efforts = sys.argv[3].split(",") if len(sys.argv) > 3 else EFFORT
    with ThreadPoolExecutor(3) as p: list(p.map(one, [(sys.argv[1], i, e) for i in range(n) for e in efforts]))
    table(sys.argv[1])
