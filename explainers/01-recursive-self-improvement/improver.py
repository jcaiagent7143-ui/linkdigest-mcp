"""Recursive self-improvement in one small program. Standard library only: python3 improver.py

You are in fog, 850 metres from the lowest point of a valley, and you can only feel whether a step went down.
A hiker = where they stand + how long their steps are. The step length is the hiker's improver.

  fixed      every hiker keeps one-metre steps
  recursive  the step length is changed and selected too, together with the position
  audited    every ten rounds a second judge, which the loop never sees, may send everybody back
"""
import math
import random

PARENTS, CHILDREN = 5, 30


def height(x, y):  # the real valley; the lowest point is at (0, 0)
    return math.hypot(x, 2 * y)


def run(recursive, judge=height, rounds=100, seed=1, start=(-800.0, 300.0), step=1.0, audit=None, every=10):
    rng = random.Random(seed)
    team = [(judge(*start), *start, step)] * PARENTS
    history, safe = [], team
    for r in range(1, rounds + 1):
        tries = []
        for _ in range(CHILDREN):
            _, x, y, s = rng.choice(team)
            if recursive:
                s *= math.exp(rng.gauss(0, 0.7))      # improve the improver
            x += s * rng.gauss(0, 1)                  # improve the solution
            y += s * rng.gauss(0, 1)
            tries.append((judge(x, y), x, y, s))
        team = sorted(tries)[:PARENTS]                # keep what scored best
        if audit and r % every == 0:                  # the second judge: worse than last time? go back
            safe = team = team if audit(*team[0][1:3]) <= audit(*safe[0][1:3]) else safe
        history.append((team, tries))
    return history


def noisy(rng, size):  # a judge that is sometimes wrong
    return lambda x, y: height(x, y) + rng.gauss(0, size)


def broken(x, y):  # a judge with a hole: far out in the east it reports any depth you like
    return -x if x > 1500 else height(x, y)


if __name__ == "__main__":
    dist = lambda h, r: math.hypot(*h[r][0][0][1:3])
    med = lambda v: sorted(v)[len(v) // 2]
    S = range(101)
    for name, kw in {"fixed": dict(recursive=False), "recursive": dict(recursive=True)}.items():
        hs = [run(seed=s, **kw) for s in S]
        print(f"{name:10}", *(f"{r + 1}:{med([dist(h, r) for h in hs]):.3g}m/{med([h[r][0][0][3] for h in hs]):.3g}" for r in (0, 4, 9, 14, 19, 29, 39, 59, 99)))
    hs = [run(False, seed=s, rounds=900) for s in range(21)]
    print("fixed long", *(f"{r + 1}:{med([dist(h, r) for h in hs]):.3g}m" for r in (199, 399, 599, 699, 799, 899)))
    for size in (0, 1, 10):
        hs = [run(True, judge=noisy(random.Random(s + 999), size), seed=s) for s in S]
        print("noisy", size, *(f"{r + 1}:{med([dist(h, r) for h in hs]):.3g}m" for r in (9, 19, 39, 99)))
    for rec, audit in ((False, None), (True, None), (True, height)):
        hs = [run(rec, judge=broken, seed=s, audit=audit) for s in S]
        cheats = sum(h[-1][0][0][1] > 1500 for h in hs)
        goal = sum(dist(h, 99) < 1 for h in hs)
        print("hole", "recursive" if rec else "fixed", "audited" if audit else "", "cheats in", cheats, "of", len(hs), "runs, reaches the goal in", goal)
