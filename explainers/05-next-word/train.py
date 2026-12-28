"""Two small causal transformers. No pretrained parameters."""
from pathlib import Path
from time import monotonic
import warnings

warnings.filterwarnings("ignore", message="Failed to initialize NumPy")
import torch
from torch import nn
from torch.nn import functional as F
from stories import ROWS, WORDS, LETTERS, NAMES

torch.set_num_threads(1)
FILE = Path(__file__).with_name("writer.pt")
WINDOW = 32


class Writer(nn.Module):
    def __init__(self, pieces, width):
        super().__init__()
        self.pieces = pieces
        self.index = {w: i for i, w in enumerate(pieces)}
        self.word = nn.Embedding(len(pieces), width)
        self.place = nn.Embedding(WINDOW, width)
        self.blocks = nn.Sequential(*[Block(width) for _ in range(2)])
        self.read = nn.Sequential(nn.LayerNorm(width), nn.Linear(width, len(pieces)))

    def forward(self, x):
        h = self.word(x) + self.place(torch.arange(x.size(1)))
        return self.read(self.blocks(h))

    @torch.inference_mode()
    def scores(self, parts):
        ids = [self.index[p] for p in parts[-WINDOW:]]
        return self(torch.tensor([ids]))[0, -1].tolist()


class Block(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.ask = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, 3*d))
        self.mix = nn.Linear(d, d)
        self.edit = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, 2*d), nn.GELU(), nn.Linear(2*d, d))

    def forward(self, x):
        # Each position can use only itself and earlier pieces.
        q, k, v = self.ask(x).chunk(3, dim=-1)
        x = x + self.mix(F.scaled_dot_product_attention(q, k, v, is_causal=True))
        return x + self.edit(x)


def models():
    return Writer(WORDS, 48), Writer(LETTERS, 24)


def load():
    nets = models()
    for net, state in zip(nets, torch.load(FILE, weights_only=True, map_location="cpu")):
        net.load_state_dict(state)
        net.eval()
    return nets


def fit(net, rows, steps, batch):
    # Shift by one place. Ignore padding in the loss.
    length = max(map(len, rows))
    data = torch.full((len(rows), length), -100)
    for i, row in enumerate(rows):
        data[i, :len(row)] = torch.tensor([net.index[w] for w in row])
    opt = torch.optim.AdamW(net.parameters(), lr=.005)
    for step in range(steps):
        if step == steps * 4 // 5:
            opt.param_groups[0]["lr"] = .001
        x = data[torch.randint(len(rows), (batch,))]
        scores = net(x[:, :-1].clamp_min(0))
        loss = F.cross_entropy(scores.flatten(0, 1), x[:, 1:].flatten())
        opt.zero_grad()
        loss.backward()
        opt.step()
        if step in (0, steps//2, steps-1):
            print(f"step {step+1:4}   batch loss {loss.item():.4f}", flush=True)


if __name__ == "__main__":
    start = monotonic()
    torch.manual_seed(37)
    story, name = models()
    print("CPU • torch", torch.__version__, "• seed 37")
    print(len(ROWS), "stories,", len(WORDS), "pieces")
    fit(story, ROWS, 380, 48)
    print(len(NAMES), "practice names")
    fit(name, [n+"." for n in NAMES], 220, 32)
    torch.save([story.state_dict(), name.state_dict()], FILE)
    print(FILE.name, FILE.stat().st_size, "bytes,", round(monotonic()-start, 2), "seconds")
