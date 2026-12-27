"""The loop for your own agent. Standard library only: python3 loop.py runs it on a small job: clean up messy prices.

Plug in four things:
  propose(parent)  -> a new version. For an agent: let the parent read its failed tests and edit its own prompt, tools or code
  works(version)   -> False if it is broken (does not start, cannot edit any more)
  stages           -> [(test, bar), ...], cheap first; a version below a bar never sees the expensive tests
  outside(version) -> the judge that no version may read, edit or optimise against

Parents are chosen as in the Darwin Goedel Machine (arXiv 2505.22954, appendix C.2): good score, few children, everybody keeps a chance.
"""
import math
import random


def evolve(first, propose, works, stages, outside, rounds=80, rng=random):
    def score(v):
        s = 0.0
        for test, bar in stages:                 # cheap tests first
            s = test(v)
            if s < bar:
                break
        return s

    archive = [dict(v=first, score=score(first), kids=0)]
    for _ in range(rounds):
        weight = [1 / (1 + math.exp(-10 * (a["score"] - .5))) / (1 + a["kids"]) for a in archive]
        parent = rng.choices(archive, weight)[0]   # good score, few children
        child = propose(parent["v"])               # it rewrites itself
        if works(child):
            parent["kids"] += 1
            archive.append(dict(v=child, score=score(child), kids=0))   # keep every version that works
    best = sorted(archive, key=lambda a: -a["score"])[:5]
    return max(best, key=lambda a: outside(a["v"])), archive           # the outside judge has the last word


if __name__ == "__main__":
    # The "agent" is a list of cleaning steps plus one number: how many steps it changes at a time.
    STEPS = {
        "strip": str.strip, "lower": str.lower, "no commas": lambda s: s.replace(",", ""), "no $": lambda s: s.replace("$", ""),
        "no usd": lambda s: s.replace("usd", ""), "o to 0": lambda s: s.replace("o", "0"), "no _": lambda s: s.replace("_", ""),
        "no only": lambda s: s.replace("only", ""), "reverse": lambda s: s[::-1], "no zeros": lambda s: s.replace("0", ""),
        "half": lambda s: s[:len(s) // 2], "upper": str.upper,
    }

    def task(rng):
        n = rng.randint(1000, 99999)
        s = str(n)
        for mess in rng.sample([lambda s: f"{n:,}", lambda s: "$" + s, lambda s: "USD " + s, lambda s: s + " only", lambda s: s.replace("0", "O"),
                                lambda s: "  " + s + " ", lambda s: s[:2] + "_" + s[2:]], rng.randint(0, 3)):
            s = mess(s)
        return s, str(n)

    def solve(steps, s):
        for name in steps:
            s = STEPS[name](s)
        return s

    share = lambda tasks: lambda v: sum(solve(v[0], q) == a for q, a in tasks) / len(tasks)

    ends = []
    for seed in range(21):
        rng = random.Random(seed)
        tasks, hidden = [task(rng) for _ in range(200)], [task(rng) for _ in range(500)]

        def propose(v):
            steps, k = list(v[0]), max(1, round(v[1] * math.exp(rng.gauss(0, .7))))     # it also changes how much it changes
            for _ in range(min(k, 6)):
                if steps and rng.random() < .4:
                    steps.pop(rng.randrange(len(steps)))
                else:
                    steps.insert(rng.randint(0, len(steps)), rng.choice(list(STEPS)))
            return tuple(steps), k

        stages = [(share(tasks[:10]), .05), (share(tasks[:60]), .4), (share(tasks), 1)]     # 10 tasks, then 60, then all 200
        best, archive = evolve(((), 1), propose, lambda v: len(v[0]) <= 20, stages, share(hidden), 1000, rng)
        ends.append(share(hidden)(best["v"]))
        if seed == 0:
            print("one agent it found:", " > ".join(best["v"][0]))
    print(f"hidden tasks solved: {share(hidden)(((), 1)):.0%} by the empty agent, {sorted(ends)[10]:.0%} after 1000 rounds (median of 21 runs, {min(ends):.0%} to {max(ends):.0%})")
