"""Two jobs made by code, so code also knows the right answer."""
import random

NOTES = ("All days are in the same week, Monday to Saturday. An order is late when it came on a later day than promised. "
         "For every note write one line: order number, promised day, day it came, LATE or OK. Nothing else.")

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
SHAPES = [
    "Order {n}: {who} was promised {p}. The parcel stood at the door on {a}. {x}",
    "{who} called about order {n}. {x} It came on {a}; we had said {p}.",
    "Order {n}. Delivered {a}. {x} Promised day on the slip: {p}.",
    "We told {who} \"{p} at the latest\" for order {n}. {x} The driver rang the bell on {a}.",
]
EXTRA = ["The box was a little wet.", "Paid by card on {d}.", "The neighbour took it in.", "They want a second one by {d}.", "The colour was right.",
         "They wrote to us on {d} to say thanks.", "One cup was broken.", "They first asked for {d}, then changed their mind."]
NAMES = "Ana Ben Chloe Dev Ella Finn Grace Hugo Iris Jon Kim Leo Mia Noah Olga Paul Rosa Sam Tara Uma".split()


def pile(seed, many):
    """Job 1: a pile of notes. Which orders came late? No note needs another note."""
    r, notes, late = random.Random(seed), [], []
    for n in r.sample(range(1000, 9999), many):
        p, a = r.randrange(6), r.randrange(6)
        x = r.choice(EXTRA).format(d=r.choice(DAYS))
        notes.append(r.choice(SHAPES).format(n=n, who=r.choice(NAMES), p=DAYS[p], a=DAYS[a], x=x))
        if a > p: late.append(n)
    return notes, sorted(late)


def chain(seed, many):
    """Job 2: a chain of steps with one number. Every step needs the one before."""
    r = random.Random(seed); start = number = r.randrange(10, 40); steps = []
    for i in range(many):
        k, m = r.randrange(2, 9), r.randrange(2, 9)
        kind = r.randrange(3)
        if kind == 0: steps.append(f"Add {k}."); number += k
        elif kind == 1: steps.append(f"If the number is even, add {k}. If it is odd, take away {m}."); number += k if number % 2 == 0 else -m
        else: steps.append(f"If the number is above 30, take away {k}. If not, add {m}."); number += -k if number > 30 else m
    return start, [f"Step {i}. {s}" for i, s in enumerate(steps, 1)], number
