"""What is inside a Qwen 4 file, without downloading it.
A GGUF file begins with a list of contents: every part, its shape, how tightly it is packed. This reads that list (about 15 MB)
and adds up the parts. It never reads the numbers of the model.

python3 contents.py UD-IQ3_XXS UD-IQ4_XS        writes what it found into parts.json
"""
import json, pathlib, struct, subprocess, sys

REPO = "https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/"
SIMPLE = {0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f", 7: "?", 10: "Q", 11: "q", 12: "d"}
# how each kind is packed: so many bytes for so many numbers
PACKED = {0: (4, 1), 1: (2, 1), 2: (18, 32), 6: (22, 32), 7: (24, 32), 8: (34, 32), 10: (84, 256), 11: (110, 256), 12: (144, 256), 13: (176, 256),
          14: (210, 256), 16: (66, 256), 17: (74, 256), 18: (98, 256), 19: (50, 256), 20: (18, 32), 21: (110, 256), 22: (82, 256), 23: (136, 256), 29: (56, 256), 30: (2, 1)}


class Head:
    """reads a file on the web from the front, two MB at a time, and only as far as it must"""
    def __init__(self, url): self.url, self.got, self.at = url, b"", 0
    def take(self, n):
        while len(self.got) < self.at + n:
            a = len(self.got); r = subprocess.run(["curl", "-sSfL", "--retry", "4", "-r", f"{a}-{a + 2**21 - 1}", self.url], capture_output=True)
            if r.returncode or len(r.stdout) > 2**21: sys.exit("Can't read " + self.url + "\n" + r.stderr.decode())
            self.got += r.stdout
        self.at += n; return self.got[self.at - n:self.at]
    def one(self, kind): return struct.unpack("<" + kind, self.take(struct.calcsize("<" + kind)))[0]
    def text(self): return self.take(self.one("Q")).decode("utf-8", "replace")
    def skip(self, kind):
        if kind == 8: self.text()
        elif kind == 9:
            inner, n = self.one("I"), self.one("Q")
            if inner in SIMPLE: self.take(n * struct.calcsize("<" + SIMPLE[inner]))
            else: [self.skip(inner) for _ in range(n)]
        else: self.one(SIMPLE[kind])


def place(name):
    """which part is it? (block 40 is the helper that guesses ahead: the plain run doesn't use it)"""
    if "per_layer_token_embd" in name: return "table"
    if name.startswith("token_embd"): return "word list"
    if name.startswith(("blk.40.", "mtp")) or "nextn" in name: return "helper"
    return "experts" if "_exps" in name else "the rest"


def parts(size):
    out = {}
    for piece in ("00001", "00002"):
        h = Head(f"{REPO}{size}/Qwen4-35B-A3B-{size}-{piece}-of-00002.gguf")
        assert h.take(4) == b"GGUF"; h.one("I"); tensors, notes = h.one("Q"), h.one("Q")
        for _ in range(notes): h.text(); h.skip(h.one("I"))
        for _ in range(tensors):
            name, n = h.text(), 1
            for _ in range(h.one("I")): n *= h.one("Q")
            bytes_, numbers = PACKED[h.one("I")]; h.one("Q")
            out[place(name)] = out.get(place(name), 0) + n // numbers * bytes_
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    f = pathlib.Path(__file__).with_name("parts.json"); known = json.loads(f.read_text()) if f.exists() else {}
    for size in sys.argv[1:]:
        known[size] = p = parts(size); print(size, *(f"{k} {v / 1024**3:.1f} GB" for k, v in sorted(p.items(), key=lambda x: -x[1])), sep="  ")
    f.write_text(json.dumps(known, indent=1))
