"""Draws the pictures the model learns from: one simple thing on a floor, 64 x 64, with light and shadow.

Nothing is downloaded. Every picture is computed here (ray marching), so you may use them for anything.
"""
import math, struct, zlib
import torch
import torch.nn.functional as F

COLOURS = {"red": (0.90, 0.16, 0.14), "green": (0.16, 0.66, 0.27), "blue": (0.15, 0.36, 0.92),
           "yellow": (0.98, 0.80, 0.12), "purple": (0.56, 0.24, 0.80), "white": (0.95, 0.95, 0.96)}
SHAPES = ["ball", "cube", "cone", "ring"]
FLOORS = torch.tensor([(0.80, 0.77, 0.72), (0.62, 0.70, 0.78), (0.74, 0.80, 0.72), (0.84, 0.74, 0.72), (0.55, 0.56, 0.62)])
# Never shown in training. If the model can draw them anyway, it has not copied: it has put two words together.
HELD_OUT = {("purple", "ring"), ("green", "cone")}


def distance(p, kind, size, turn):
    """How far each point is from the thing (negative inside). p: (n, pixels, 3)"""
    c, s = torch.cos(turn)[:, None], torch.sin(turn)[:, None]
    x, y, z = p[..., 0] * c - p[..., 2] * s, p[..., 1], p[..., 0] * s + p[..., 2] * c
    r = size[:, None]
    ball = torch.sqrt(x * x + (y - r) ** 2 + z * z + 1e-9) - r
    h = r * 0.80
    qx, qy, qz = x.abs() - h + 0.05, (y - h).abs() - h + 0.05, z.abs() - h + 0.05
    cube = torch.sqrt(qx.clamp(min=0) ** 2 + qy.clamp(min=0) ** 2 + qz.clamp(min=0) ** 2 + 1e-9) + torch.maximum(qx, torch.maximum(qy, qz)).clamp(max=0) - 0.05
    tall, wide = r * 2.1, r * 0.95
    side = torch.sqrt(x * x + z * z + 1e-9)
    norm = math.hypot(1, 0.95 / 2.1)
    cone = torch.maximum((side - wide * (1 - y / tall)) / norm, -y)
    ring_r, tube = r * 0.78, r * 0.27
    ring = torch.sqrt((torch.sqrt(x * x + (y - ring_r - tube) ** 2 + 1e-9) - ring_r) ** 2 + z * z + 1e-9) - tube
    return torch.stack([ball, cube, cone, ring]).gather(0, kind[None, :, None].expand(1, *ball.shape))[0]


@torch.no_grad()
def render(kind, colour, floor, size, turn, place, light, px=64, fine=2):
    """kind: (n,) index of the shape · colour, floor: (n, 3) · the rest: how it stands and where the light is. Gives (n, 3, px, px) in 0..1."""
    n, dev, res = len(kind), kind.device, px * fine
    eye, look = torch.tensor([0.0, 1.65, 4.3], device=dev), torch.tensor([0.0, 0.62, 0.0], device=dev)
    fwd = F.normalize(look - eye, dim=0); right = F.normalize(torch.linalg.cross(fwd, torch.tensor([0.0, 1.0, 0.0], device=dev)), dim=0); up = torch.linalg.cross(right, fwd)
    v, u = torch.meshgrid(torch.linspace(1, -1, res, device=dev), torch.linspace(-1, 1, res, device=dev), indexing="ij")
    ray = F.normalize(fwd + 0.36 * (u[..., None] * right + v[..., None] * up), dim=-1).reshape(1, -1, 3).expand(n, -1, 3)
    shift = torch.stack([place[:, 0], torch.zeros_like(size), place[:, 1]], -1)[:, None]
    thing = lambda p: distance(p - shift, kind, size, turn)
    t = torch.full(ray.shape[:2], 1.5, device=dev)
    for _ in range(56):
        p = eye + ray * t[..., None]
        t = (t + torch.minimum(thing(p), p[..., 1]).clamp(max=0.6)).clamp(max=14)
    p = eye + ray * t[..., None]
    d = thing(p); is_thing = (d < p[..., 1]) & (t < 13); is_floor = ~is_thing & (t < 13)
    e = 1e-2; axes = torch.eye(3, device=dev) * e
    normal = F.normalize(torch.stack([thing(p + a) - thing(p - a) for a in axes], -1), dim=-1)
    normal = torch.where(is_thing[..., None], normal, torch.tensor([0.0, 1.0, 0.0], device=dev))
    sun = F.normalize(light, dim=-1)[:, None]
    # Soft shadow: walk from the point towards the light and remember how close we came to the thing.
    s, shade = torch.full_like(t, 0.06), torch.ones_like(t)
    for _ in range(26):
        near = thing(p + normal * 0.02 + sun * s[..., None])
        shade = torch.minimum(shade, (9 * near / s).clamp(0, 1)); s = s + near.clamp(0.03, 0.3)
    lit = (normal * sun).sum(-1).clamp(min=0) * shade
    gloss = (F.normalize(sun - ray, dim=-1) * normal).sum(-1).clamp(min=0) ** 60 * shade * is_thing
    base = torch.where(is_thing[..., None], colour[:, None], floor[:, None])
    out = base * (0.34 + 0.12 * normal[..., 1:2] + 0.72 * lit[..., None]) + 0.45 * gloss[..., None]
    back = floor[:, None] * (0.80 + 0.12 * v.reshape(1, -1, 1))
    fade = ((t - 5) / 7).clamp(0, 1)[..., None]
    out = torch.where(is_thing[..., None], out, out * (1 - fade) + back * fade)
    out = out.reshape(n, res, res, 3).permute(0, 3, 1, 2).clamp(0, 1)
    return F.avg_pool2d(out, fine)


def make(n, seed=0, device="cpu", px=64, pairs=None, chunk=64):
    """n pictures with their two words. Gives pictures (n, 3, px, px) and words (n, 2): number of the colour, number of the shape."""
    g = torch.Generator().manual_seed(seed); names = list(COLOURS); table = torch.tensor(list(COLOURS.values()))
    pairs = pairs or [(c, s) for c in range(len(names)) for s in range(len(SHAPES)) if (names[c], SHAPES[s]) not in HELD_OUT]
    words = torch.tensor(pairs)[torch.randint(len(pairs), (n,), generator=g)]
    r = lambda lo, hi: lo + (hi - lo) * torch.rand(n, generator=g)
    colour = (table[words[:, 0]] + 0.05 * torch.randn(n, 3, generator=g)).clamp(0, 1)
    size, turn = r(0.52, 0.74), r(-0.75, 0.75)
    place = torch.stack([r(-0.42, 0.42), r(-0.3, 0.3)], -1)
    light = torch.stack([r(-0.9, 0.9), r(1.1, 1.6), r(0.5, 1.2)], -1)
    floor = FLOORS[torch.randint(len(FLOORS), (n,), generator=g)]
    parts = [render(*(a[i:i + chunk].to(device) for a in (words[:, 1], colour, floor, size, turn, place, light)), px=px).cpu() for i in range(0, n, chunk)]
    return torch.cat(parts), words


def sheet(pics, cols):
    """Many pictures side by side, with a thin gap."""
    pics = F.pad(pics.detach().cpu().float().clamp(0, 1), (2, 2, 2, 2), value=0.08); n, _, h, w = pics.shape; rows = math.ceil(n / cols)
    pics = torch.cat([pics, torch.full((rows * cols - n, 3, h, w), 0.08)])
    return pics.reshape(rows, cols, 3, h, w).permute(2, 0, 3, 1, 4).reshape(3, rows * h, cols * w)


def save_png(path, pic, zoom=1):
    """Writes (3, h, w) in 0..1 as a .png, with nothing but Python's own zlib."""
    pic = (pic.detach().cpu().float().clamp(0, 1) * 255).round().byte()
    pic = pic.repeat_interleave(zoom, 1).repeat_interleave(zoom, 2); _, h, w = pic.shape
    dots = bytes(pic.permute(1, 2, 0).reshape(-1).tolist()); raw = b"".join(b"\0" + dots[y * w * 3:(y + 1) * w * 3] for y in range(h))
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw, 6)) + part(b"IEND", b""))


def read_png(path):
    """(3, h, w) in 0..1 from an ordinary .png with 8 bits a colour."""
    raw = open(path, "rb").read(); assert raw[:8] == b"\x89PNG\r\n\x1a\n", "this is not a .png"
    at, data = 8, b""
    while at < len(raw):
        size, kind = struct.unpack(">I4s", raw[at:at + 8]); body = raw[at + 8:at + 8 + size]; at += size + 12
        if kind == b"IHDR": w, h, bits, colour, _, _, laced = struct.unpack(">IIBBBBB", body)
        if kind == b"IDAT": data += body
    assert bits == 8 and colour in (0, 2, 4, 6) and not laced, "please save it as an ordinary 8-bit .png"
    n = {0: 1, 2: 3, 4: 2, 6: 4}[colour]; line = w * n; data = zlib.decompress(data); last, out = bytearray(line), bytearray()
    for y in range(h):
        how, row = data[y * (line + 1)], bytearray(data[y * (line + 1) + 1:(y + 1) * (line + 1)])
        for i in range(line if how else 0):
            a, b, c = (row[i - n] if i >= n else 0), last[i], (last[i - n] if i >= n else 0)
            if how == 4: p = a + b - c; q = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
            row[i] = (row[i] + (a if how == 1 else b if how == 2 else (a + b) // 2 if how == 3 else q)) & 255
        out += row; last = row
    pic = torch.frombuffer(out, dtype=torch.uint8).reshape(h, w, n).permute(2, 0, 1).float() / 255
    return pic[:3] if n > 2 else pic[:1].repeat(3, 1, 1)


def small(pic):
    """The middle square of a picture, 64 x 64."""
    _, h, w = pic.shape; s = min(h, w); y, x = (h - s) // 2, (w - s) // 2
    return torch.nn.functional.interpolate(pic[None, :, y:y + s, x:x + s], size=(64, 64), mode="area")[0]


if __name__ == "__main__":
    dev = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
    pics, words = make(40, seed=1, device=dev)
    save_png("examples.png", sheet(pics, 10), zoom=3)
    print("examples.png: 40 of the pictures it learns from, for example", " / ".join(f"{list(COLOURS)[c]} {SHAPES[s]}" for c, s in words[:4].tolist()))
