"""the server's notebook, line by line, as they come in. Ends after 20 quiet seconds (or: python3 notebook.py 8)"""
import sys, time
from pathlib import Path
f = open(Path(__file__).resolve().parent / "notebook.txt"); f.seek(0, 2); quiet, last, n = float(sys.argv[1]) if len(sys.argv) > 1 else 20, None, 0
while last is None or time.time() - last < quiet:
    l = f.readline()
    if l: n += 1; print(f"{n:3}  {l.rstrip()}", flush=True); last = time.time()
    else: time.sleep(.02)
