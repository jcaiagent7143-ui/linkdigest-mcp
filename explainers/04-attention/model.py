"""One question at a time. The final word is trained to name a device."""
import re
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message="Failed to initialize NumPy")
import torch
from torch import nn

torch.set_num_threads(1)
LIGHT = "lamp bulb sign light beacon spotlight".split()
SOUND = "speaker radio mic amp buzzer horn".split()
DEVICES = LIGHT + SOUND
VISUAL = "flickers flashes dims".split()
AUDIO = "crackles hisses pops".split()
CLUES = VISUAL + AUDIO + ["higher", "lower"]
WORDS = DEVICES + CLUES + "the a is above it on stage near door by wall at back".split()
INDEX = {w: i for i, w in enumerate(WORDS)}
LIMIT = 64
FILE = Path(__file__).with_name("reader.pt")
DEMO = "The lamp is above the speaker. It flickers."


def parse(text):
    words = re.sub(r"[.,!?;:]", " ", text.lower()).split()
    if not words:
        raise ValueError("Type a note in the box.")
    unknown = list(dict.fromkeys(w for w in words if w not in INDEX))
    if unknown:
        raise ValueError("Never learned: " + ", ".join(unknown))
    if len(words) > LIMIT:
        raise ValueError(f"Use at most {LIMIT} words.")
    return words


def encode(rows):
    return torch.tensor([[INDEX[w] for w in row] for row in rows])


def attend(question, badges, messages, blocked=None, sharp=1.0, average=False):
    # [batch, width] asks [batch, words, width]. Block one column per row.
    scores = (question[:, None] * badges).sum(-1) / question.size(-1)**0.5
    scores = scores * (0 if average else sharp)
    if blocked is not None:
        scores = scores.scatter(1, blocked[:, None], -torch.inf)
    shares = scores.softmax(-1)
    mix = (shares[:, :, None] * messages).sum(1)
    return mix, shares, scores


class Reader(nn.Module):
    def __init__(self, average=False, positions=True):
        super().__init__()
        self.average, self.positions = average, positions
        self.question = nn.Embedding(len(WORDS), 16)
        nn.init.zeros_(self.question.weight)  # all ties before the first update
        self.badge = nn.Embedding(len(WORDS), 16)
        self.place = nn.Embedding(LIMIT, 16)
        self.message = nn.Embedding(len(WORDS), 24)
        self.read = nn.Sequential(nn.Linear(24, 48), nn.ReLU(), nn.Linear(48, len(DEVICES)))

    def forward(self, x, blocked=None, sharp=1.0):
        badges = self.badge(x)
        if self.positions:
            badges = badges + self.place(torch.arange(x.size(1)))
        mix, shares, scores = attend(self.question(x[:, -1]), badges, self.message(x),
                                     blocked, sharp, self.average)
        return self.read(mix), shares, scores


def load():
    model = Reader()
    model.load_state_dict(torch.load(FILE, map_location="cpu", weights_only=True))
    return model.eval()


@torch.no_grad()
def inspect(model, text, ask=-1, block=-1, sharp=1.0):
    words = parse(text)
    if ask == -1:
        ask = len(words) - 1
    if not 0 <= ask < len(words) or not 0 <= sharp <= 2:
        raise ValueError("Check the asking word and sharpness.")
    if block != -1 and (ask == 0 or not 0 <= block <= ask):
        raise ValueError("Leave at least one visible word.")
    x = encode([words[:ask+1]])  # later words cannot enter this row
    base = model(x, sharp=sharp)
    out, weights, scores = base if block == -1 else model(x, torch.tensor([block]), sharp)
    return dict(words=words, ask=ask, block=block, sharp=sharp,
                before=DEVICES[base[0].argmax()], answer=DEVICES[out.argmax()],
                scores=[None if i == block else v for i, v in enumerate(scores[0].tolist())],
                shares=weights[0].tolist())
