"""The same job in several ways, many times. Who may say "done"?

    python3 compare.py 10          ten rounds of each way
    python3 compare.py table                     my runs of 30 December and yours
    python3 compare.py table runs-film.jsonl     the runs in the film
"""
import json, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from job import GOAL, check
import loop as the_loop
from loop import loop, MOST

HERE, plain = threading.local(), the_loop.ask


def ask(text):                    # every answer is written down, so everybody can look at it
    a = plain(text); HERE.answers.append(a); return a


the_loop.ask = ask

ASK_DONE = "\nWhen every rule is kept, write DONE on a last line of its own. If a rule is broken, write NOT DONE there."


def split(answer):
    """The headlines, and what the model says about them."""
    lines = [l for l in answer.strip().splitlines() if l.strip()]
    said = lines[-1].strip().upper().strip(".") if lines else ""
    return ("\n".join(lines[:-1]), said == "DONE") if said in ("DONE", "NOT DONE") else (answer, False)


def once(log):                    # one prompt, no loop
    a, said = split(ask(GOAL + ASK_DONE)); log.append(check(a)); return said


def plain_(log):                  # one prompt as the loop sends it: nobody asks the model whether it is done
    log.append(check(ask(GOAL))); return False


def end(log):                     # the control: also a last line, but nothing to judge
    a = ask(GOAL + "\nThen write END on a last line of its own.").strip().splitlines()
    log.append(check("\n".join(a[:-1] if a and a[-1].strip().upper().strip(".") == "END" else a))); return False


def itself2(log):                 # like itself, but it starts from the same plain prompt as the loop
    a = ask(GOAL); said = False; log.append(check(a))
    for _ in range(MOST - 1):
        b, said = split(ask(f"{GOAL}\n\nYour last try:\n{a}\n\nCheck every line against every rule yourself. Repair what is wrong. Send all 8 lines." + ASK_DONE))
        same = b.strip() == a.strip(); a = b; log.append(check(a))
        if said and same: break
    return said


def itself(log):                  # a loop in which the model checks its own work
    a, said = split(ask(GOAL + ASK_DONE)); log.append(check(a))
    for _ in range(MOST - 1):
        b, said = split(ask(f"{GOAL}\n\nYour last try:\n{a}\n\nCheck every line against every rule yourself. Repair what is wrong. Send all 8 lines." + ASK_DONE))
        same = b.strip() == a.strip(); a = b; log.append(check(a))
        if said and same: break   # it looked again, changed nothing and says: done
    return said


def again(log):                   # code checks, but the model only hears "try again"
    a = ask(GOAL); log.append(check(a))
    while log[-1] and len(log) < MOST:
        a = ask(f"{GOAL}\n\nYour last try:\n{a}\n\nThat was not right yet. Try again. Send all 8 lines."); log.append(check(a))
    return not log[-1]


def told(log):                    # code checks, and the model hears what is wrong
    a = ask(GOAL); log.append(check(a))
    while log[-1] and len(log) < MOST:
        a = ask(f"{GOAL}\n\nYour last try:\n{a}\n\nA program checked it:\n" + "\n".join(log[-1]) + "\nRepair these. Send all 8 lines."); log.append(check(a))
    return not log[-1]


def keep(log):                    # loop.py: what is good stays, only the rest is made again
    def say(text):
        if text.startswith("\nTurn"): good = int(text.split(": ")[1].split()[0]); log.append(["x"] * (8 - good))
    good, turn = loop(say)
    assert (turn > 0) == (not check("\n".join(good)))
    return turn > 0


WAYS = {"plain": plain_, "end": end, "itself2": itself2, "once": once, "itself": itself, "again": again, "told": told, "keep": keep}


def one(job):
    way, i = job; log, t0, HERE.answers = [], time.time(), []
    try: said = WAYS[way](log)
    except Exception as x: print("no answer", way, str(x)[:100]); return
    row = dict(way=way, said_done=said, really=not log[-1], turns=len(log), wrong=[len(w) for w in log], seconds=round(time.time() - t0, 1), answers=HERE.answers)
    with open("runs.jsonl", "a") as f: f.write(json.dumps(row) + "\n")
    print(f"{way:7} says {'done' if said else 'not done':8} is {'done' if row['really'] else 'NOT done':8} turns {row['turns']} wrong {row['wrong']} {row['seconds']} s", flush=True)


def table(file="runs.jsonl"):
    rows = [json.loads(l) for l in open(file)]
    for way in WAYS:
        v = [r for r in rows if r["way"] == way]
        if v: print(f"{way:8} says done {sum(r['said_done'] for r in v):3} of {len(v)}   is done {sum(r['really'] for r in v):3} of {len(v)}   turns {sum(r['turns'] for r in v) / len(v):.1f}")


if __name__ == "__main__":
    if sys.argv[1] != "table":
        ways = sys.argv[2].split(",") if len(sys.argv) > 2 else list(WAYS)
        with ThreadPoolExecutor(3) as p: list(p.map(one, [(w, i) for i in range(int(sys.argv[1])) for w in ways]))
    table(*sys.argv[2:] if sys.argv[1] == "table" else [])
