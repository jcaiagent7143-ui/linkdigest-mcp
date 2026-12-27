"""Teaches both parts, from nothing. On an Apple M4 the default takes about the time it prints at the end.

python train.py                  # the full lesson
python train.py --pictures 2000 --rounds 1500     # a quick try
"""
import argparse, time
from model import NO_WORD, STEPS, Guesser, Squeezer, add_noise
import torch
import torch.nn.functional as F
from pictures import COLOURS, SHAPES, make

ap = argparse.ArgumentParser()
ap.add_argument("--pictures", type=int, default=12000); ap.add_argument("--squeeze-rounds", type=int, default=2500); ap.add_argument("--rounds", type=int, default=9000)
ap.add_argument("--out", default="tiny_sd.pt"); ap.add_argument("--seed", type=int, default=0)
o = ap.parse_args(); torch.manual_seed(o.seed)
dev = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
begin = time.time(); clock = lambda: f"{int(time.time() - begin) // 60:02d}:{int(time.time() - begin) % 60:02d}"
vocabulary = ["(nothing)", *COLOURS, *SHAPES]

print(f"{clock()}  drawing {o.pictures:,} pictures on {dev} ...", flush=True)
pics, pairs = make(o.pictures, seed=o.seed, device=dev)
words = torch.stack([pairs[:, 0] + 1, pairs[:, 1] + 1 + len(COLOURS)], 1).to(dev); pics = pics.to(dev)

squeezer = Squeezer().to(dev); size = lambda m: sum(p.numel() for p in m.parameters())
print(f"{clock()}  part 1: the squeezer ({size(squeezer):,} numbers to learn)", flush=True)
opt = torch.optim.AdamW(squeezer.parameters(), lr=1e-3); plan = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=o.squeeze_rounds)
for i in range(1, o.squeeze_rounds + 1):
    x = pics[torch.randint(len(pics), (64,), device=dev)]
    code = squeezer.into(x * 2 - 1); back = squeezer.back(code + 0.05 * torch.randn_like(code))
    loss = F.l1_loss(back, x * 2 - 1) + 1e-4 * (code ** 2).mean()
    opt.zero_grad(); loss.backward(); opt.step(); plan.step()
    if i == 1 or i % 250 == 0:
        print(f"{clock()}  round {i:5d}   difference after squeezing and opening {loss.item() / 2:.4f}", flush=True)
squeezer.eval()
with torch.no_grad():
    codes = torch.cat([squeezer.into(p * 2 - 1) for p in pics.split(256)])
    squeezer.mid.copy_(codes.mean((0, 2, 3), keepdim=True)); squeezer.wide.copy_(codes.std((0, 2, 3), keepdim=True))
    codes = (codes - squeezer.mid) / squeezer.wide

guesser = Guesser(len(vocabulary)).to(dev); slow = Guesser(len(vocabulary)).to(dev); slow.load_state_dict(guesser.state_dict())
print(f"{clock()}  part 2: the guesser ({size(guesser):,} numbers to learn)", flush=True)
opt = torch.optim.AdamW(guesser.parameters(), lr=1e-3, weight_decay=0.01); plan = torch.optim.lr_scheduler.OneCycleLR(opt, 1e-3, total_steps=o.rounds, pct_start=0.05)
total, log = 0.0, []
for i in range(1, o.rounds + 1):
    pick = torch.randint(len(codes), (128,), device=dev); code, said = codes[pick], words[pick].clone()
    said[torch.rand(128, device=dev) < 0.1] = NO_WORD                       # sometimes the words are hidden
    t = torch.randint(STEPS, (128,), device=dev); noise = torch.randn_like(code)
    guess = guesser(add_noise(code, noise, t), t, said)                     # 1. add noise  2. guess it
    loss = F.mse_loss(guess, noise)                                         # 3. how wrong was the guess?
    opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(guesser.parameters(), 1.0); opt.step(); plan.step()
    with torch.no_grad():                                                   # a slow average of itself paints calmer
        keep = min(0.999, i / (i + 100))
        for a, b in zip(slow.parameters(), guesser.parameters()):
            a.lerp_(b, 1 - keep)
    total += loss.detach()
    if i == 1 or i % 250 == 0:
        mean = (total / (1 if i == 1 else 250)).item(); total = 0.0; log.append((i, mean))
        print(f"{clock()}  round {i:5d}   error of the guess {mean:.4f}", flush=True)

half = lambda m: {k: v.detach().cpu().half() for k, v in m.state_dict().items()}
torch.save({"squeezer": half(squeezer), "guesser": half(slow), "words": vocabulary, "log": log, "seconds": time.time() - begin, "pictures": o.pictures}, o.out)
print(f"{clock()}  saved {o.out}. Now: python paint.py \"blue cube\"", flush=True)
