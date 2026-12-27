"""One-number descriptions of a crossing. Run with Python and NumPy."""
import numpy as np

SEEDS = range(31)
LEVELS = (0, 1, 2)
N, D, STEPS = 128, 16, 200
RATE, MEMORY = .08, .9


def rows(rng, n, strength):
    # Two opposite lamps and independent flicker. Zero means dark background.
    side = np.tile([1., -1.], n // 2)
    rng.shuffle(side)
    def frame(s):
        noise = strength * rng.choice([-1., 1.], (n, D - 2))
        return np.column_stack((s, -s, noise))
    return frame(side), frame(-side), side


def test(z, side, rounded=True):
    # One labelled reference for each side, then 100 new cases.
    if rounded:
        z = z.round(2)
    closest = abs(z[2:, None] - z[:2]).argmin(axis=1)
    return int(sum(side[closest] == side[2:]))


def run(seed, strength, mode):
    rng = np.random.default_rng(seed)
    x, y, _ = rows(rng, N, strength)
    labels, _, a = rows(rng, 2, strength)
    exam, _, b = rows(rng, 100, strength)
    held, side = np.vstack([labels, exam]), np.r_[a, b]
    unit = lambda v: v / np.linalg.norm(v)
    w = unit(rng.normal(size=D))
    slow = w.copy()
    head = np.zeros(D if mode == 'dots' else 1)
    trace = []
    for step in range(STEPS + 1):
        z = x @ w
        if mode == 'dots':
            target = y
        elif mode == 'guard':
            target = (y @ slow)[:, None]
        else:
            target = (y @ w)[:, None]
        guess = z[:, None] * head
        diff = guess - target
        if step % 5 == 0:
            read = held @ w
            trace.append(dict(step=step, error=float(np.mean(diff**2)),
                              spread=float(read[2:].std()), score=test(read, side),
                              raw=test(read, side, False), sample=read[:8].tolist(),
                              weights=w.tolist(), copy=slow.tolist(), head=head.tolist(),
                              now=float(z[0]), guess=guess[0].tolist(),
                              target=target[0].tolist()))
        if step == STEPS:
            break
        # Derivatives of half the mean squared distance per pair.
        dw = x.T @ (diff @ head) / N
        if mode == 'bare':
            dw -= y.T @ diff[:, 0] / N
        head -= RATE * (z @ diff) / N
        w -= RATE * dw
        if mode != 'bare':
            w = unit(w)
        slow = MEMORY * slow + (1 - MEMORY) * w
    assert not np.isnan(read).any()
    return dict(trace=trace, x=x[0].tolist(), y=y[0].tolist(),
                rows=held[:8].tolist(), sides=side[:8].tolist())


def all_runs():
    return [{m:run(s, level, m)['trace'][-1]['score'] for m in ('dots','guard','bare')}
            | dict(seed=s, level=level) for s in SEEDS for level in LEVELS]


def summary(records):
    stats = []
    for level in LEVELS:
        group = [r for r in records if r["level"] == level]
        group.sort(key=lambda r: r["guard"] - r["dots"])
        stats.append(dict(middle=group[len(group)//2],
                          wins=sum(r["guard"] > r["dots"] for r in group),
                          ties=sum(r["guard"] == r["dots"] for r in group),
                          losses=sum(r["guard"] < r["dots"] for r in group),
                          failed=sum(r["guard"] <= r["bare"] for r in group)))
    return stats


if __name__ == '__main__':
    results = all_runs()
    for record in results:
        print(record)
    stats = summary(results)
    for level, result in zip(LEVELS, stats):
        print("Flicker", level, result)
    seed = stats[1]["middle"]["seed"]
    for mode in ("bare", "guard", "dots"):
        print(mode, run(seed, 1, mode)["trace"][-1])
