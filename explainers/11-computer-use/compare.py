"""Ten rounds of each way, four at the same time. The café's own book says whether the booking is right.

    python3 compare.py              run everything (about 8 minutes; every look is one question to the model and counts against your plan)
    python3 compare.py eyes+check   only one way
    python3 compare.py table        only print the table from runs.jsonl
"""
import json, pathlib, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from use import run

BOOK = pathlib.Path(__file__).resolve().parent / "runs.jsonl"


def one(job):
    way, seed = job
    try: return run(way.split("+")[0], seed, check="+check" in way)
    except Exception as e: return dict(way=job[0], seed=job[1], right=False, looks=0, seconds=0, error=repr(e)[:200])


def end(x):
    """What the café's book says after a round, whatever the model said."""
    if x["right"]: return "right"
    if not x["got"]: return "said done, nothing booked" if x["did"] and x["did"][-1].get("done") is True else "never got there"
    return "booked it more than once" if all(b == x["want"] for b in x["got"]) else "booked something wrong"


def table():
    rows = [json.loads(l) for l in BOOK.read_text().splitlines()]; mid = lambda a: sorted(a)[len(a) // 2]
    for way in ("eyes", "eyes+check", "labels", "labels+check", "door"):
        r = [x for x in rows if x["way"] == way and "error" not in x]
        if r: print(f"{way:12} looks {mid([x['looks'] for x in r]):2}  {mid([x['seconds'] for x in r]):3.0f} s   ", ", ".join(f"{n} {w}" for w, n in Counter(map(end, r)).most_common()))
    if any("error" in x for x in rows): print("broke off:", [(x["way"], x["seed"], x["error"][:80]) for x in rows if "error" in x])


if __name__ == "__main__":
    what = sys.argv[1:]
    if what != ["table"]:
        jobs = [(w, seed) for w in (what or ["door", "labels", "labels+check", "eyes", "eyes+check"]) for seed in range(1, 11)]
        with ProcessPoolExecutor(4) as pool, open(BOOK, "a") as book:
            for row in pool.map(one, jobs): book.write(json.dumps(row, ensure_ascii=False) + "\n"); book.flush()
    table()
