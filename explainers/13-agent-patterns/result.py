"""What came out: both halves, the price, and whether the difference to one plain call can be luck.

    python3 result.py          our 420 rounds, runs.jsonl beside this program
    python3 result.py FILE     your own count, a file from where you stand"""
import json, sys
from math import comb
from pathlib import Path
from ways import WAYS

FILE = sys.argv[1] if len(sys.argv) > 1 and sys.argv[0].endswith("result.py") else Path(__file__).with_name("runs.jsonl")
ROWS = [json.loads(l) for l in open(FILE)]
OF = {w: v for w in WAYS if (v := sorted((r for r in ROWS if r["way"] == w), key=lambda r: r["letter"]))}
NAME = {w: n for w, n in dict(plain="one plain call", route="router", vote="vote", chain="chain", boss="boss + workers", judge="writer + checker", think="plain, medium effort").items() if w in OF}
mid = lambda v: (sorted(v)[(len(v) - 1) // 2] + sorted(v)[len(v) // 2]) / 2
tokens = lambda w: sum(r["tin"] + r["tout"] for r in OF[w])


def luck(a, b):
    """The same letters: only a right, only b right, and how often pure luck makes a gap as big as this (exact sign test)."""
    x, y = ({r["letter"]: r["right"] for r in OF[w]} for w in (a, b)); both = x.keys() & y.keys(); up = sum(x[i] and not y[i] for i in both); down = sum(y[i] and not x[i] for i in both); n = up + down
    return up, down, min(1, 2 * sum(comb(n, k) for k in range(min(up, down) + 1)) / 2 ** n) if n else 1


def thought(w="plain"):
    """rounds that thought: right, all; rounds that did not: right, all"""
    yes, no = [r["right"] for r in OF[w] if r["think"]], [r["right"] for r in OF[w] if not r["think"]]; return sum(yes), len(yes), sum(no), len(no)


if __name__ == "__main__":
    print("                      1-30 31-60  of 60  calls tokens  sec")
    for w in NAME:
        v = OF[w]; a, b = sum(r["right"] for r in v[:30]), sum(r["right"] for r in v[30:])
        print(f"{NAME[w]:21} {a:4} {b:5} {a + b:6} {sum(r['calls'] for r in v) / len(v):6.1f} {tokens(w) / tokens('plain'):5.1f}x {mid([r['seconds'] for r in v]):5.1f}")
    print("\nAgainst one plain call, same letters:")
    for w in list(NAME)[1:]: up, down, p = luck(w, "plain"); print(f"{NAME[w]:21} {up:2} better {down:2} worse   {'can be luck' if p > .05 else 'hardly luck'} ({p:.3f})")
    a, b, c, d = thought(); print(f"\nThe plain call thought {b} times: {a} right. It did not {d} times: {c} right."); skip = {r["letter"] for r in OF["plain"] if not r["think"]}
    if "think" in OF: print(f"Those {d} letters again, effort medium: {sum(r['right'] for r in OF['think'] if r['letter'] in skip)} right.")
