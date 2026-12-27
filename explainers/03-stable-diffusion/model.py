"""The two parts of a (tiny) Stable Diffusion.

Squeezer : picture 3 x 64 x 64  ->  small code 4 x 16 x 16  ->  picture. Twelve times fewer numbers.
Guesser  : looks at a noisy small code and guesses the noise in it. The words help it to guess.
"""
import math, warnings
warnings.filterwarnings("ignore", message="Failed to initialize NumPy")   # PyTorch says so without NumPy; nothing here needs it
import torch
import torch.nn as nn
import torch.nn.functional as F

STEPS = 1000          # how finely "a little noise" to "only noise" is divided
NO_WORD = 0           # word number 0 = "nothing was said"


def left(t):
    """How much of the picture is left at step t: 1 = all of it, 0 = nothing but noise."""
    f = lambda x: torch.cos((x / STEPS + 0.008) / 1.008 * math.pi / 2) ** 2
    return (f(t.float()) / f(torch.zeros(1, device=t.device))).clamp(1e-4, 0.9999)


def add_noise(code, noise, t):
    a = left(t)[:, None, None, None]
    return a.sqrt() * code + (1 - a).sqrt() * noise


class Block(nn.Module):
    def __init__(self, a, b, time=None):
        super().__init__()
        self.one = nn.Sequential(nn.GroupNorm(8, a), nn.SiLU(), nn.Conv2d(a, b, 3, padding=1))
        self.two = nn.Sequential(nn.GroupNorm(8, b), nn.SiLU(), nn.Conv2d(b, b, 3, padding=1))
        self.time = nn.Linear(time, b) if time else None
        self.skip = nn.Conv2d(a, b, 1) if a != b else nn.Identity()

    def forward(self, x, t=None):
        h = self.one(x)
        if self.time is not None:
            h = h + self.time(t)[:, :, None, None]
        return self.skip(x) + self.two(h)


class Squeezer(nn.Module):
    def __init__(self, w=48):
        super().__init__()
        self.into = nn.Sequential(nn.Conv2d(3, w, 3, padding=1), Block(w, w), nn.Conv2d(w, 2 * w, 4, 2, 1), Block(2 * w, 2 * w),
                                  nn.Conv2d(2 * w, 2 * w, 4, 2, 1), Block(2 * w, 2 * w), nn.GroupNorm(8, 2 * w), nn.SiLU(), nn.Conv2d(2 * w, 4, 1))
        self.back = nn.Sequential(nn.Conv2d(4, 2 * w, 3, padding=1), Block(2 * w, 2 * w), nn.Upsample(scale_factor=2), nn.Conv2d(2 * w, 2 * w, 3, padding=1),
                                  Block(2 * w, 2 * w), nn.Upsample(scale_factor=2), nn.Conv2d(2 * w, w, 3, padding=1), Block(w, w), nn.GroupNorm(8, w), nn.SiLU(), nn.Conv2d(w, 3, 3, padding=1))
        self.register_buffer("mid", torch.zeros(1, 4, 1, 1)); self.register_buffer("wide", torch.ones(1, 4, 1, 1))

    def squeeze(self, pic):
        return (self.into(pic * 2 - 1) - self.mid) / self.wide

    def open(self, code):
        return (self.back(code * self.wide + self.mid) + 1) / 2


class LookAtWords(nn.Module):
    """Cross-attention: every place in the picture asks "which word matters here?" and takes what that word says."""
    def __init__(self, ch, word, heads=4):
        super().__init__()
        self.norm, self.heads = nn.GroupNorm(8, ch), heads
        self.ask, self.key, self.says, self.out = nn.Linear(ch, ch), nn.Linear(word, ch), nn.Linear(word, ch), nn.Linear(ch, ch)

    def forward(self, x, words):
        n, c, h, w = x.shape
        cut = lambda y: y.reshape(n, -1, self.heads, c // self.heads).transpose(1, 2)
        q = cut(self.ask(self.norm(x).flatten(2).transpose(1, 2)))
        y = F.scaled_dot_product_attention(q, cut(self.key(words)), cut(self.says(words)))
        return x + self.out(y.transpose(1, 2).reshape(n, h * w, c)).transpose(1, 2).reshape(n, c, h, w)


class Guesser(nn.Module):
    def __init__(self, n_words, w=96, word=64):
        super().__init__()
        time = 4 * w; self.w = w
        self.words, self.place = nn.Embedding(n_words, word), nn.Parameter(torch.randn(1, 2, word) * 0.02)
        self.time = nn.Sequential(nn.Linear(w, time), nn.SiLU(), nn.Linear(time, time), nn.SiLU())
        self.start = nn.Conv2d(4, w, 3, padding=1)
        self.d1, self.d2, self.d3 = Block(w, w, time), Block(w, 2 * w, time), Block(2 * w, 2 * w, time)
        self.down1, self.down2 = nn.Conv2d(w, w, 4, 2, 1), nn.Conv2d(2 * w, 2 * w, 4, 2, 1)
        self.m1, self.m2 = Block(2 * w, 2 * w, time), Block(2 * w, 2 * w, time)
        self.u3, self.u2, self.u1 = Block(4 * w, 2 * w, time), Block(4 * w, w, time), Block(2 * w, w, time)
        self.look1, self.look2, self.look3, self.look4 = LookAtWords(w, word), LookAtWords(2 * w, word), LookAtWords(2 * w, word), LookAtWords(w, word)
        self.end = nn.Sequential(nn.GroupNorm(8, w), nn.SiLU(), nn.Conv2d(w, 4, 3, padding=1))

    def forward(self, code, t, words):
        half = self.w // 2; f = torch.exp(-math.log(10000) * torch.arange(half, device=code.device) / half)
        a = t.float()[:, None] * f; t = self.time(torch.cat([a.sin(), a.cos()], -1)); s = self.words(words) + self.place
        x1 = self.look1(self.d1(self.start(code), t), s)                     # 16 x 16
        x2 = self.look2(self.d2(self.down1(x1), t), s)                       # 8 x 8
        x3 = self.d3(self.down2(x2), t)                                      # 4 x 4
        x = self.m2(self.look3(self.m1(x3, t), s), t)
        x = F.interpolate(self.u3(torch.cat([x, x3], 1), t), scale_factor=2.0)
        x = F.interpolate(self.u2(torch.cat([x, x2], 1), t), scale_factor=2.0)
        return self.end(self.look4(self.u1(torch.cat([x, x1], 1), t), s))


@torch.no_grad()
def paint(guesser, words, noise, steps=30, guidance=2.0, watch=None, start=None, change=1.0):
    """From pure noise to a small code. words: (n, 2) word numbers. watch(i, code, clean) is called after every round.
    start: the small code of a picture you already have. It is hidden under noise only as far as change says (0 to 1), then cleaned."""
    n, dev, code = len(noise), noise.device, noise.clone()
    ts = torch.linspace(round((STEPS - 1) * change), 0, steps + 1, device=dev).round().long()
    if start is not None:
        a = left(ts[:1])[:, None, None, None]; code = a.sqrt() * start + (1 - a).sqrt() * noise
    for i in range(steps):
        t, nxt = ts[i].expand(n), ts[i + 1].expand(n)
        without = guesser(code, t, torch.full_like(words, NO_WORD))          # 1. guess the noise without the words
        guess = without if guidance == 0 else without + guidance * (guesser(code, t, words) - without)   # 2. and push the way the words point
        a, b = left(t)[:, None, None, None], left(nxt)[:, None, None, None]
        clean = ((code - (1 - a).sqrt() * guess) / a.sqrt()).clamp(-4, 4)    # 3. what the picture would be if the guess were right
        code = b.sqrt() * clean + (1 - b).sqrt() * guess                     # 4. go only a small step there
        if watch:
            watch(i, code, clean)
    return code
