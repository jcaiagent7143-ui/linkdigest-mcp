"""Will Qwen 4 (35B-A3B) run on this Mac? An answer before the 30 GB download.

python3 will_it_run.py 24             a Mac with 24 GB
python3 will_it_run.py 24 128k        the same, with a longer chat
python3 will_it_run.py card 12 32k    a PC, its graphics card has 12 GB
python3 will_it_run.py --test         14 runs on real Macs, measured by other people, against this sum
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).parent
PARTS = json.loads((HERE / "parts.json").read_text())     # made by contents.py
GB = 1024 ** 3                                            # memory is sold like this; a website's GB is smaller

# What macOS lets the graphics chip use (llama-server --list-devices prints it). 24 is my own, the others stand in public logs.
ALLOWED = {16: 11.8, 24: 17.8, 32: 25.0, 36: 28.1, 48: 37.4, 64: 51.8}
PROGRAM = 1.0                                             # the program's own room
PER_32K = 1.0                                             # the chat: 30 KB a token on a real card, rounded up


def need(size, tokens):
    """the table and the word list stay outside, the helper isn't used: experts and the rest must fit"""
    return (PARTS[size]["experts"] + PARTS[size]["the rest"]) / GB + PROGRAM + tokens / 32768 * PER_32K


def tokens(text):
    """128k or 131072"""
    number = text.lower().rstrip("k")
    if not number.isdigit(): sys.exit(f"How long is the chat? Write 32k or 32768, not {text}.")
    return int(number) * (1024 if text.lower().endswith("k") else 1)


def card(memory, chat="32k"):
    """a PC has a second way: all experts wait in the normal memory (llama.cpp: --cpu-moe), only the rest is on the card"""
    print(f"Graphics card with {memory} GB. Chat: {chat} tokens.\n"); print(f"{'file':<12}{'all on the card':>17}{'experts outside':>24}{'normal memory for them':>26}")
    for size, p in PARTS.items():
        n = need(size, tokens(chat)); x = p["experts"] / GB; yes = lambda v: "should run" if v <= memory else "no"
        print(f"{size:<12}{n:>6.1f} {yes(n):<10}{n - x:>13.1f} {yes(n - x):<10}{x:>20.1f} GB")


def mac(memory, chat="32k"):
    room = ALLOWED[memory]; print(f"Mac with {memory} GB: the graphics chip may use {room} GB. Chat: {chat} tokens.\n")
    print(f"{'file':<12}{'download':>9}{'needed':>9}{'left':>8}")
    for size, p in PARTS.items():
        n = need(size, tokens(chat)); print(f"{size:<12}{sum(p.values()) / GB:>9.1f}{n:>9.1f}{room - n:>8.1f}   {'should run' if n <= room else 'no'}")


def test():
    right = 0; print(f"{'Mac':<5}{'file':<12}{'chat':<6}{'needed':>7}{'room':>6}   my sum  the real Mac")
    for r in json.loads((HERE / "runs.json").read_text()):
        room = r.get("raised_to") or ALLOWED[r["mac"]]; n = need(r["file"], tokens(r["chat"])); says = "runs" if n <= room else "no"; right += says == r["real"]
        print(f"{r['mac']:<5}{r['file']:<12}{r['chat']:<6}{n:>7.1f}{room:>6.1f}   {says:<8}{r['real']:<6}{'' if says == r['real'] else '<- wrong'}")
    print(f"\n{right} of {len(json.loads((HERE / 'runs.json').read_text()))} right")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--test"]: test()
    elif a[:1] == ["card"] and len(a) > 1 and a[1].isdigit(): card(int(a[1]), *a[2:3])
    elif a and a[0].isdigit() and int(a[0]) in ALLOWED: mac(int(a[0]), *a[1:2])
    else: sys.exit(__doc__ + "\nI know these Macs: " + ", ".join(map(str, ALLOWED)) + " GB.")
