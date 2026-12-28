"""The model answers, plain code checks, and the model hears which rules are broken. At any effort.

    python3 loop.py none 5       five rounds, at most eight tries each
"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
import rota
from count import ask

SAYS = dict(enumerate(rota.RULES.splitlines()))


def one(job):
    effort, k = job
    text, t0, tries, notes = rota.ASK, time.time(), [], 0
    for n in range(8):
        answer, took, thought, _ = ask(text, effort)
        b = rota.broken(rota.read(answer)); tries.append(b); notes += thought
        if not b: break
        text = f"{rota.ASK}\n\nYour last try:\n{answer}\n\nA program checked it. Broken rules:\n" + "\n".join(SAYS[r] for r in b) + "\nRepair it. Answer with the seven lines only."
    row = dict(task="loop", i=k, effort=effort, ok=not tries[-1], tries=tries, seconds=round(time.time() - t0, 1), thought=notes)
    with open("runs.jsonl", "a") as f: f.write(json.dumps(row) + "\n")
    print(effort, "right" if row["ok"] else "still wrong", "after", len(tries), "tries,", row["seconds"], "s", tries, flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as p: list(p.map(one, [(sys.argv[1], k) for k in range(int(sys.argv[2]))]))
