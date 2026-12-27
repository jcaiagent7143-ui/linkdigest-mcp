"""The same trick on a neural network: the learning rate is selected together with the weights.
Standard library only: python3 train.py

This is Population Based Training (Jaderberg et al., 2017) in its smallest form. Task: tell two spirals apart.

  fixed      eight networks, eight learning rates, nothing is ever changed
  recursive  every 25 steps the two worst copy the two best, weights AND learning rate, and change the rate a little
"""
import math
import random

H = 16                                            # neurons in each of the two hidden layers


def spirals(rng, n):
    out = []
    for i in range(n):
        t, c = rng.random() * 2.2 + .25, i % 2
        a = t * 2.6 + c * math.pi
        out.append((t * math.cos(a) / 2.4 + rng.gauss(0, .02), t * math.sin(a) / 2.4 + rng.gauss(0, .02), c))
    return out


def new(rng):
    layer = lambda i, o: [[rng.gauss(0, 1 / math.sqrt(i)) for _ in range(i + 1)] for _ in range(o)]
    return [layer(2, H), layer(H, H), layer(H, 1)]


def forward(net, x):
    acts = [x]
    for k, layer in enumerate(net):
        x = [sum(w * v for w, v in zip(row, x)) + row[-1] for row in layer]
        if k < 2:
            x = [math.tanh(v) for v in x]
        acts.append(x)
    return acts


def loss(net, data):
    t = 0
    for a, b, c in data:
        z = forward(net, [a, b])[-1][0]
        t += math.log1p(math.exp(-abs(z))) + max(z, 0) - z * c
    return t / len(data)


def step(net, batch, rate):
    grads = [[[0.0] * len(r) for r in layer] for layer in net]
    for a, b, c in batch:
        acts = forward(net, [a, b])
        z = max(-60, min(60, acts[-1][0]))
        d = [1 / (1 + math.exp(-z)) - c]
        for k in (2, 1, 0):
            x = acts[k]
            for j, row in enumerate(grads[k]):
                for i, v in enumerate(x):
                    row[i] += d[j] * v
                row[-1] += d[j]
            if k:
                d = [(1 - v * v) * sum(net[k][j][i] * d[j] for j in range(len(d))) for i, v in enumerate(x)]
    for L, G in zip(net, grads):
        for r, g in zip(L, G):
            for i in range(len(r)):
                r[i] -= rate * max(-1, min(1, g[i] / len(batch)))


def copy(net):
    return [[r[:] for r in layer] for layer in net]


def train(recursive, seed=1, steps=1500, rates=None, every=25):
    rng = random.Random(seed)
    data, check = spirals(rng, 240), spirals(rng, 120)          # the judge uses points the networks never train on
    nets = [new(rng) for _ in range(8)]
    rates = list(rates or [10 ** rng.uniform(-4, -2) for _ in nets])
    log = []
    for t in range(1, steps + 1):
        for n, r in zip(nets, rates):
            step(n, rng.sample(data, 16), r)
        if t % every == 0:
            score = [loss(n, check) for n in nets]
            order = sorted(range(8), key=score.__getitem__)
            log.append((t, score[order[0]], rates[order[0]], score[:], rates[:]))
            if recursive:
                for good, bad in zip(order[:2], order[:-3:-1]):
                    nets[bad] = copy(nets[good])                 # keep what works
                    rates[bad] = rates[good] * rng.choice([.5, 2])   # improve the improver
    return log


if __name__ == "__main__":
    for rec in (False, True):
        for seed in (1, 2, 3):
            log = train(rec, seed)
            print("recursive" if rec else "fixed    ", seed, *(f"{t}:{l:.3f}/{r:.2g}" for t, l, r, *_ in log if t in (25, 250, 500, 1000, 1500)))
