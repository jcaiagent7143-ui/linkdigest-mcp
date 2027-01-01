"""Sixty refund letters, GPT-6 Luna at two settings: look into the recorded answers (no AI is asked).

    python3 look.py 34        one letter: the dates, the right amount, and both answers
    python3 look.py wrong     every letter that low got wrong, with the tokens it thought
    python3 look.py dates     answers that say "within … days" when it was longer
    python3 look.py thought   low again: the letters it thought about, and the ones it didn't
    python3 look.py money     what the shop pays out, and what the sixty answers cost
    python3 look.py repair    two ways to repair it: a second AI that checks, or the setting
    python3 look.py sort      the same letters, but only sorted: which kind is it?"""
import json, re, sys
from datetime import datetime
from pathlib import Path

WORK = Path(__file__).resolve().parents[1] / "13-agent-patterns"; sys.path.insert(0, str(WORK)); sys.dont_write_bytecode = True
from job import make

PRICE = 0.10 / 1e6, 0.50 / 1e6                # dollars for a token in and a token out, OpenAI's list for gpt-6-luna on 1 January 2027
ROWS = [json.loads(l) for l in open(WORK / "runs.jsonl", encoding="utf-8")]
LOW, MEDIUM, CHECK, SORT = ({r["letter"]: r for r in ROWS if r["way"] == w} for w in ("plain", "think", "judge", "route"))
cost = lambda v: sum(r["tin"] * PRICE[0] + r["tout"] * PRICE[1] for r in v)
mark = lambda r: "right" if r["right"] else "WRONG"


def one(i):
    c = make(i); print("\n".join(l for l in c["order"].splitlines() if l.startswith(("Delivered", "Today")))); print(f"Right: {c['due']:.2f}\n")
    for name, r in (("low", LOW[i]), ("medium", MEDIUM[i])): print(f"{name}, thought {r['think']} tokens: {mark(r)}\n{r['talk'][0]['answer'].strip()}\n")


def wrong():
    v = [r for r in LOW.values() if not r["right"]]; print("letter   due    low says  thought")
    for r in v: print(f"{r['letter']:4} {r['due']:8.2f} {r['got']:9.2f} {r['think']:7}")
    print(f"\n{len(v)} of {len(LOW)} wrong")


def dates():
    day = lambda o, k: datetime.strptime(re.search(k + r": (.+)", o)[1], "%d %B %Y"); print("letter  delivered     low wrote")
    for i, r in LOW.items():
        o = make(i)["order"]; ago = (day(o, "Today") - day(o, "Delivered on")).days
        for m in re.finditer(r"within (\d+) days( of delivery)?", r["talk"][0]["answer"]):
            if ago > int(m[1]): print(f"{i:4}    {ago:2} days ago   \"{m[0]}\"")


def thought():
    for name, v in (("thought", [r for r in LOW.values() if r["think"]]), ("did not", [r for r in LOW.values() if not r["think"]])): print(f"low {name:8} {len(v):3} letters {sum(r['right'] for r in v):4} right")
    skipped = [MEDIUM[i] for i, r in LOW.items() if not r["think"]]; print(f"those {len(skipped)} on medium {sum(r['right'] for r in skipped):7} right")


def money():
    print("         right     due      paid  too much  too little    AI cost")
    for name, w in (("low", LOW), ("medium", MEDIUM)):
        d = [r["got"] - r["due"] for r in w.values()]
        print(f"{name:7} {sum(r['right'] for r in w.values()):3}/{len(w)} {sum(r['due'] for r in w.values()):8.2f} {sum(r['got'] for r in w.values()):8.2f} {sum(x for x in d if x > 0):8.2f} {-sum(x for x in d if x < 0):10.2f}   {100 * cost(w.values()):.2f} cents")


def repair():
    tokens = lambda w: sum(r["tin"] + r["tout"] for r in w.values())
    for name, w in (("low", LOW), ("low, and a second AI checks", CHECK), ("medium", MEDIUM)): print(f"{name:28} {sum(r['right'] for r in w.values())} of {len(w)} right   {tokens(w) / tokens(LOW):.1f}x tokens")


def sort():
    ok = [r for r in SORT.values() if r["talk"][0]["answer"].strip() == r["kind"]]
    for k in ("BROKEN", "WRONG", "BACK", "LATE"): print(f"{k:8} {sum(r['kind'] == k for r in ok):3} of {sum(r['kind'] == k for r in SORT.values())}")
    print(f"\n{len(ok)} of {len(SORT)} sorted right, on low. The longest answer: {max(r['talk'][0]['tout'] for r in SORT.values())} tokens, thinking included")


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else ""
    if a.isdigit() and int(a) in LOW: one(int(a))
    elif a in ("wrong", "dates", "thought", "money", "repair", "sort"): globals()[a]()
    else: print(__doc__)
