"""How often is the picture what the words said? 480 pictures for every setting, judged by a second small net that
learned from pictures with the right names. python count.py   (writes count.json)"""
import json, time
from model import paint
import torch
import torch.nn as nn
import torch.nn.functional as F
from paint import load, noise
from pictures import COLOURS, HELD_OUT, SHAPES, make, save_png, sheet

squeezer, guesser, vocabulary, dev = load(); torch.manual_seed(0); names = list(COLOURS); begin = time.time()
every = [(c, s) for c in range(len(names)) for s in range(len(SHAPES))]
judge = nn.Sequential(nn.Conv2d(3, 32, 5, 2, 2), nn.ReLU(), nn.Conv2d(32, 64, 3, 2, 1), nn.ReLU(), nn.Conv2d(64, 96, 3, 2, 1), nn.ReLU(), nn.Flatten(), nn.Linear(96 * 64, 128), nn.ReLU(), nn.Linear(128, len(names) + len(SHAPES))).to(dev)
pics, pairs = make(6000, seed=77, device=dev, pairs=every); pics, pairs = pics.to(dev), pairs.to(dev)
with torch.no_grad():       # the judge must know the squeezer's soft edges too
    soft = torch.cat([squeezer.open(squeezer.squeeze(p)).clamp(0, 1) for p in pics.split(200)])
opt = torch.optim.Adam(judge.parameters(), 1e-3)
for i in range(1500):
    k = torch.randint(5400, (128,), device=dev); x = (soft if i % 2 else pics)[k]; y = judge(x + 0.02 * torch.randn_like(x))
    loss = F.cross_entropy(y[:, :len(names)], pairs[k, 0]) + F.cross_entropy(y[:, len(names):], pairs[k, 1]); opt.zero_grad(); loss.backward(); opt.step()


@torch.no_grad()
def right(x, want):
    y = judge(x.clamp(0, 1)); return (y[:, :len(names)].argmax(1) == want[:, 0]) & (y[:, len(names):].argmax(1) == want[:, 1])


out = {"judge on 600 new pictures": right(soft[5400:], pairs[5400:]).float().mean().item(), "settings": {}}
print("the judge itself is right on", f"{out['judge on 600 new pictures']:.1%}", "of 600 pictures it had not seen")


def run(pairs, n_each, steps, guidance, first=1000):
    want = torch.tensor([p for p in pairs for _ in range(n_each)], device=dev); ids = torch.stack([want[:, 0] + 1, want[:, 1] + 1 + len(names)], 1)
    start = torch.cat([noise(first + i) for i in range(len(want))]).to(dev); ok, last = [], []
    for a, b in zip(ids.split(120), start.split(120)):
        last.append(squeezer.open(paint(guesser, a, b, steps, guidance)))
    pics = torch.cat(last); return right(pics, want).float().mean().item(), pics


known = [p for p in every if (names[p[0]], SHAPES[p[1]]) not in HELD_OUT]; new = [p for p in every if p not in known]
for label, pairs_, each, steps, guidance in [(f"guidance {g:g}, 30 rounds", known, 20, 30, g) for g in (0, 1, 2, 3, 5, 7.5, 15)] + [(f"guidance 2, {s} rounds", known, 20, s, 2.0) for s in (1, 2, 3, 5, 10, 20, 50)] + [("never shown together, guidance 2, 30 rounds", new, 100, 30, 2.0)]:
    share, pics = run(pairs_, each, steps, guidance); out["settings"][label] = {"right": share, "pictures": len(pics)}
    print(f"{label:46s} {share:6.1%} of {len(pics)} pictures are what the words said", flush=True)
    if label.startswith("never"):
        save_png("never-shown.png", sheet(torch.cat([pics[:10], pics[100:110]]), 10), zoom=3)
out["seconds"] = time.time() - begin
json.dump(out, open("count.json", "w"), indent=1)
