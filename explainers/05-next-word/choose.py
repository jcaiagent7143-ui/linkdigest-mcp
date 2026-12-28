"""One draw. Pass in a uniform ticket in [0, 1). Return indices in score order."""
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import accumulate
from math import exp, log
from random import Random


def choose(scores, temp, p, ticket):
    order = sorted(range(len(scores)), key=scores.__getitem__, reverse=True)
    if temp == 0:
        return order, [1.] + [0.] * (len(order)-1), order[0]
    weights = [exp((scores[i] - scores[order[0]]) / temp) for i in order]
    ends = list(accumulate(weights))
    keep = len(order) if p == 1 else bisect_left(ends, p * ends[-1]) + 1
    shares = [w / ends[keep-1] for w in weights[:keep]] + [0.] * (len(order)-keep)
    rank = min(bisect_right(ends, ticket * ends[keep-1]), keep-1)
    return order, shares, order[rank]


def test():
    rng = Random(8)
    scores = [log(x) for x in (2, 1, 5, 2)]
    order, shares, _ = choose(scores, 1, .8, 0)
    expected = [5/9, 2/9, 2/9, 0]
    assert order == [2, 0, 3, 1] and max(abs(a-b) for a,b in zip(shares, expected)) < 1e-12
    hits = Counter(choose(scores, 1, .8, rng.random())[2] for _ in range(100_000))
    print("100000 draws, target", expected, "counts", [hits[i] for i in order])
    assert hits[1] == 0 and all(abs(hits[i]/100_000 - s) < .006 for i,s in zip(order, shares))
    assert choose([0, 0], 1, .5, .999)[1] == [1, 0]
    assert choose([0, 0], 1, 1, .5)[2] == 1
    assert choose([7, 7], 0, 1, .9)[2] == 0
    assert choose(scores, 2, 0, .99)[2] == 2


if __name__ == "__main__":
    test()
