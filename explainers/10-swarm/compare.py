"""Two jobs, one AI or a swarm, ten rounds each. Code checks every answer.

    python3 compare.py              run everything again (about 15 minutes; every round counts against your plan)
    python3 compare.py steps one    only one job, one way
    python3 compare.py table        only print the table from runs.jsonl
"""
import json, re, sys, time

from jobs import NOTES, chain, pile
from swarm import ask, late, split, swarm

STEPS = "Do the steps in order, one after the other. The number starts at {s}. Send only the number at the end, on the last line."
PART = ("A number goes through a long list of steps. You have only the part below; you don't know the number at the start of your part. "
        "Say briefly what your part does to the number, so that somebody else can put all parts together.")
JOIN = ("A number starts at {s} and goes through a long list of steps. {n} helpers each had one part of the list, in this order. "
        "What is the number at the end? Send only the number, on the last line.")


def last(text):
    found = re.findall(r"-?\d+", text)
    return int(found[-1]) if found else None


def notes(way, seed):
    lines, key = pile(seed, 240)
    said = late(ask(NOTES + "\n\n" + "\n".join(lines)) if way == "one" else swarm(NOTES, split(lines), "\n".join))
    return dict(right=said == key, missed=len(set(key) - set(said)), wrong=len(set(said) - set(key)), late=len(key))


def steps(way, seed):
    start, lines, end = chain(seed, 64)
    if way == "one":
        said = last(ask(STEPS.format(s=start) + "\n\n" + "\n".join(lines)))
    else:
        put = lambda answers: ask(JOIN.format(s=start, n=len(answers)) + "\n\n" + "\n\n".join(f"Part {i}:\n{p}" for i, p in enumerate(answers, 1)))
        said = last(swarm(PART, split(lines), put))
    return dict(right=said == end, said=said, end=end)


def table(rows):
    print("| Job | Who | Right | Middle time |\n| --- | --- | --- | --- |")
    for job, name in (("notes", "240 notes, which came late?"), ("steps", "64 steps with one number")):
        for way, who in (("one", "one AI"), ("swarm", "a swarm of 8")):
            r = [x for x in rows if x["job"] == job and x["way"] == way]
            if not r: continue
            s = sorted(x["seconds"] for x in r); mid = (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2
            print(f"| {name} | {who} | {sum(x['right'] for x in r)} of {len(r)} | {mid:.0f} s |")


if __name__ == "__main__":
    only = sys.argv[1:]
    if only == ["table"]:
        table([json.loads(l) for l in open("runs.jsonl")]); raise SystemExit
    for job in (notes, steps):
        for way in ("swarm", "one"):
            if only and only != [job.__name__, way]: continue
            for seed in range(1, 11):
                began = time.time(); row = dict(job=job.__name__, way=way, round=seed, **job(way, seed))
                row["seconds"] = round(time.time() - began, 1)
                with open("runs.jsonl", "a") as f: f.write(json.dumps(row) + "\n")
                print(row, flush=True)
