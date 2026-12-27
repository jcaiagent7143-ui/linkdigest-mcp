"""Generate examples. Entire light/sound pairs stay on one side of the split."""
import random
from model import (LIGHT, SOUND, DEVICES, CLUES, VISUAL, AUDIO, FILE,
                   Reader, encode, torch, inspect, DEMO)

FRAMES = ["{} above {}", "the {} above the {}", "the {} is above the {}",
          "a {} is above a {}"]
EXTRA = ["", " on stage", " near the door", " by the wall", " at the back"]
PREFIX = "the sign is above the radio on stage the bulb is above the horn by the wall "


def examples(test=False, long=False):
    for i, light in enumerate(LIGHT):
        for j, sound in enumerate(SOUND):
            if ((j-i) % len(SOUND) in (0, 1)) != test:
                continue
            for top, bottom in [(light, sound), (sound, light)]:
                for frame in FRAMES:
                    for extra in ([""] if test else EXTRA):
                        pair = frame.format(top, bottom) + extra
                        for clue in CLUES:
                            target = light if clue in VISUAL else sound if clue in AUDIO else (
                                top if clue == "higher" else bottom)
                            end = " it is " if clue in ("higher", "lower") else " it "
                            note = (PREFIX if long else "") + pair + end + clue
                            yield note, DEVICES.index(target)


def groups(test=False, long=False):
    buckets = {}
    for text, label in examples(test, long):
        row = text.split()
        buckets.setdefault(len(row), []).append((row, label))
    for batch in buckets.values():
        rows, labels = zip(*batch)
        yield encode(rows), torch.tensor(labels)


def train(seed=0, average=False, positions=True, log=False):
    torch.manual_seed(seed)
    rng = random.Random(seed)
    net = Reader(average, positions)
    data = list(groups())
    opt = torch.optim.AdamW(net.parameters(), lr=0.035)
    for step in range(601):
        if log and step % 100 == 0:
            with torch.no_grad():
                hits = sum(int((net(x)[0].argmax(1) == y).sum()) for x, y in data)
                print(f"step {step:3}   training right {hits}/{sum(len(y) for _, y in data)}",
                      flush=True)
        if step == 600:
            break
        x, y = rng.choice(data)
        idx = torch.randint(len(y), (96,))
        loss = torch.nn.functional.cross_entropy(net(x[idx])[0], y[idx])
        opt.zero_grad()
        loss.backward()
        opt.step()
    return net.eval()


if __name__ == "__main__":
    print("CPU | seed 0 | training from scratch | torch", torch.__version__, flush=True)
    model = train(log=True)
    torch.save(model.state_dict(), FILE)
    print(FILE.name, FILE.stat().st_size, "bytes")
    print(DEMO, inspect(model, DEMO))
