"""Change a picture you already have.   python repaint.py red-ring.png "blue ring" --change 75

The picture is hidden under noise, but only for a part, and then cleaned while your new words are looked at.
--change 100   it is hidden completely: a new picture        --change 30   it stays nearly as it was
"""
import argparse
from model import paint
import torch
from paint import load, noise, numbers
from pictures import read_png, save_png, sheet, small

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("picture"); ap.add_argument("words", nargs="+"); ap.add_argument("--change", type=float, default=75); ap.add_argument("--steps", type=int, default=30); ap.add_argument("--guidance", type=float, default=2.0); ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(); a.words = " ".join(a.words); squeezer, guesser, vocabulary, dev = load(); ids, unknown = numbers(a.words, vocabulary)
    if unknown:
        print("It never learned:", ", ".join(unknown), "\nIt knows:", " ".join(vocabulary[1:]))
    before = small(read_png(a.picture))
    with torch.no_grad():
        start = squeezer.squeeze(before[None].to(dev))
    code = paint(guesser, torch.tensor([ids], device=dev), noise(a.seed).to(dev), a.steps, a.guidance, start=start, change=min(1.0, max(0.02, a.change / 100)))
    with torch.no_grad():
        after = squeezer.open(code)[0].cpu().clamp(0, 1)
    name = a.words.replace(" ", "-") + "-repainted"; save_png(f"{name}.png", after, zoom=8); save_png(f"{name}-both.png", sheet(torch.stack([before.cpu(), after]), 2), zoom=6)
    print(f"{name}.png and {name}-both.png (before and after)")
