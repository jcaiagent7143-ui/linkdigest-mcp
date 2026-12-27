"""python paint.py "blue cube"                         -> blue-cube.png, and blue-cube-steps.png: how it came out of the noise
python paint.py "blue cube" --guidance 0            the words are ignored; 15 = too strong
python paint.py "blue cube" --steps 3 --seed 7      three rounds only, another start
"""
import argparse, os
from model import Guesser, Squeezer, paint
import torch
from pictures import save_png, sheet

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path=None):
    dev = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
    kept = torch.load(path or os.path.join(HERE, "tiny_sd.pt"), map_location="cpu", weights_only=True)
    squeezer, guesser = Squeezer(), Guesser(len(kept["words"]))
    squeezer.load_state_dict({k: v.float() for k, v in kept["squeezer"].items()}); guesser.load_state_dict({k: v.float() for k, v in kept["guesser"].items()})
    return squeezer.to(dev).eval(), guesser.to(dev).eval(), kept["words"], dev


def numbers(text, vocabulary):
    """"blue cube" -> [3, 8]. A word it never saw counts as nothing said."""
    said = text.lower().replace("a ", " ").split(); known = [vocabulary.index(w) if w in vocabulary else 0 for w in said]
    split = 7; colour = next((k for k in known if 0 < k < split), 0); shape = next((k for k in known if k >= split), 0)
    return [colour, shape], [w for w, k in zip(said, known) if not k]


def noise(seed, n=1):
    """The same seed is always the same noise, on every machine."""
    return torch.randn(n, 4, 16, 16, generator=torch.Generator().manual_seed(seed))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("words", nargs="+"); ap.add_argument("--guidance", type=float, default=2.0); ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1); ap.add_argument("--out", default="")
    o = ap.parse_args(); o.words = " ".join(o.words); squeezer, guesser, vocabulary, dev = load()
    ids, unknown = numbers(o.words, vocabulary)
    if unknown:
        print("It never learned:", ", ".join(unknown), "\nIt knows:", " ".join(vocabulary[1:]))
    seen = []
    code = paint(guesser, torch.tensor([ids], device=dev), noise(o.seed).to(dev), o.steps, o.guidance, watch=lambda i, c, clean: seen.append(squeezer.open(c)[0].cpu()))
    name = o.out or o.words.replace(" ", "-")
    save_png(f"{name}.png", squeezer.open(code)[0], zoom=8)
    pick = [round(i * (len(seen) - 1) / 7) for i in range(8)] if len(seen) > 8 else range(len(seen))
    save_png(f"{name}-steps.png", sheet(torch.stack([seen[i] for i in pick]), 8), zoom=3)
    print(f"Saved {name}.png and {name}-steps.png  (rounds {o.steps}, guidance {o.guidance:g}, seed {o.seed})")
