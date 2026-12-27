"""python count.py > counts.txt   |   Each row counts correct answers."""
import sys
from statistics import median
from train import train, examples, groups, PREFIX
from model import (DEVICES, LIGHT, SOUND, VISUAL, AUDIO, INDEX, Reader, DEMO,
                   encode, inspect, load, torch, FILE)

N = 20


def rule(text):
    # A hand-written rival that knows the whole grammar and the device classes.
    names = [w for w in text.split() if w in DEVICES][-2:]
    clue = text.split()[-1]
    if clue in VISUAL or clue in AUDIO:
        return next(w for w in names if w in (LIGHT if clue in VISUAL else SOUND))
    return names[0 if clue == "higher" else 1]


@torch.no_grad()
def test(net, data):
    right = [0] * 6
    for x, y in data:
        scores, shares, _ = net(x)
        guess = scores.argmax(1)
        order = (x[:, -1] == INDEX["higher"]) | (x[:, -1] == INDEX["lower"])
        top = shares.argmax(1)
        # Control: block 'it', or 'above' if 'it' itself has the largest share.
        other = (x == INDEX["it"]).long().argmax(1)
        other = torch.where(top == other, (x == INDEX["above"]).long().argmax(1), other)
        a = net(x, top)[0].argmax(1)
        b = net(x, other)[0].argmax(1)
        for i, hit in enumerate([guess == y, (guess == y) & order,
                                 a == y, b == y, a != guess, b != guess]):
            right[i] += int(hit.sum())
    return right


@torch.no_grad()
def trace():
    model = load()
    print("bytes", FILE.stat().st_size, "parameters", sum(p.numel() for p in model.parameters()))
    print("question / badge width", model.question.embedding_dim, "message width", model.message.embedding_dim)
    torch.manual_seed(0)
    print("before", inspect(Reader(), DEMO))
    for note in [DEMO, DEMO.replace("flickers", "crackles"), "lamp above speaker it flickers",
                 "the radio is above the lamp it crackles", "the sign is above the mic it dims",
                 PREFIX + DEMO, "the lamp is above the speaker it is higher",
                 "the speaker is above the lamp it is higher"]:
        r = inspect(model, note)
        print(note, r)
        if note == DEMO:
            x = encode([r["words"]])
            v = model.message(x)[0, :, 0]
            pieces = torch.tensor(r["shares"]) * v
            print("message column 0", v.tolist(), "parts", pieces.tolist(), "mix", float(pieces.sum()))
            print("total %", round(sum(r["shares"])*100, 3))
            for args in [dict(ask=6), dict(block=1), dict(block=6), dict(sharp=0),
                         dict(sharp=0.25), dict(sharp=2)]:
                print(args, inspect(model, note, **args))


def extras():
    model = load()
    print("square table growth", (2*len(DEMO.split()))**2 // len(DEMO.split())**2)
    for note, opts in [(DEMO.replace("flickers", "crackles"), {"sharp": 2}),
                       ("the speaker is above the lamp it is higher", {"block": 1}),
                       ("the lamp is above the bulb it dims", {}),
                       (PREFIX+DEMO, {"block": 18})]:
        print(note, opts, inspect(model, note, **opts))


def main():
    trace()
    seen = set(dict(examples()))
    held = [dict(examples(True, long)) for long in (False, True)]
    assert seen.isdisjoint(held[0]) and seen.isdisjoint(held[1])
    print("training", len(seen), "test overlap 0")
    sets = [list(groups(True, long)) for long in (False, True)]
    for name, rows in zip(["short", "long"], held):
        lengths = [len(s.split()) for s in rows]
        print(name, len(rows), "length", min(lengths), max(lengths), "order",
              sum(s.endswith(("higher", "lower")) for s in rows),
              "rule", sum(rule(s) == DEVICES[y] for s, y in rows.items()))
    print("columns per set: right, order right, block top right, block control right,"
          " top flips, control flips, average right, no place right, no place order right")
    print("saved", [test(load(), data) for data in sets])
    runs = []
    for seed in range(N):
        full, avg, bare = train(seed), train(seed, average=True), train(seed, positions=False)
        row = [test(full, d) + test(avg, d)[:1] + test(bare, d)[:2] for d in sets]
        runs.append(row)
        print(seed, *row, flush=True)
    for i, name in enumerate(["short", "long"]):
        cols = list(zip(*(r[i] for r in runs)))
        for f in [min, median, max, sum]:
            print(name, f.__name__, *(f(c) for c in cols))
        print(name, N, "seeds | median %", *(round(100*median(c)/len(held[i]), 1) for c in cols[:1]+cols[2:8]))
        print(name, "average wins", sum(a > b for a,b in zip(cols[6], cols[0])))
    print("order only | short median %", *(round(median([r[0][j] for r in runs])*100/192, 1) for j in [1,8]))


if __name__ == "__main__":
    extras() if "--extras" in sys.argv else main()
