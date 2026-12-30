"""The job: a customer writes to a small coffee shop. How much money goes back? One right amount for every letter, worked out by code.

    python3 job.py 3        shows letter 3 and its right amount"""
import random, sys
from datetime import date, timedelta

TODAY = date(2027, 1, 4)
RULES = {
    "BROKEN": """BROKEN (something arrived broken)
- Told us within 7 days after delivery: the full paid price of the broken pieces goes back. Later than that: half of it.
- SALE pieces count here like all others.
- If 4 or more pieces are broken, we add 5.00 once, for the trouble.""",
    "WRONG": """WRONG (we sent something else than ordered)
- The full paid price of the pieces that were ordered and did not come goes back, SALE pieces too.
- We add 4.50 once for the postage, but not if the customer keeps the wrong pieces.
- If the customer keeps the wrong pieces, only half of the paid price goes back.""",
    "BACK": """BACK (nothing is wrong, the customer does not want it)
- Sent back within 14 days after delivery: the full paid price goes back. Day 15 to day 30: 70% of it. Later: nothing.
- SALE pieces and opened coffee: nothing goes back.
- We never pay the postage here.""",
    "LATE": """LATE (it came after the promised day)
- The first 2 days late are free for us. For every day after that, 3% of the paid price of the whole order goes back, but never more than 15%.
- SALE pieces do not count in the price of the whole order.""",
}
HEAD = """You work for a small coffee shop. A customer wrote to us. Work out how much money goes back.

THE SHOP'S RULES
Paid price: members paid 10% less than the list price, but not on SALE pieces. For those everybody paid the listed price.
{rules}

THE ORDER
{order}

THE LETTER
{letter}
"""
GOODS = [("bag of house beans", "bags of house beans", 11.90, "coffee"), ("bag of decaf beans", "bags of decaf beans", 13.40, "coffee"), ("tin of cocoa", "tins of cocoa", 8.60, ""), ("blue mug", "blue mugs", 9.80, ""), ("espresso cup", "espresso cups", 6.70, ""),
         ("glass jar", "glass jars", 7.30, ""), ("milk jug", "milk jugs", 16.20, ""), ("paper filter pack", "paper filter packs", 4.40, ""), ("hand grinder", "hand grinders", 38.50, ""), ("tea towel", "tea towels", 5.90, ""), ("tasting spoon", "tasting spoons", 3.70, ""), ("travel cup", "travel cups", 18.80, "")]
N = ["no", "one", "two", "three", "four", "five", "six"]
day = lambda d: f"{d.day} {d:%B %Y}"


def make(i, lines=6, touched=3):
    """Letter number i: always the same one for the same number."""
    r = random.Random(f"letter {i}"); kind = list(RULES)[i % 4]; member = r.random() < .6
    goods = r.sample(GOODS, lines); order = [dict(one=a, many=b, price=p, coffee=c, n=r.randint(1, 6), sale=r.random() < .3) for a, b, p, c in goods]
    paid = lambda o, n=None: (o["n"] if n is None else n) * o["price"] * (.9 if member and not o["sale"] else 1)
    late = r.randint(1, 8) if kind == "LATE" else r.choice([0, 0, 1, 2]); ago = {"BROKEN": r.choice([3, 5, 6, 7, 8, 9, 12]), "WRONG": r.randint(2, 20), "BACK": r.choice([6, 11, 13, 14, 15, 18, 24, 30, 31]), "LATE": r.randint(1, 6)}[kind]
    came = TODAY - timedelta(ago); promised = came - timedelta(late); hit = r.sample(order, touched); some = {id(o): r.randint(1, o["n"]) for o in hit}; k = lambda o: some[id(o)]
    say = lambda o: f"{N[k(o)]} of the {o['many']}" if k(o) < o["n"] else (f"the {o['one']}" if o["n"] == 1 else f"both {o['many']}" if o["n"] == 2 else f"all {N[o['n']]} {o['many']}")
    names = ", ".join(say(o) for o in hit[:-1]) + " and " + say(hit[-1]); opened = {id(o) for o in hit if o["coffee"] and r.random() < .5}
    if kind == "BROKEN":
        text = f"Hello, my parcel came, but not everything survived the trip. Broken are: {names}. The rest is fine and I like it a lot. What do I get back?"
        due = sum(paid(o, k(o)) for o in hit) * (1 if ago <= 7 else .5) + (5 if sum(k(o) for o in hit) >= 4 else 0)
    elif kind == "WRONG":
        keeps = r.random() < .4; other = r.choice([g[1] for g in GOODS if g not in goods])
        text = f"Hello, something got mixed up. I did not get {names}. In their place there were {other} in the box. " + ("They are nice, so I will keep them if that is all right." if keeps else "I have already put them back into the post to you.") + " Everything else was right. What do I get back?"
        due = sum(paid(o, k(o)) for o in hit) * (.5 if keeps else 1) + (0 if keeps else 4.5)
    elif kind == "BACK":
        text = f"Hello, nothing is wrong with my parcel, I simply bought too much. Today I am sending back {names}." + "".join(f" ({o['many'][0].upper() + o['many'][1:]}: I opened what I am sending back, sorry.)" for o in hit if id(o) in opened) + " What do I get back?"
        due = sum(paid(o, k(o)) for o in hit if not o["sale"] and id(o) not in opened) * (1 if ago <= 14 else .7 if ago <= 30 else 0)
    else:
        text = f"Hello, the parcel is here and all of it is in good order, but it came later than you had promised, and I needed {names} for a birthday. Do I get something back for the wait?"
        due = sum(paid(o) for o in order if not o["sale"]) * min(.15, .03 * max(0, late - 2))
    lines_ = "\n".join(f"{o['n']} x {o['one']}, list price {o['price']:.2f} each" + (", SALE" if o["sale"] else "") for o in order)
    info = f"{lines_}\nMember: {'yes' if member else 'no'}\nPromised for: {day(promised)}\nDelivered on: {day(came)}\nToday: {day(TODAY)}"
    return dict(i=i, kind=kind, due=round(due + 1e-9, 2), order=info, letter=text)


def job(c, only=None):
    """The text every way starts with, word for word. only = the rules of one kind."""
    return HEAD.format(rules="\n".join(RULES[k] for k in ([only] if only in RULES else RULES)), order=c["order"], letter=c["letter"])


if __name__ == "__main__":
    c = make(int(sys.argv[1])); print(job(c)); print("RIGHT:", c["due"], c["kind"])
