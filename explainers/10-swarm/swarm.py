"""A swarm: split the job, a clean page for every helper, join the answers. Code checks the result."""
import re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from jobs import NOTES, pile

HELPERS = 8                                            # the pile goes into eight parts
ROOMS = 3                                              # three helpers work at the same time


def ask(text):
    for _ in range(2):                                 # an empty page is asked once more
        answer = subprocess.run(["./ai.sh"], input=text, capture_output=True, text=True).stdout.strip()
        if answer: return answer
    raise RuntimeError("No answer came back. Does ./ai.sh work on its own?  echo hello | ./ai.sh")


def split(lines, helpers=HELPERS):
    size = -(-len(lines) // helpers)
    return ["\n".join(lines[i:i + size]) for i in range(0, len(lines), size)]


def swarm(order, parts, join, back=lambda i: None):
    def room(i):
        answer = ask(order + "\n\n" + parts[i])        # a clean page: the order and one part, nothing else
        back(i)
        return answer
    with ThreadPoolExecutor(ROOMS) as rooms:
        answers = list(rooms.map(room, range(len(parts))))
    return join(answers)


def late(text):
    return sorted({int(n) for n in re.findall(r"(\d{4})[^\n]*\bLATE\b", text)})


if __name__ == "__main__":
    notes, key = pile(seed=1, many=240)                # code made the pile, so code knows the right answer
    began = time.time(); clock = lambda: f"{time.time() - began:3.0f} s"
    if "one" in sys.argv:
        print("240 notes, one AI")
        text = ask(NOTES + "\n\n" + "\n".join(notes))
    else:
        parts = split(notes)
        print(f"240 notes, {len(parts)} helpers, {ROOMS} at a time")
        text = swarm(NOTES, parts, "\n".join, lambda i: print(f"  helper {i + 1} is back   {clock()}", flush=True))
    found = late(text)
    missed, wrong = len(set(key) - set(found)), len(set(found) - set(key))
    print(f"\n{len(found)} orders came late.   {clock()}")
    print("Checked by code: " + ("all right." if found == key else f"{missed} missed, {wrong} marked by mistake."))
