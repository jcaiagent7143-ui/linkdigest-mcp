"""One letter, live: every call, how much it thought, and what came out.

    python3 one.py 24 plain         one plain call
    python3 one.py 24 think         the same call, effort medium instead of low
    python3 one.py 24 chain         or: route, vote, boss, judge
    python3 one.py 24 plain 6       the same plain call six times"""
import sys, threading
from job import make
from ways import WAYS, Desk

lock = threading.Lock()


class Loud(Desk):
    """Tells about every call as soon as its answer is there."""
    n = 0

    def ask(s, text, effort=None):
        a = super().ask(text, effort)
        with lock:
            s.n += 1; k = next(c for c in s.calls if c["answer"] == a); last = a.strip().splitlines()[-1].strip("* ")
            print(f"  call {s.n}   thinking {k['think']:3}   {last if len(last) < 25 else last[:24] + '…'}", flush=True)
        return a


def main(i, way, times=1):
    c = make(i); right = lambda got: got is not None and abs(got - c["due"]) < .015
    if times > 1:
        for n in range(times):
            d = Desk(); got = WAYS[way](d, c); print(f"{n + 1}   thinking {sum(k['think'] for k in d.calls):3}   says {'nothing' if got is None else format(got, '.2f'):>6}   {'right' if right(got) else 'WRONG'}", flush=True)
        return
    got = WAYS[way](Loud(), c); print(f"  says {'nothing' if got is None else format(got, '.2f')}, right is {c['due']:.2f}: {'RIGHT' if right(got) else 'WRONG'}")


if __name__ == "__main__": main(int(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
