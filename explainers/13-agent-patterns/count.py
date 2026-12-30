"""Count: the same letters for every way.

    python3 count.py 0 5              letters 0 to 4, all seven ways
    python3 count.py 0 30 plain,vote  only these ways
    python3 count.py table [file]     what came out (your own count; before you have one, ours)

Your rounds go into my_runs.jsonl, in the folder where you stand."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from job import make
from ways import WAYS, Desk

FILE = os.environ.get("RUNS", "my_runs.jsonl")


def one(x):
    way, i = x; c, d, t0 = make(i), Desk(), time.time()
    try: got = WAYS[way](d, c)
    except Exception as e: print("no answer", way, i, str(e)[:120], flush=True); return
    row = dict(way=way, letter=i, kind=c["kind"], due=c["due"], got=got, right=got is not None and abs(got - c["due"]) < .015, calls=len(d.calls), tin=sum(k["tin"] for k in d.calls), tout=sum(k["tout"] for k in d.calls), think=sum(k["think"] for k in d.calls), seconds=round(time.time() - t0, 1), talk=[dict(asked=k["asked"], answer=k["answer"], tin=k["tin"], tout=k["tout"]) for k in d.calls])
    with open(FILE, "a") as f: f.write(json.dumps(row) + "\n")
    print(f"{way:6} letter {i:2} {c['kind']:6} due {c['due']:7} got {got} {'right' if row['right'] else 'WRONG'} calls {row['calls']} tokens {row['tin']}+{row['tout']} {row['seconds']} s", flush=True)


def table(file=None):
    file = file or (FILE if Path(FILE).exists() else Path(__file__).with_name("runs.jsonl")); rows = [json.loads(l) for l in open(file)]; mid = lambda v: sorted(v)[len(v) // 2]
    for w in WAYS:
        v = [r for r in rows if r["way"] == w]
        if v: print(f"{w:6} right {sum(r['right'] for r in v):2} of {len(v)}   calls {sum(r['calls'] for r in v) / len(v):4.1f}   tokens in {sum(r['tin'] for r in v) / len(v):6.0f}  out {sum(r['tout'] for r in v) / len(v):5.0f}   seconds {mid([r['seconds'] for r in v]):5.1f}")


if __name__ == "__main__":
    if sys.argv[1] == "table": table(*sys.argv[2:])
    else:
        a, b = int(sys.argv[1]), int(sys.argv[2]); ways = sys.argv[3].split(",") if len(sys.argv) > 3 else list(WAYS)
        with ThreadPoolExecutor(3) as p: list(p.map(one, [(w, i) for i in range(a, b) for w in ways]))      # in turn, so that a slow hour hits every way
        table()
