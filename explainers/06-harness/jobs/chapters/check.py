"""What must be true of chapters: YouTube's three rules first, then two of my own."""
import re, sys
from pathlib import Path

folder = Path(sys.argv[1])
file = folder / "chapters.txt"
if not file.exists():
    sys.exit(print("there is no chapters.txt"))
seconds = lambda h, m, s: int(h or 0) * 3600 + int(m) * 60 + int(s)
starts = {seconds(*t) for t in re.findall(r"(\d\d):(\d\d):(\d\d),\d+ -->", (folder / "subtitles.srt").read_text())}
found = []
for line in file.read_text().strip().splitlines():
    m = re.fullmatch(r"(?:(\d+):)?(\d?\d):(\d\d) (.+)", line.strip())
    if not m:
        print(f"not a time and a title: {line}")
        continue
    found.append(seconds(*m.groups()[:3]))
    if len(m[4]) > 40:
        print(f"{len(m[4])} letters, at most 40: {m[4]}")
    if found[-1] and found[-1] not in starts:
        print(f"nobody starts a sentence at {line.split()[0]}")
if not found or found[0] != 0:
    print("the first chapter has to be 0:00")
if not 6 <= len(found) <= 10:
    print(f"{len(found)} chapters, 6 to 10 wanted")
for a, b in zip(found, found[1:]):
    if b - a < 10:
        print(f"less than 10 seconds between {a // 60}:{a % 60:02} and {b // 60}:{b % 60:02}")
